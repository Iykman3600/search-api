from sqlalchemy import Float, select
from sqlalchemy.orm import Session

from app.models import Document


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
