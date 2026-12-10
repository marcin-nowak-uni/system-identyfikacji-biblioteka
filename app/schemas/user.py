from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class VerificationStatus(str, Enum):
    VALID = "VALID"
    EMPTY_OR_UNREADABLE_CODE = "EMPTY_OR_UNREADABLE_CODE"
    INVALID_FORMAT = "INVALID_FORMAT"
    UNKNOWN_IDENTIFIER = "UNKNOWN_IDENTIFIER"
    INACTIVE_IDENTIFIER = "INACTIVE_IDENTIFIER"
    DATABASE_ERROR = "DATABASE_ERROR"


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    qr_identifier: str
    display_name: str
    is_active: bool


class QRVerifyRequest(BaseModel):
    code: Optional[str] = Field(
        default=None,
        description="Ciąg znaków odczytany z kodu QR przez moduł kamery",
        examples=["USER-TEST-001"],
    )


class QRVerifyResponse(BaseModel):
    verified: bool
    status: VerificationStatus
    message: str
    qr_identifier: Optional[str] = None
    user: Optional[UserRead] = None
    checked_at: datetime
    processing_time_ms: float