import uuid
from unittest.mock import Mock

import pytest

from app.errors import ClientNotFoundError
from app.models import Client, Document
from app.repositories.clients import ClientRepository
from app.repositories.documents import DocumentRepository
from app.schemas import DocumentCreate
from app.services.documents import DocumentService
from tests.fakes import FakeEmbedder

DATA = DocumentCreate(title="Utility bill", content="March bill. Paid in full. Thank you.")


@pytest.fixture
def clients(client: Client) -> Mock:
    repository = Mock(spec=ClientRepository)
    repository.get.return_value = client
    return repository


@pytest.fixture
def documents() -> Mock:
    repository = Mock(spec=DocumentRepository)
    repository.add.side_effect = lambda _, document: document
    return repository


@pytest.fixture
def service(clients: Mock, documents: Mock) -> DocumentService:
    return DocumentService(clients, documents, FakeEmbedder())


def test_create_adds_summary_and_embedding_of_title_and_content(
    service: DocumentService, documents: Mock, session: Mock
) -> None:
    client_id = uuid.uuid4()

    document = service.create(session, client_id, DATA)

    documents.add.assert_called_once_with(session, document)
    assert document.client_id == client_id
    assert document.summary == "March bill. Paid in full."
    assert document.embedding == FakeEmbedder().embed_passage(f"{DATA.title}\n{DATA.content}")


def test_create_embeds_the_title_with_each_chunk(service: DocumentService, session: Mock) -> None:
    long_document = DocumentCreate(title="Meeting notes", content="word " * 250)

    document = service.create(session, uuid.uuid4(), long_document)

    assert [chunk.position for chunk in document.chunks] == [0, 1]
    for chunk in document.chunks:
        assert chunk.embedding == FakeEmbedder().embed_passage(f"Meeting notes\n{chunk.text}")


def test_add_missing_chunks_saves_chunks_for_each_document(
    service: DocumentService, documents: Mock, document: Document, session: Mock
) -> None:
    documents.list_without_chunks.return_value = [document]

    assert service.add_missing_chunks(session) == 1

    documents.add.assert_called_once_with(session, document)
    assert [chunk.text for chunk in document.chunks] == ["Electricity bill."]


def test_create_for_unknown_client_raises_and_saves_nothing(
    service: DocumentService, clients: Mock, documents: Mock, session: Mock
) -> None:
    clients.get.return_value = None

    with pytest.raises(ClientNotFoundError):
        service.create(session, uuid.uuid4(), DATA)

    documents.add.assert_not_called()
