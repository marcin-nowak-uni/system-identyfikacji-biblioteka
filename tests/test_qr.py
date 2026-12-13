from pathlib import Path

import cv2
import numpy as np
import pytest
import qrcode

from app.camera.qr_reader import QRReader

def test_read_valid_qr():
    qr = qrcode.QRCode(border=4)
    qr.add_data("TEST-123")
    qr.make(fit=True)

    matrix = np.array(qr.get_matrix(), dtype=np.uint8)
    image = cv2.resize(
        (1 - matrix) * 255,
        None,
        fx=8,
        fy=8,
        interpolation=cv2.INTER_NEAREST
    )
    frame = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)

    reader = QRReader()

    assert reader.read(frame) == "TEST-123"


def test_no_qr():
    frame = np.zeros((300, 300, 3), dtype=np.uint8)

    reader = QRReader()

    assert reader.read(frame) is None

@pytest.mark.parametrize("filename, expected", [
    ("qr_prosto.jpg", "TEST-123"),
    ("qr_pod_katem.jpg", "TEST-123"),
    ("qr_z_daleka.jpg", "TEST-123"),
    ("bez_qr.jpg", None),
])
def test_real_photos(filename, expected):
    path = Path(__file__).parent / "fixtures" / filename
    frame = cv2.imread(str(path))

    assert frame is not None, f"Nie można wczytać: {path}"

    reader = QRReader()
    assert reader.read(frame) == expected


def test_no_duplicate_event():
    path = Path(__file__).parent / "fixtures" / "qr_prosto.jpg"
    frame = cv2.imread(str(path))

    assert frame is not None

    reader = QRReader()

    first = reader.process_frame(frame)
    second = reader.process_frame(frame)

    assert first is not None
    assert first.code == "TEST-123"
    assert second is None



def test_new_event_after_disappearance(monkeypatch):
    path = Path(__file__).parent / "fixtures" / "qr_prosto.jpg"
    frame = cv2.imread(str(path))

    assert frame is not None

    blank = np.zeros_like(frame)
    clock = [100.0]

    monkeypatch.setattr(
        "app.camera.qr_reader.time.monotonic",
        lambda: clock[0]
    )

    reader = QRReader(rearm_absence_seconds=2.0)

    first = reader.process_frame(frame)
    assert first is not None

    # Kod znika z obrazu
    clock[0] = 100.5
    assert reader.process_frame(blank) is None

    # Mijają ponad 2 sekundy nieobecności
    clock[0] = 102.1
    reader.process_frame(blank)

    # Kod pojawia się ponownie
    clock[0] = 102.2
    second = reader.process_frame(frame)

    assert second is not None
    assert second.code == "TEST-123"
