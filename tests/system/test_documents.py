import httpx

from tests.factory_types import JsonFactory

UNKNOWN_ID = "00000000-0000-0000-0000-000000000000"


def test_document_gets_a_summary(create_client: JsonFactory, create_document: JsonFactory) -> None:
    client = create_client()

    document = create_document(
        client["id"], "Meeting notes", "First point. Second point. Third point."
    )

    assert document["summary"] == "First point. Second point."


def test_document_for_unknown_client_is_not_found(api: httpx.Client) -> None:
    response = api.post(f"/clients/{UNKNOWN_ID}/documents", json={"title": "t", "content": "c"})

    assert response.status_code == 404
