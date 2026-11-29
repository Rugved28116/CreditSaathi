from typing import Any

from sqlmodel import Session

from app.core.errors import APIError
from app.models.applicant import Applicant
from app.repositories import applicants as repository
from app.schemas.applicant import (
    ApplicantIdentity,
    ApplicantResponse,
    AuditOnlyData,
    ModelInputData,
    ScoringResults,
    TransferLearningResults,
)
from app.services.scoring import ArtifactScoringService


def require_applicant(session: Session, applicant_id: int) -> Applicant:
    applicant = repository.get_applicant(session, applicant_id)
    if applicant is None:
        raise APIError(404, "APPLICANT_NOT_FOUND", "Applicant was not found.")
    return applicant


def list_applicants(session: Session, search: str | None) -> list[ApplicantResponse]:
    return [to_response(item) for item in repository.list_applicants(session, search)]


def delete_applicant(session: Session, applicant_id: int) -> None:
    applicant = require_applicant(session, applicant_id)
    repository.delete_applicant(session, applicant)


def applicant_values(
    form: dict[str, Any], result: dict[str, Any], scorer: ArtifactScoringService
) -> dict[str, Any]:
    """Map the ML team's form/result contract to the existing applicants table."""
    return {
        "name_tag": form["name_tag"],
        "inputs": {
            "values": {
                name: form[name]
                for name in scorer.model_input_names
                if name != "name_tag" and name in form
            }
        },
        "audit": {
            "date_of_birth": form["date_of_birth"],
            "state": form["state"],
            "fairness_attributes": {
                "gender": form["gender"],
                "homemaker": form["homemaker"],
            },
            "traditional_inputs": {"bureau_score": form["bureau_score"]},
        },
        "cs_pd": result["creditsaathi"]["pd"],
        "cs_score": result["creditsaathi"]["score"],
        "cs_decision": result["creditsaathi"]["approved"],
        "cs_why": result["creditsaathi"]["why"],
        "trad_decision": result["traditional"]["approved"],
        "trad_why": result["traditional"]["why"],
        "transfer": result["transfer"],
        "model_version": result["model_version"],
        "warnings": result["warnings"],
    }


def create_scored_applicant(
    session: Session, form: dict[str, Any], result: dict[str, Any], scorer: ArtifactScoringService
) -> Applicant:
    return repository.create_applicant(session, Applicant(**applicant_values(form, result, scorer)))


def update_scored_applicant(
    session: Session,
    applicant: Applicant,
    form: dict[str, Any],
    result: dict[str, Any],
    scorer: ArtifactScoringService,
) -> Applicant:
    return repository.update_applicant(session, applicant, applicant_values(form, result, scorer))


def to_response(applicant: Applicant) -> ApplicantResponse:
    if applicant.id is None:
        raise ValueError("Persisted applicant must have an ID.")

    return ApplicantResponse(
        id=applicant.id,
        identity=ApplicantIdentity(name_tag=applicant.name_tag),
        inputs=ModelInputData.model_validate(applicant.inputs),
        audit=AuditOnlyData.model_validate(applicant.audit),
        scoring=ScoringResults(
            cs_pd=applicant.cs_pd,
            cs_score=applicant.cs_score,
            cs_decision=applicant.cs_decision,
            cs_why=applicant.cs_why,
            trad_decision=applicant.trad_decision,
            trad_why=applicant.trad_why,
            model_version=applicant.model_version,
            warnings=applicant.warnings,
        ),
        transfer=(
            TransferLearningResults(values=applicant.transfer)
            if applicant.transfer is not None
            else None
        ),
        created_at=applicant.created_at,
        updated_at=applicant.updated_at,
    )
