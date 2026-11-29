import secrets
from typing import Annotated

from fastapi import Header

from app.core.config import settings
from app.core.errors import APIError


def require_demo_access(x_demo_key: Annotated[str | None, Header()] = None) -> None:
    configured = settings.demo_access_key
    if configured is None:
        if settings.vercel or not settings.database_url.startswith("sqlite"):
            raise APIError(503, "ACCESS_CONTROL_NOT_CONFIGURED", "Demo access control is not configured.")
        return
    if x_demo_key is None or not secrets.compare_digest(x_demo_key, configured.get_secret_value()):
        raise APIError(401, "INVALID_DEMO_ACCESS_KEY", "A valid demo access key is required.")
