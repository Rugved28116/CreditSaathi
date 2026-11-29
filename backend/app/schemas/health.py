from typing import Literal

from pydantic import BaseModel


class MLStatus(BaseModel):
    configured: bool
    status: Literal["loaded", "not_configured", "error"]
    detail: str
    model_version: str | None = None


class HealthResponse(BaseModel):
    status: Literal["operational"]
    ml_model: MLStatus
