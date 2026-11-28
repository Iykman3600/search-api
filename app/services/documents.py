import uuid

from sqlalchemy.orm import Session

from app.errors import ClientNotFoundError
from app.models import Document
from app.repositories.clients import ClientRepository
from app.repositories.documents import DocumentRepository
from app.schemas import DocumentCreate
from app.services.utils.summary import summarize
from app.utils.embeddings import Embedder


class DocumentService:
    """Creates documents with a summary and an embedding."""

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
        )
        return self._documents.add(session, document)
