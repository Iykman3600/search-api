import os
import time
import uuid
from collections.abc import Callable, Iterator
from typing import Any

import httpx
import pytest

from tests.factory_types import Json, JsonFactory

BASE_URL = os.getenv("SYSTEM_TEST_URL", "http://localhost:8000")
STARTUP_TIMEOUT_SECONDS = 60


@pytest.fixture(scope="session")
def api() -> Iterator[httpx.Client]:
    """HTTP client for the running stack (start it with `make up`)."""
    with httpx.Client(base_url=BASE_URL, timeout=30) as client:
        _wait_until_healthy(client)
        yield client


@pytest.fixture
def unique_company() -> Callable[[], str]:
    """Company names no earlier test run has used, e.g. "A1b2c3d4Wealth"."""
    return lambda: f"A{uuid.uuid4().hex[:8]}Wealth"


@pytest.fixture
def create_client(api: httpx.Client, unique_company: Callable[[], str]) -> JsonFactory:
    def create(**overrides: Any) -> Json:
        payload = {
            "first_name": "John",
            "last_name": "Doe",
            "email": f"john.doe@{unique_company().lower()}.com",
        } | overrides
        response = api.post("/clients", json=payload)
        assert response.status_code == 201, response.text
        body: Json = response.json()
        return body

    return create


@pytest.fixture
def create_document(api: httpx.Client) -> JsonFactory:
    def create(client_id: str, title: str, content: str) -> Json:
        response = api.post(
            f"/clients/{client_id}/documents", json={"title": title, "content": content}
        )
        assert response.status_code == 201, response.text
        body: Json = response.json()
        return body

    return create


def _wait_until_healthy(client: httpx.Client) -> None:
    deadline = time.monotonic() + STARTUP_TIMEOUT_SECONDS
    while time.monotonic() < deadline:
        try:
            if client.get("/health").status_code == 200:
                return
        except httpx.TransportError:
            pass
        time.sleep(1)
    pytest.fail(f"No healthy service at {BASE_URL}. Start it with `make up`.")
