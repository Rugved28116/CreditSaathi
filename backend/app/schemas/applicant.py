from datetime import date, datetime, timezone
from typing import Annotated

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    JsonValue,
    StrictBool,
    StrictStr,
    field_validator,
)


NonEmptyString = Annotated[StrictStr, Field(min_length=1)]


class StrictSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ApplicantIdentity(StrictSchema):
    name_tag: NonEmptyString

    @field_validator("name_tag")
    @classmethod
    def reject_blank_name(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("name_tag must not be blank")
        return value.strip()


class ModelInputData(StrictSchema):
    """Only fields passed to the CreditSaathi ML preprocessing module."""

    values: dict[str, JsonValue]


class AuditOnlyData(StrictSchema):
    date_of_birth: date
    state: NonEmptyString
    fairness_attributes: dict[str, JsonValue]
    traditional_inputs: dict[str, JsonValue]

    @field_validator("state")
    @classmethod
    def reject_blank_state(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("state must not be blank")
        return value.strip()


class ScoringResults(StrictSchema):
    cs_pd: float
    cs_score: int
    cs_decision: StrictBool
    cs_why: dict[str, JsonValue]
    trad_decision: StrictBool
    trad_why: StrictStr
    model_version: NonEmptyString
    warnings: list[StrictStr]


class TransferLearningResults(StrictSchema):
    values: dict[str, dict[str, JsonValue]]


class ApplicantResponse(StrictSchema):
    id: int
    identity: ApplicantIdentity
    inputs: ModelInputData
    audit: AuditOnlyData
    scoring: ScoringResults
    transfer: TransferLearningResults | None
    created_at: datetime
    updated_at: datetime

    @field_validator("created_at", "updated_at")
    @classmethod
    def normalize_utc(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)
