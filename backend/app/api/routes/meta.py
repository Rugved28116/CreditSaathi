from fastapi import APIRouter

from app.core.errors import APIError
from app.services.scoring import ModelNotConfiguredError, require_configured_scoring_service

router = APIRouter(prefix="/meta", tags=["metadata"])


@router.get("/fields")
def get_fields() -> dict:
    try:
        return require_configured_scoring_service().fields_metadata()
    except ModelNotConfiguredError as exc:
        raise APIError(503, "MODEL_NOT_CONFIGURED", "Feature metadata is not configured.") from exc
