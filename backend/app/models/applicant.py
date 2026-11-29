from datetime import datetime, timezone
from typing import Any

from sqlalchemy import JSON, Column, DateTime, Text
from sqlmodel import Field, SQLModel


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Applicant(SQLModel, table=True):
    __tablename__ = "applicants"

    id: int | None = Field(default=None, primary_key=True)
    name_tag: str = Field(index=True)
    inputs: dict[str, Any] = Field(sa_column=Column(JSON, nullable=False))
    audit: dict[str, Any] = Field(sa_column=Column(JSON, nullable=False))

    cs_pd: float | None = Field(default=None)
    cs_score: float | None = Field(default=None)
    cs_decision: bool | None = Field(default=None)
    cs_why: dict[str, Any] | None = Field(
        default=None, sa_column=Column(JSON, nullable=True)
    )
    trad_decision: bool | None = Field(default=None)
    trad_why: str | None = Field(default=None, sa_column=Column(Text, nullable=True))
    transfer: dict[str, Any] | None = Field(
        default=None, sa_column=Column(JSON, nullable=True)
    )
    model_version: str | None = Field(default=None)
    warnings: list[str] = Field(default_factory=list, sa_column=Column(JSON, nullable=False))

    created_at: datetime = Field(
        default_factory=utc_now,
        sa_column=Column(DateTime(timezone=True), nullable=False),
    )
    updated_at: datetime = Field(
        default_factory=utc_now,
        sa_column=Column(DateTime(timezone=True), nullable=False),
    )
