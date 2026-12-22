import logging
import time
import uuid

from sqlalchemy.orm import Session

from app.config import Settings
from app.errors import ClientNotFoundError, GenerationError
from app.repositories.clients import ClientRepository
from app.repositories.documents import ChunkMatch, DocumentRepository
from app.schemas import Answer, Citation
from app.services.utils.prompt import (
    NOT_ENOUGH_INFORMATION,
    SYSTEM_PROMPT,
    build_prompt,
    find_citations,
    says_not_enough_information,
)
from app.utils.embeddings import Embedder
from app.utils.generation import TextGenerator

logger = logging.getLogger("app.answers")


class AnswerService:
    """Answers questions from retrieved document chunks, with citations."""

    def __init__(
        self,
        clients: ClientRepository,
        documents: DocumentRepository,
        embedder: Embedder,
        generator: TextGenerator,
        settings: Settings,
    ) -> None:
        self._clients = clients
        self._documents = documents
        self._embedder = embedder
        self._generator = generator
        self._settings = settings

    def answer(self, session: Session, question: str, client_id: uuid.UUID | None) -> Answer:
        start = time.perf_counter()
        sources = self.retrieve(session, question, client_id)
        retrieval_ms = _milliseconds_since(start)
        # Give the connection back: generation is slow, and search needs the pool.
        session.close()

        start = time.perf_counter()
        try:
            answer = self._answer_from(question, sources)
        except GenerationError as error:
            logger.error(
                "retrieval_ms=%.1f generation_ms=%.1f sources=%d failed=%s",
                retrieval_ms,
                _milliseconds_since(start),
                len(sources),
                error,
            )
            raise
        # Counts and times only: questions and documents contain client data.
        logger.info(
            "retrieval_ms=%.1f generation_ms=%.1f sources=%d answered=%s",
            retrieval_ms,
            _milliseconds_since(start),
            len(sources),
            answer.answered,
        )
        return answer

    def retrieve(
        self, session: Session, question: str, client_id: uuid.UUID | None
    ) -> list[ChunkMatch]:
        if client_id is not None and self._clients.get(session, client_id) is None:
            raise ClientNotFoundError(client_id)
        return self._documents.search_chunks(
            session,
            self._embedder.embed_query(question),
            self._settings.min_similarity,
            self._settings.max_sources,
            client_id,
        )

    def _answer_from(self, question: str, sources: list[ChunkMatch]) -> Answer:
        not_answered = Answer(answered=False, answer=NOT_ENOUGH_INFORMATION, citations=[])
        if not sources:
            return not_answered

        text = self._generator.generate(SYSTEM_PROMPT, build_prompt(question, sources))
        cited_numbers = find_citations(text)
        # An invented source number means the answer can't be trusted, so refuse it as well.
        has_invalid_citation = any(not 1 <= number <= len(sources) for number in cited_numbers)
        if says_not_enough_information(text) or not cited_numbers or has_invalid_citation:
            return not_answered

        citations = [_to_citation(number, sources[number - 1]) for number in cited_numbers]
        return Answer(answered=True, answer=text, citations=citations)


def _to_citation(number: int, source: ChunkMatch) -> Citation:
    return Citation(
        source=number,
        document_id=source.document_id,
        client_id=source.client_id,
        title=source.title,
        similarity=round(source.similarity, 4),
    )


def _milliseconds_since(start: float) -> float:
    return (time.perf_counter() - start) * 1000
