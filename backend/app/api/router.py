from fastapi import APIRouter

from app.api.routes.applicants import router as applicants_router
from app.api.routes.analytics import router as analytics_router
from app.api.routes.health import router as health_router
from app.api.routes.meta import router as meta_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(meta_router)
api_router.include_router(applicants_router)
api_router.include_router(analytics_router)
