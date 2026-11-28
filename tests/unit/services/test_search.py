from unittest.mock import Mock

import pytest

from app.config import Settings
from app.models import Client, Document
from app.repositories.clients import ClientRepository
from app.repositories.documents import DocumentRepository
from app.services.search import SearchService
from tests.fakes import FakeEmbedder

SETTINGS = Settings(min_similarity=0.42, max_results=7)


@pytest.fixture
def clients(client: Client) -> Mock:
    repository = Mock(spec=ClientRepository)
    repository.search.return_value = [(client, 1.0)]
    return repository


@pytest.fixture
def documents(document: Document) -> Mock:
    repository = Mock(spec=DocumentRepository)
    repository.search_by_embedding.return_value = [(document, 0.812345)]
    return repository


@pytest.fixture
def service(clients: Mock, documents: Mock) -> SearchService:
    return SearchService(clients, documents, FakeEmbedder(), SETTINGS)


def test_clients_come_before_documents(service: SearchService, session: Mock) -> None:
    results = service.search(session, "john")

    assert [result.type for result in results] == ["client", "document"]


def test_client_search_receives_the_normalized_query(
    service: SearchService, clients: Mock, session: Mock
) -> None:
    service.search(session, "Nevis Wealth!")

    clients.search.assert_called_once_with(session, "neviswealth", SETTINGS.max_results)


def test_query_without_letters_or_digits_skips_client_search(
    service: SearchService, clients: Mock, documents: Mock, session: Mock
) -> None:
    service.search(session, "%_'")

    clients.search.assert_not_called()
    documents.search_by_embedding.assert_called_once()


def test_document_search_uses_query_embedding_and_settings(
    service: SearchService, documents: Mock, session: Mock
) -> None:
    results = service.search(session, "address proof")

    documents.search_by_embedding.assert_called_once_with(
        session,
        FakeEmbedder().embed_query("address proof"),
        SETTINGS.min_similarity,
        SETTINGS.max_results,
    )
    assert results[-1].score == 0.8123
