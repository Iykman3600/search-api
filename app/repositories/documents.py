from sqlalchemy.orm import Session

from app.models import Document


class DocumentRepository:
    """Database access for documents."""

    def add(self, session: Session, document: Document) -> Document:
        session.add(document)
        session.commit()
        return document
