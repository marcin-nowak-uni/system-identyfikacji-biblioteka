from typing import List

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from app.schemas.user import (
    QRVerifyRequest,
    QRVerifyResponse,
    UserRead,
    VerificationStatus,
)
from app.services.identification import (
    IdentificationService,
    InMemoryUserRepository,
)

router = APIRouter(prefix="/users", tags=["users"])

# Po scaleniu SCRUM-7 wystarczy podmienić poniższą instancję na repozytorium SQLite
_default_repository = InMemoryUserRepository()


def get_identification_service() -> IdentificationService:
    return IdentificationService(repository=_default_repository)


@router.post("/verify", response_model=QRVerifyResponse)
def verify_qr_code(
    payload: QRVerifyRequest,
    service: IdentificationService = Depends(get_identification_service),
):
    result = service.verify_code(payload.code)
    if result.status == VerificationStatus.DATABASE_ERROR:
        return JSONResponse(status_code=503, content=result.model_dump(mode="json"))
    return result


@router.get("/test-codes", response_model=List[UserRead])
def list_test_users() -> List[UserRead]:
    """Zwraca listę syntetycznych użytkowników testowych do weryfikacji w Swagger UI."""
    return _default_repository.list_all()