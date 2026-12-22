"""Chunk documents created before the document_chunks table existed. Safe to re-run."""

from sqlalchemy.orm import Session

from app.database import get_engine, init_db
from app.dependencies import get_document_service


def main() -> None:
    init_db()
    with Session(get_engine(), expire_on_commit=False) as session:
        chunked = get_document_service().add_missing_chunks(session)
    print(f"Added chunks to {chunked} documents.")


if __name__ == "__main__":
    main()
