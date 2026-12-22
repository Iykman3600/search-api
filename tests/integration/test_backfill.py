from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_engine
from app.services.documents import DocumentService
from tests.factory_types import JsonFactory
from tests.fakes import FakeGenerator


def test_backfill_chunks_old_documents_once(
    api: TestClient,
    generator: FakeGenerator,
    document_service: DocumentService,
    create_client: JsonFactory,
    create_document: JsonFactory,
) -> None:
    client = create_client()
    create_document(client["id"])
    create_document(client["id"], title="Notes", content="word " * 250)
    with get_engine().begin() as connection:
        connection.execute(text("DELETE FROM document_chunks"))
    create_document(client["id"], title="Passport")  # already has its chunk

    with Session(get_engine(), expire_on_commit=False) as session:
        assert document_service.add_missing_chunks(session) == 2
        assert document_service.add_missing_chunks(session) == 0
        chunk_count = session.scalar(text("SELECT count(*) FROM document_chunks"))

    assert chunk_count == 4
    answer = api.post("/answers", json={"question": "electricity bill"}).json()
    assert answer["answered"] is True
