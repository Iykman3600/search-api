from sqlalchemy.orm import Session

from app.config import Settings
from app.repositories.clients import ClientRepository
from app.repositories.documents import DocumentRepository
from app.schemas import ClientRead, ClientResult, DocumentRead, DocumentResult, SearchResult
from app.utils.embeddings import Embedder
from app.utils.text import normalize


class SearchService:
    """Searches clients by text and documents by meaning."""

    def __init__(
        self,
        clients: ClientRepository,
        documents: DocumentRepository,
        embedder: Embedder,
        settings: Settings,
    ) -> None:
        self._clients = clients
        self._documents = documents
        self._embedder = embedder
        self._settings = settings

    def search(self, session: Session, query: str) -> list[SearchResult]:
        # Clients first: substring and cosine scores are on different scales, so they aren't merged.
        return [*self._search_clients(session, query), *self._search_documents(session, query)]

    def _search_clients(self, session: Session, query: str) -> list[ClientResult]:
        normalized_query = normalize(query)
        if not normalized_query:
            return []
        matches = self._clients.search(session, normalized_query, self._settings.max_results)
        return [
            ClientResult(score=score, client=ClientRead.model_validate(client))
            for client, score in matches
        ]

    def _search_documents(self, session: Session, query: str) -> list[DocumentResult]:
        matches = self._documents.search_by_embedding(
            session,
            self._embedder.embed_query(query),
            self._settings.min_similarity,
            self._settings.max_results,
        )
        return [
            DocumentResult(score=round(score, 4), document=DocumentRead.model_validate(document))
            for document, score in matches
        ]
