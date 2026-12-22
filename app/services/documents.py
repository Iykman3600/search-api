import uuid

from sqlalchemy.orm import Session

from app.errors import ClientNotFoundError
from app.models import Document, DocumentChunk
from app.repositories.clients import ClientRepository
from app.repositories.documents import DocumentRepository
from app.schemas import DocumentCreate
from app.services.utils.chunks import split_into_chunks
from app.services.utils.summary import summarize
from app.utils.embeddings import Embedder


class DocumentService:
    """Creates documents with a summary, an embedding and chunks."""

    def __init__(
        self, clients: ClientRepository, documents: DocumentRepository, embedder: Embedder
    ) -> None:
        self._clients = clients
        self._documents = documents
        self._embedder = embedder

    def create(self, session: Session, client_id: uuid.UUID, data: DocumentCreate) -> Document:
        if self._clients.get(session, client_id) is None:
            raise ClientNotFoundError(client_id)
        document = Document(
            client_id=client_id,
            title=data.title,
            content=data.content,
            summary=summarize(data.content),
            embedding=self._embedder.embed_passage(f"{data.title}\n{data.content}"),
            chunks=self._build_chunks(data.title, data.content),
        )
        return self._documents.add(session, document)

    def add_missing_chunks(self, session: Session) -> int:
        """Chunk documents that have none, and return how many there were."""
        documents = self._documents.list_without_chunks(session)
        for document in documents:
            document.chunks = self._build_chunks(document.title, document.content)
            self._documents.add(session, document)
        return len(documents)

    def _build_chunks(self, title: str, content: str) -> list[DocumentChunk]:
        chunks = []
        for position, text in enumerate(split_into_chunks(content)):
            embedding = self._embedder.embed_passage(f"{title}\n{text}")
            chunks.append(DocumentChunk(position=position, text=text, embedding=embedding))
        return chunks
