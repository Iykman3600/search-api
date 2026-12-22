import uuid
from unittest.mock import Mock

import pytest

from app.config import Settings
from app.errors import ClientNotFoundError, GenerationError
from app.models import Client
from app.repositories.clients import ClientRepository
from app.repositories.documents import ChunkMatch, DocumentRepository
from app.services.answers import AnswerService
from app.services.utils.prompt import NOT_ENOUGH_INFORMATION
from tests.fakes import FakeEmbedder, FakeGenerator

SETTINGS = Settings(min_similarity=0.42, max_sources=3)
SOURCE = ChunkMatch(
    document_id=uuid.uuid4(),
    client_id=uuid.uuid4(),
    client_name="John Doe",
    title="Utility bill",
    text="Amount due: CHF 84.20.",
    similarity=0.812345,
)


@pytest.fixture
def clients(client: Client) -> Mock:
    repository = Mock(spec=ClientRepository)
    repository.get.return_value = client
    return repository


@pytest.fixture
def documents() -> Mock:
    repository = Mock(spec=DocumentRepository)
    repository.search_chunks.return_value = [SOURCE]
    return repository


@pytest.fixture
def generator() -> FakeGenerator:
    return FakeGenerator()


@pytest.fixture
def service(clients: Mock, documents: Mock, generator: FakeGenerator) -> AnswerService:
    return AnswerService(clients, documents, FakeEmbedder(), generator, SETTINGS)


def test_answer_cites_the_retrieved_source(
    service: AnswerService, generator: FakeGenerator, session: Mock
) -> None:
    generator.answer = "CHF 84.20 is due [1]."

    answer = service.answer(session, "How much is due?", None)

    assert answer.answered
    assert answer.answer == "CHF 84.20 is due [1]."
    assert [(c.source, c.document_id, c.similarity) for c in answer.citations] == [
        (1, SOURCE.document_id, 0.8123)
    ]


def test_retrieval_uses_the_settings_and_the_client(
    service: AnswerService, documents: Mock, session: Mock
) -> None:
    client_id = uuid.uuid4()

    service.answer(session, "How much is due?", client_id)

    documents.search_chunks.assert_called_once_with(
        session,
        FakeEmbedder().embed_query("How much is due?"),
        SETTINGS.min_similarity,
        SETTINGS.max_sources,
        client_id,
    )


def test_nothing_retrieved_skips_the_model(
    service: AnswerService, documents: Mock, generator: FakeGenerator, session: Mock
) -> None:
    documents.search_chunks.return_value = []

    answer = service.answer(session, "How much is due?", None)

    assert (answer.answered, answer.answer) == (False, NOT_ENOUGH_INFORMATION)
    assert generator.prompts == []


@pytest.mark.parametrize(
    "generated",
    [
        "",
        "CHF 84.20 is due.",
        "CHF 84.20 is due [2].",
        "CHF 84.20 is due [1], by 30 April [7].",
        "CHF 84.20 is due [0].",
        NOT_ENOUGH_INFORMATION,
        f"{NOT_ENOUGH_INFORMATION} [1]",
    ],
)
def test_answer_without_valid_citations_is_not_answered(
    service: AnswerService, generator: FakeGenerator, session: Mock, generated: str
) -> None:
    generator.answer = generated

    answer = service.answer(session, "How much is due?", None)

    assert (answer.answered, answer.answer) == (False, NOT_ENOUGH_INFORMATION)
    assert answer.citations == []


def test_unknown_client_raises_before_retrieval(
    service: AnswerService, clients: Mock, documents: Mock, session: Mock
) -> None:
    clients.get.return_value = None

    with pytest.raises(ClientNotFoundError):
        service.answer(session, "How much is due?", uuid.uuid4())

    documents.search_chunks.assert_not_called()


def test_model_failure_is_passed_on(
    service: AnswerService, generator: FakeGenerator, session: Mock
) -> None:
    generator.error = GenerationError("ReadTimeout")

    with pytest.raises(GenerationError):
        service.answer(session, "How much is due?", None)
