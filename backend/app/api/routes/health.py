from fastapi import APIRouter

from app.schemas.health import HealthResponse
from app.services.ml_status import get_ml_status

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    return HealthResponse(status="operational", ml_model=get_ml_status())
