from collections.abc import Iterator

from sqlalchemy import inspect, text
from sqlalchemy.pool import NullPool
from sqlmodel import Session, SQLModel, create_engine

from app.core.config import settings
# Import table models before creating metadata.
from app.models.applicant import Applicant  # noqa: F401

database_url = settings.database_url
if database_url.startswith("postgresql://"):
    database_url = database_url.replace("postgresql://", "postgresql+psycopg://", 1)
is_sqlite = database_url.startswith("sqlite")
engine = create_engine(
    database_url,
    connect_args=(
        {"check_same_thread": False}
        if is_sqlite
        else {"prepare_threshold": None, "sslmode": settings.database_sslmode}
    ),
    poolclass=None if is_sqlite else NullPool,
    pool_pre_ping=not is_sqlite,
)


def create_db_and_tables() -> None:
    SQLModel.metadata.create_all(engine)
    # This project predates migrations. Preserve local prototype data while adding
    # the one integration column introduced by the real scorer.
    if is_sqlite and "warnings" not in {
        column["name"] for column in inspect(engine).get_columns("applicants")
    }:
        with engine.begin() as connection:
            connection.execute(text("ALTER TABLE applicants ADD COLUMN warnings JSON NOT NULL DEFAULT '[]'"))


def get_session() -> Iterator[Session]:
    with Session(engine) as session:
        yield session
