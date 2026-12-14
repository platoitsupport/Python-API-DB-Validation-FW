from collections.abc import Iterator

import pytest
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.orm import Session

from platoit_qa.api.booking_api import BookingApi
from platoit_qa.db.booking_repository import BookingRepository
from platoit_qa.settings import Settings


@pytest.fixture(scope="session")
def settings() -> Settings:
    return Settings()


@pytest.fixture(scope="session")
def booking_api(settings: Settings) -> Iterator[BookingApi]:
    api = BookingApi(settings)
    try:
        health = api.health()
        health.raise_for_status()
        if health.json().get("status") != "ok":
            raise RuntimeError("The reference API health endpoint did not return status 'ok'.")
        yield api
    finally:
        api.close()


@pytest.fixture(scope="session")
def database_engine(settings: Settings) -> Iterator[Engine]:
    engine = create_engine(settings.database_url, pool_pre_ping=True)
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def database_session(database_engine: Engine) -> Iterator[Session]:
    with Session(database_engine, expire_on_commit=False) as session:
        yield session


@pytest.fixture
def booking_repository(database_session: Session) -> BookingRepository:
    return BookingRepository(database_session)


@pytest.fixture
def created_booking_ids(
    booking_repository: BookingRepository,
) -> Iterator[list[int]]:
    booking_ids: list[int] = []
    yield booking_ids
    booking_repository.delete_by_ids(booking_ids)
