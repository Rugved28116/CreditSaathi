from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from app.core.database import get_session
from app.main import app


@pytest.fixture
def test_engine():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    yield engine
    SQLModel.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def session(test_engine) -> Iterator[Session]:
    with Session(test_engine) as db_session:
        yield db_session


@pytest.fixture
def client(test_engine, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    def override_get_session() -> Iterator[Session]:
        with Session(test_engine) as db_session:
            yield db_session

    monkeypatch.setattr(
        "app.main.create_db_and_tables", lambda: SQLModel.metadata.create_all(test_engine)
    )
    app.dependency_overrides[get_session] = override_get_session
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
