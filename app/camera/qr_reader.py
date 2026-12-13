import time
from dataclasses import dataclass
from typing import Optional

import cv2
import numpy as np


@dataclass
class QRDetectionEvent:
    code: str
    detected_at_monotonic: float
    decode_time_ms: float
    processing_fps: float


class QRReader:
    """
    Dekoder kodów QR z obsługą stanu obecności (F-11):
    - Jedno nieprzerwane pokazanie kodu generuje jedno zdarzenie.
    - Ponowny odczyt wymaga zniknięcia kodu z obrazu na `rearm_absence_seconds`.
    """

    def __init__(self, rearm_absence_seconds: float = 2.0) -> None:
        self.rearm_absence_seconds = rearm_absence_seconds
        self._detector = cv2.QRCodeDetector()

        self._active_code: Optional[str] = None
        self._last_seen_ts: float = 0.0
        self._event_emitted: bool = False
        self._last_processing_fps: float = 0.0

    def read(self, frame: np.ndarray) -> str | None:
        if frame is None or frame.size == 0:
            return None

        # Pierwsza próba — oryginalny obraz
        data, _, _ = self._detector.detectAndDecode(frame)

        if data:
            return data.strip() or None

        # Druga próba — zmniejszony obraz
        height, width = frame.shape[:2]

        if min(height, width) >= 800:
            smaller = cv2.resize(
                frame,
                (width // 4, height // 4),
                interpolation=cv2.INTER_AREA
            )

            data, _, _ = self._detector.detectAndDecode(smaller)

            if data:
                return data.strip() or None

        return None

    def process_frame(self, frame: np.ndarray) -> Optional[QRDetectionEvent]:
        """
        Analizuje pojedynczą klatkę.
        Zwraca QRDetectionEvent tylko raz dla nowej prezentacji kodu QR.
        """
        t_start = time.perf_counter()
        code = self.read(frame) or ""
        elapsed_sec = max(time.perf_counter() - t_start, 1e-6)
        self._last_processing_fps = round(1.0 / elapsed_sec, 2)

        now = time.monotonic()

        if not code:
            # Kod zniknął z kadru — sprawdź, czy minął czas wymagany do uzbrojenia (F-11)
            if (
                self._active_code is not None
                and (now - self._last_seen_ts) >= self.rearm_absence_seconds
            ):
                self._active_code = None
                self._event_emitted = False
            return None

        # Kod jest widoczny w bieżącej klatce
        self._last_seen_ts = now

        if code == self._active_code and self._event_emitted:
            # Nadal trwa ta sama nieprzerwana prezentacja kodu
            return None

        # Nowy kod lub ponowne pokazanie po zniknięciu z kadru
        self._active_code = code
        self._event_emitted = True

        return QRDetectionEvent(
            code=code,
            detected_at_monotonic=now,
            decode_time_ms=round(elapsed_sec * 1000, 2),
            processing_fps=self._last_processing_fps,
        )

    @property
    def processing_fps(self) -> float:
        return self._last_processing_fps

    def reset_state(self) -> None:
        self._active_code = None
        self._last_seen_ts = 0.0
        self._event_emitted = False