import re
import time
from datetime import datetime, timezone
from typing import Dict, List, Optional, Protocol

from app.schemas.user import UserRead, VerificationStatus, QRVerifyResponse


class UserRepositoryError(Exception):
    """Wyjątek zgłaszany przy błędzie połączenia lub zapytania do bazy danych (F-06)."""


class UserRepositoryProtocol(Protocol):
    """Interfejs umożliwiający łatwe podpięcie bazy SQLite ze SCRUM-7."""

    def get_by_qr_identifier(self, qr_identifier: str) -> Optional[UserRead]:
        ...

    def list_all(self) -> List[UserRead]:
        ...


class InMemoryUserRepository:
    """Tymczasowe repozytorium z syntetycznymi kontami testowymi (do czasu scalenia SCRUM-7)."""

    def __init__(self) -> None:
        self._users: Dict[str, UserRead] = {
            "USER-TEST-001": UserRead(
                id=1,
                qr_identifier="USER-TEST-001",
                display_name="Czytelnik Testowy 01",
                is_active=True,
            ),
            "USER-TEST-002": UserRead(
                id=2,
                qr_identifier="USER-TEST-002",
                display_name="Czytelnik Testowy 02",
                is_active=True,
            ),
            "USER-INACTIVE-001": UserRead(
                id=3,
                qr_identifier="USER-INACTIVE-001",
                display_name="Czytelnik Nieaktywny 03",
                is_active=False,
            ),
        }

    def get_by_qr_identifier(self, qr_identifier: str) -> Optional[UserRead]:
        return self._users.get(qr_identifier)

    def list_all(self) -> List[UserRead]:
        return list(self._users.values())


class IdentificationService:
    """Serwis weryfikacji identyfikatorów QR i obsługi nieprawidłowych kodów (SCRUM-16)."""

    # Dozwolone znaki bezpiecznego identyfikatora (alfanumeryczne, myślnik, podkreślenie)
    IDENTIFIER_PATTERN = re.compile(r"^[A-Za-z0-9_-]{4,128}$")

    def __init__(self, repository: UserRepositoryProtocol) -> None:
        self._repository = repository

    def verify_code(self, raw_code: Optional[str]) -> QRVerifyResponse:
        t_start = time.perf_counter()

        # 1. Pusty lub nieczytelny kod QR (F-06)
        if raw_code is None or not isinstance(raw_code, str) or not raw_code.strip():
            return self._build_response(
                t_start=t_start,
                verified=False,
                status=VerificationStatus.EMPTY_OR_UNREADABLE_CODE,
                message="Nieczytelny lub pusty kod QR.",
                qr_identifier=None,
            )

        cleaned_code = raw_code.strip()

        # 2. Walidacja formatu identyfikatora (F-06)
        if not self.IDENTIFIER_PATTERN.match(cleaned_code):
            return self._build_response(
                t_start=t_start,
                verified=False,
                status=VerificationStatus.INVALID_FORMAT,
                message="Nieprawidłowy format identyfikatora QR.",
                qr_identifier=cleaned_code,
            )

        # 3. Zapytanie do repozytorium / bazy z obsługą utraty połączenia (F-06)
        try:
            user = self._repository.get_by_qr_identifier(cleaned_code)
        except Exception as exc:
            return self._build_response(
                t_start=t_start,
                verified=False,
                status=VerificationStatus.DATABASE_ERROR,
                message=f"Błąd połączenia z bazą danych: {exc}",
                qr_identifier=cleaned_code,
            )

        # 4. Nieznany identyfikator (F-04)
        if user is None:
            return self._build_response(
                t_start=t_start,
                verified=False,
                status=VerificationStatus.UNKNOWN_IDENTIFIER,
                message="Nieznany identyfikator — brak użytkownika w bazie.",
                qr_identifier=cleaned_code,
            )

        # 5. Nieaktywny identyfikator (F-04)
        if not user.is_active:
            return self._build_response(
                t_start=t_start,
                verified=False,
                status=VerificationStatus.INACTIVE_IDENTIFIER,
                message="Identyfikator jest nieaktywny.",
                qr_identifier=cleaned_code,
                user=user,
            )

        # 6. Poprawna identyfikacja (F-04)
        return self._build_response(
            t_start=t_start,
            verified=True,
            status=VerificationStatus.VALID,
            message="Identyfikacja zakończona pomyślnie.",
            qr_identifier=cleaned_code,
            user=user,
        )

    def _build_response(
        self,
        t_start: float,
        verified: bool,
        status: VerificationStatus,
        message: str,
        qr_identifier: Optional[str],
        user: Optional[UserRead] = None,
    ) -> QRVerifyResponse:
        elapsed_ms = round((time.perf_counter() - t_start) * 1000, 3)
        return QRVerifyResponse(
            verified=verified,
            status=status,
            message=message,
            qr_identifier=qr_identifier,
            user=user,
            checked_at=datetime.now(timezone.utc),
            processing_time_ms=elapsed_ms,
        )