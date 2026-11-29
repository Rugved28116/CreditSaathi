from typing import Any

from sqlmodel import Session, col, select

from app.models.applicant import Applicant, utc_now


def create_applicant(session: Session, applicant: Applicant) -> Applicant:
    try:
        session.add(applicant)
        session.commit()
        session.refresh(applicant)
        return applicant
    except Exception:
        session.rollback()
        raise


def get_applicant(session: Session, applicant_id: int) -> Applicant | None:
    return session.get(Applicant, applicant_id)


def list_applicants(session: Session, search: str | None = None) -> list[Applicant]:
    statement = select(Applicant)
    if search and search.strip():
        statement = statement.where(col(Applicant.name_tag).ilike(f"%{search.strip()}%"))
    statement = statement.order_by(
        col(Applicant.created_at).desc(), col(Applicant.id).desc()
    )
    return list(session.exec(statement).all())


def update_applicant(
    session: Session, applicant: Applicant, changes: dict[str, Any]
) -> Applicant:
    try:
        for field_name, value in changes.items():
            if field_name in {"id", "created_at"}:
                continue
            setattr(applicant, field_name, value)
        applicant.updated_at = utc_now()
        session.add(applicant)
        session.commit()
        session.refresh(applicant)
        return applicant
    except Exception:
        session.rollback()
        raise


def delete_applicant(session: Session, applicant: Applicant) -> None:
    try:
        session.delete(applicant)
        session.commit()
    except Exception:
        session.rollback()
        raise
