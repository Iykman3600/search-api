from collections.abc import Iterator
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, make_url, text

from app.config import get_settings
from app.database import get_engine
from app.main import create_app
from tests.factory_types import Json, JsonFactory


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


@pytest.fixture(autouse=True)
def clean_tables(api: TestClient) -> None:
    with get_engine().begin() as connection:
        connection.execute(text("TRUNCATE clients CASCADE"))


@pytest.fixture
def client_payload() -> JsonFactory:
    def build(**overrides: Any) -> Json:
        payload: Json = {
            "first_name": "John",
            "last_name": "Doe",
            "email": "john.doe@neviswealth.com",
            "description": "Long-term client focused on retirement planning.",
            "social_links": ["https://www.linkedin.com/in/johndoe"],
        }
        return payload | overrides

    return build


@pytest.fixture
def create_client(api: TestClient, client_payload: JsonFactory) -> JsonFactory:
    def create(**overrides: Any) -> Json:
        response = api.post("/clients", json=client_payload(**overrides))
        assert response.status_code == 201, response.text
        body: Json = response.json()
        return body

    return create
