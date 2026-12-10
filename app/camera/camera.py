import os
import threading
import time
from dataclasses import dataclass
from typing import Optional, Tuple

import cv2
import numpy as np


@dataclass
class CameraStatus:
    connected: bool
    source: str
    resolution: Tuple[int, int]
    meets_1080p: bool
    stream_fps: float
    last_error: Optional[str] = None


class NetworkCamera:
    """Obsługa strumienia kamery sieciowej (RTSP/HTTP) w osobnym wątku."""

    MIN_WIDTH = 1920
    MIN_HEIGHT = 1080

    def __init__(
        self,
        source: Optional[str] = None,
        reconnect_delay: float = 2.0,
        frame_timeout: float = 3.0,
    ) -> None:
        raw_source = source if source is not None else os.getenv("CAMERA_URL", "0")
        self.source: int | str = int(raw_source) if raw_source.isdigit() else raw_source
        self.reconnect_delay = reconnect_delay
        self.frame_timeout = frame_timeout

        self._cap: Optional[cv2.VideoCapture] = None
        self._lock = threading.Lock()
        self._latest_frame: Optional[np.ndarray] = None
        self._last_frame_ts: float = 0.0

        self._connected = False
        self._last_error: Optional[str] = None
        self._resolution: Tuple[int, int] = (0, 0)
        self._stream_fps: float = 0.0

        self._running = False
        self._thread: Optional[threading.Thread] = None

    def start(self) -> None:
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._capture_loop, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._running = False
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=2.0)
        self._release_capture()

    def _open_capture(self) -> bool:
        self._release_capture()
        cap = cv2.VideoCapture(self.source)
        # Minimalizacja bufora wewnętrznego OpenCV dla strumieni sieciowych
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.MIN_WIDTH)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.MIN_HEIGHT)

        if not cap.isOpened():
            self._connected = False
            self._last_error = f"Nie można otworzyć strumienia kamery: {self.source}"
            cap.release()
            return False

        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self._resolution = (width, height)
        self._cap = cap
        self._connected = True
        self._last_error = None
        return True

    def _release_capture(self) -> None:
        if self._cap is not None:
            self._cap.release()
            self._cap = None
        self._connected = False

    def _capture_loop(self) -> None:
        frames_counter = 0
        fps_window_start = time.monotonic()

        while self._running:
            if self._cap is None or not self._cap.isOpened():
                if not self._open_capture():
                    time.sleep(self.reconnect_delay)
                    continue

            ret, frame = self._cap.read()
            now = time.monotonic()

            if not ret or frame is None:
                self._connected = False
                self._last_error = "Utracono połączenie ze strumieniem kamery (brak klatki)."
                self._release_capture()
                time.sleep(self.reconnect_delay)
                continue

            with self._lock:
                self._latest_frame = frame
                self._last_frame_ts = now
                self._resolution = (frame.shape[1], frame.shape[0])
                self._connected = True
                self._last_error = None

            frames_counter += 1
            elapsed = now - fps_window_start
            if elapsed >= 1.0:
                self._stream_fps = round(frames_counter / elapsed, 2)
                frames_counter = 0
                fps_window_start = now

    def get_frame(self) -> Optional[np.ndarray]:
        """Zwraca najnowszą klatkę lub None, jeśli kamera nie odpowiada (F-01/F-06)."""
        with self._lock:
            if not self._connected or self._latest_frame is None:
                return None
            if (time.monotonic() - self._last_frame_ts) > self.frame_timeout:
                self._connected = False
                self._last_error = "Przekroczono limit czasu oczekiwania na klatkę."
                return None
            return self._latest_frame.copy()

    def get_status(self) -> CameraStatus:
        w, h = self._resolution
        return CameraStatus(
            connected=self._connected,
            source=str(self.source),
            resolution=self._resolution,
            meets_1080p=(w >= self.MIN_WIDTH and h >= self.MIN_HEIGHT),
            stream_fps=self._stream_fps,
            last_error=self._last_error,
        )