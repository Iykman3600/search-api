import uuid
from dataclasses import dataclass

from sqlalchemy import Float, select
from sqlalchemy.orm import Session

from app.models import Client, Document, DocumentChunk


@dataclass(frozen=True)
class ChunkMatch:
    document_id: uuid.UUID
    client_id: uuid.UUID
    client_name: str
    title: str
    text: str
    similarity: float


class DocumentRepository:
    """Database access for documents."""

    def add(self, session: Session, document: Document) -> Document:
        session.add(document)
        session.commit()
        return document

    def list_without_chunks(self, session: Session) -> list[Document]:
        return list(session.scalars(select(Document).where(~Document.chunks.any())))

    def search_by_embedding(
        self, session: Session, embedding: list[float], min_similarity: float, limit: int
    ) -> list[tuple[Document, float]]:
        distance = Document.embedding.op("<=>", return_type=Float)(embedding)  # pgvector cosine
        statement = (
            select(Document, distance)
            .where(distance <= 1 - min_similarity)
            .order_by(distance)
            .limit(limit)
        )
        return [(document, 1 - float(dist)) for document, dist in session.execute(statement)]

    def search_chunks(
        self,
        session: Session,
        embedding: list[float],
        min_similarity: float,
        limit: int,
        client_id: uuid.UUID | None,
    ) -> list[ChunkMatch]:
        distance = DocumentChunk.embedding.op("<=>", return_type=Float)(embedding)
        conditions = [distance <= 1 - min_similarity]
        if client_id is not None:
            conditions.append(Document.client_id == client_id)
        statement = (
            select(DocumentChunk.text, Document.id, Document.title, Client, distance)
            .join(Document, Document.id == DocumentChunk.document_id)
            .join(Client, Client.id == Document.client_id)
            .where(*conditions)
            .order_by(distance)
            .limit(limit)
        )
        return [
            ChunkMatch(
                document_id=document_id,
                client_id=client.id,
                client_name=f"{client.first_name} {client.last_name}",
                title=title,
                text=text,
                similarity=1 - float(dist),
            )
            for text, document_id, title, client, dist in session.execute(statement)
        ]
