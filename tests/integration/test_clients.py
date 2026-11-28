import pytest
from fastapi.testclient import TestClient

from tests.factory_types import JsonFactory


def test_create_client_returns_created_client(create_client: JsonFactory) -> None:
    body = create_client()

    assert body["first_name"] == "John"
    assert body["email"] == "john.doe@neviswealth.com"
    assert body["social_links"] == ["https://www.linkedin.com/in/johndoe"]
    assert {"id", "created_at"} <= body.keys()


def test_create_client_lowercases_email(create_client: JsonFactory) -> None:
    body = create_client(email="John.Doe@NevisWealth.com")

    assert body["email"] == "john.doe@neviswealth.com"


def test_create_client_with_only_required_fields(api: TestClient) -> None:
    payload = {"first_name": "Ana", "last_name": "Silva", "email": "ana@example.com"}

    response = api.post("/clients", json=payload)

    assert response.status_code == 201
    assert response.json()["description"] is None
    assert response.json()["social_links"] == []


def test_duplicate_email_is_rejected_case_insensitively(
    api: TestClient, create_client: JsonFactory, client_payload: JsonFactory
) -> None:
    create_client()

    response = api.post("/clients", json=client_payload(email="JOHN.DOE@neviswealth.com"))

    assert response.status_code == 409
    assert "already exists" in response.json()["detail"]


@pytest.mark.parametrize(
    "overrides",
    [
        {"email": "not-an-email"},
        {"first_name": "   "},
        {"last_name": ""},
        {"social_links": [""]},
    ],
)
def test_invalid_client_is_rejected(
    api: TestClient, client_payload: JsonFactory, overrides: dict[str, str]
) -> None:
    response = api.post("/clients", json=client_payload(**overrides))

    assert response.status_code == 422


def test_missing_required_field_is_rejected(api: TestClient, client_payload: JsonFactory) -> None:
    payload = client_payload()
    del payload["email"]

    response = api.post("/clients", json=payload)

    assert response.status_code == 422
