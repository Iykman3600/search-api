from collections.abc import Iterator
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, make_url, text

from app.config import Settings, get_settings
from app.database import get_engine
from app.dependencies import get_answer_service, get_document_service, get_search_service
from app.main import create_app
from app.repositories.clients import ClientRepository
from app.repositories.documents import DocumentRepository
from app.services.answers import AnswerService
from app.services.documents import DocumentService
from app.services.search import SearchService
from tests.factory_types import Json, JsonFactory
from tests.fakes import FakeEmbedder, FakeGenerator

# The fake embedder's similarity scale differs from the real model's calibrated cutoff.
FAKE_MIN_SIMILARITY = 0.1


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
def shared_generator() -> FakeGenerator:
    return FakeGenerator()


@pytest.fixture
def generator(shared_generator: FakeGenerator) -> FakeGenerator:
    """The app's fake language model, reset for each test."""
    shared_generator.reset()
    return shared_generator


@pytest.fixture(scope="session")
def document_service() -> DocumentService:
    return DocumentService(ClientRepository(), DocumentRepository(), FakeEmbedder())


@pytest.fixture(scope="session")
def api(
    test_database: None, document_service: DocumentService, shared_generator: FakeGenerator
) -> Iterator[TestClient]:
    clients, documents, embedder = ClientRepository(), DocumentRepository(), FakeEmbedder()
    settings = Settings(min_similarity=FAKE_MIN_SIMILARITY)
    search_service = SearchService(clients, documents, embedder, settings)
    answer_service = AnswerService(clients, documents, embedder, shared_generator, settings)

    app = create_app()
    app.dependency_overrides[get_document_service] = lambda: document_service
    app.dependency_overrides[get_search_service] = lambda: search_service
    app.dependency_overrides[get_answer_service] = lambda: answer_service
    with TestClient(app) as client:
        yield client


@pytest.fixture(autouse=True)
def clean_tables(api: TestClient) -> None:
    with get_engine().begin() as connection:
        connection.execute(text("TRUNCATE clients, documents CASCADE"))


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
def document_payload() -> JsonFactory:
    def build(**overrides: Any) -> Json:
        payload: Json = {
            "title": "Utility bill",
            "content": "Electricity bill for March 2024. "
            "Issued to John Doe at 12 Lake Road, Zurich.",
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


@pytest.fixture
def create_document(api: TestClient, document_payload: JsonFactory) -> JsonFactory:
    def create(client_id: str, **overrides: Any) -> Json:
        response = api.post(f"/clients/{client_id}/documents", json=document_payload(**overrides))
        assert response.status_code == 201, response.text
        body: Json = response.json()
        return body

    return create
