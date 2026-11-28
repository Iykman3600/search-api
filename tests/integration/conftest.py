from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, make_url, text

from app.config import get_settings
from app.main import create_app


@pytest.fixture(scope="session")
def test_database() -> None:
    """Create the test database if it doesn't exist."""
    target = make_url(get_settings().database_url)
    admin = create_engine(target.set(database="postgres"), isolation_level="AUTOCOMMIT")
    with admin.connect() as connection:
        exists = connection.scalar(
            text("SELECT 1 FROM pg_database WHERE datname = :name"), {"name": target.database}
        )
        if not exists:
            connection.execute(text(f'CREATE DATABASE "{target.database}"'))
    admin.dispose()


@pytest.fixture(scope="session")
def api(test_database: None) -> Iterator[TestClient]:
    with TestClient(create_app()) as client:
        yield client
