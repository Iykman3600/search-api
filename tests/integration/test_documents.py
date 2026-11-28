import uuid

import pytest
from fastapi.testclient import TestClient

from tests.factory_types import JsonFactory


def test_create_document_returns_document_with_summary(
    create_client: JsonFactory, create_document: JsonFactory
) -> None:
    client = create_client()

    body = create_document(client["id"])

    assert body["client_id"] == client["id"]
    assert body["title"] == "Utility bill"
    assert body["summary"].startswith("Electricity bill for March 2024.")
    assert "embedding" not in body


def test_document_for_unknown_client_returns_404(
    api: TestClient, document_payload: JsonFactory
) -> None:
    response = api.post(f"/clients/{uuid.uuid4()}/documents", json=document_payload())

    assert response.status_code == 404
    assert "not found" in response.json()["detail"]


def test_document_for_malformed_client_id_returns_422(
    api: TestClient, document_payload: JsonFactory
) -> None:
    response = api.post("/clients/not-a-uuid/documents", json=document_payload())

    assert response.status_code == 422


@pytest.mark.parametrize("overrides", [{"title": "  "}, {"content": ""}, {"title": "x" * 201}])
def test_invalid_document_is_rejected(
    api: TestClient,
    create_client: JsonFactory,
    document_payload: JsonFactory,
    overrides: dict[str, str],
) -> None:
    client = create_client()

    response = api.post(f"/clients/{client['id']}/documents", json=document_payload(**overrides))

    assert response.status_code == 422
