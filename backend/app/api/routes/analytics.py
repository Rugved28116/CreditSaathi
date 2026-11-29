from typing import Annotated, Any

from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.core.database import get_session
from app.core.security import require_demo_access
from app.services import aggregates

router = APIRouter(tags=["analytics"], dependencies=[Depends(require_demo_access)])
SessionDependency = Annotated[Session, Depends(get_session)]


@router.get("/overview")
def get_overview(session: SessionDependency) -> dict[str, Any]:
    return aggregates.overview(session)


@router.get("/fairness")
def get_fairness(session: SessionDependency) -> dict[str, Any]:
    return aggregates.fairness(session)


@router.get("/transfer")
def get_transfer(session: SessionDependency) -> dict[str, Any]:
    return aggregates.transfer(session)
