from app.schemas.health import MLStatus
from app.services.scoring import get_model_status


def get_ml_status() -> MLStatus:
    configured, detail, model_version = get_model_status()
    return MLStatus(
        configured=configured,
        status="loaded" if configured else "not_configured",
        detail=detail,
        model_version=model_version,
    )
