from collections.abc import Callable

import httpx
import pytest

from tests.factory_types import Json, JsonFactory

Search = Callable[[str, str], list[Json]]


@pytest.fixture
def search(api: httpx.Client) -> Search:
    """Run a search and keep only the results of one type ("client" or "document")."""

    def run(query: str, kind: str) -> list[Json]:
        response = api.get("/search", params={"q": query})
        assert response.status_code == 200, response.text
        return [result[kind] for result in response.json() if result["type"] == kind]

    return run


def test_company_name_finds_client_by_email_domain(
    create_client: JsonFactory, unique_company: Callable[[], str], search: Search
) -> None:
    company = unique_company()
    client = create_client(email=f"john.doe@{company.lower()}.com")

    emails = [found["email"] for found in search(company, "client")]

    assert emails == [client["email"]]


def test_address_proof_finds_utility_bill(
    create_client: JsonFactory, create_document: JsonFactory, search: Search
) -> None:
    client = create_client()
    bill = create_document(
        client["id"],
        "Utility bill",
        "Electricity bill from City Power for March 2024, issued to John Doe "
        "at 12 Lake Road, Zurich. Amount due: CHF 84.20.",
    )
    policy = create_document(
        client["id"],
        "Investment policy",
        "Target allocation 60% equities, 40% bonds, moderate risk tolerance.",
    )

    ids = [found["id"] for found in search("address proof", "document")]

    assert bill["id"] in ids
    assert policy["id"] not in ids


def test_blank_query_is_rejected(api: httpx.Client) -> None:
    assert api.get("/search", params={"q": " "}).status_code == 422
