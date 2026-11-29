from typing import Annotated, Any

from fastapi import APIRouter, Depends, Response, status
from sqlmodel import Session

from app.core.database import get_session
from app.core.errors import APIError
from app.core.security import require_demo_access
from app.schemas.applicant import ApplicantResponse
from app.services import applicants as service
from app.services.scoring import (
    FormValidationError,
    ModelNotConfiguredError,
    require_configured_scoring_service,
)

router = APIRouter(prefix="/applicants", tags=["applicants"], dependencies=[Depends(require_demo_access)])
SessionDependency = Annotated[Session, Depends(get_session)]


def model_not_configured() -> APIError:
    return APIError(
        status.HTTP_503_SERVICE_UNAVAILABLE,
        "MODEL_NOT_CONFIGURED",
        "Scoring models and features.json are not configured.",
    )


@router.get("", response_model=list[ApplicantResponse])
def list_applicants(
    session: SessionDependency, search: str | None = None
) -> list[ApplicantResponse]:
    return service.list_applicants(session, search)


@router.get("/{applicant_id}", response_model=ApplicantResponse)
def get_applicant(applicant_id: int, session: SessionDependency) -> ApplicantResponse:
    return service.to_response(service.require_applicant(session, applicant_id))


@router.delete("/{applicant_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_applicant(applicant_id: int, session: SessionDependency) -> Response:
    service.delete_applicant(session, applicant_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


def validate_and_score(payload: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any], Any]:
    try:
        scorer = require_configured_scoring_service()
    except ModelNotConfiguredError as exc:
        raise model_not_configured() from exc
    try:
        form = scorer.validate_form(payload)
        return form, scorer.score(form), scorer
    except FormValidationError as exc:
        raise APIError(status.HTTP_422_UNPROCESSABLE_CONTENT, "FIELD_VALIDATION_ERROR", str(exc)) from exc


@router.post("", response_model=ApplicantResponse, status_code=status.HTTP_201_CREATED)
def create_applicant(payload: dict[str, Any], session: SessionDependency) -> ApplicantResponse:
    form, result, scorer = validate_and_score(payload)
    return service.to_response(service.create_scored_applicant(session, form, result, scorer))


@router.put("/{applicant_id}", response_model=ApplicantResponse)
def update_applicant(
    applicant_id: int, payload: dict[str, Any], session: SessionDependency
) -> ApplicantResponse:
    applicant = service.require_applicant(session, applicant_id)
    form, result, scorer = validate_and_score(payload)
    return service.to_response(service.update_scored_applicant(session, applicant, form, result, scorer))
