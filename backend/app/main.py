from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import settings
from app.core.database import create_db_and_tables
from app.core.errors import APIError, api_error_handler, validation_error_handler
from app.services.scoring import load_scoring_service
from fastapi.exceptions import RequestValidationError


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    create_db_and_tables()
    yield


# Loading at import time keeps one immutable model set per worker process. It also
# happens before ASGI test/server threads start (XGBoost/OpenMP is safer this way).
load_scoring_service()

app = FastAPI(
    title="CreditSaathi API",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_exception_handler(APIError, api_error_handler)
app.add_exception_handler(RequestValidationError, validation_error_handler)
app.include_router(api_router)
