import httpx

from tests.factory_types import JsonFactory


def test_create_client(create_client: JsonFactory) -> None:
    client = create_client()

    assert {"id", "created_at"} <= client.keys()


def test_duplicate_email_is_rejected(api: httpx.Client, create_client: JsonFactory) -> None:
    client = create_client()

    response = api.post(
        "/clients",
        json={"first_name": "J", "last_name": "D", "email": client["email"].upper()},
    )

    assert response.status_code == 409


def test_missing_fields_are_rejected(api: httpx.Client) -> None:
    assert api.post("/clients", json={"first_name": "J"}).status_code == 422
