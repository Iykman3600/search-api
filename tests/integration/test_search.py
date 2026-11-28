from collections.abc import Callable

import pytest
from fastapi.testclient import TestClient

from tests.factory_types import Json, JsonFactory

Search = Callable[[str], list[Json]]


@pytest.fixture
def search(api: TestClient) -> Search:
    def run(query: str) -> list[Json]:
        response = api.get("/search", params={"q": query})
        assert response.status_code == 200, response.text
        results: list[Json] = response.json()
        return results

    return run


def of_type(results: list[Json], kind: str) -> list[Json]:
    return [result for result in results if result["type"] == kind]


def test_company_name_finds_client_by_email_domain(
    create_client: JsonFactory, search: Search
) -> None:
    create_client()
    create_client(first_name="Ana", last_name="Silva", email="ana@example.com")

    results = search("NevisWealth")

    assert [r["client"]["email"] for r in results] == ["john.doe@neviswealth.com"]
    assert results[0] == results[0] | {"type": "client", "score": 1.0}


@pytest.mark.parametrize("query", ["john doe", "JohnDoe", "Doe", "john.doe@"])
def test_name_and_email_variants_find_client(
    create_client: JsonFactory, search: Search, query: str
) -> None:
    create_client()

    assert len(of_type(search(query), "client")) == 1


def test_email_match_ranks_above_description_match(
    create_client: JsonFactory, search: Search
) -> None:
    create_client(
        first_name="Ana",
        last_name="Silva",
        email="ana@example.com",
        description="Referred by a partner at Nevis Wealth.",
    )
    create_client()

    clients = of_type(search("neviswealth"), "client")

    assert [c["client"]["first_name"] for c in clients] == ["John", "Ana"]
    assert [c["score"] for c in clients] == [1.0, 0.5]


def test_document_search_returns_related_document_only(
    create_client: JsonFactory, create_document: JsonFactory, search: Search
) -> None:
    client = create_client()
    create_document(client["id"])
    create_document(client["id"], title="Investment policy", content="Sixty percent equities.")

    documents = of_type(search("electricity bill"), "document")

    assert [d["document"]["title"] for d in documents] == ["Utility bill"]
    assert 0 < documents[0]["score"] <= 1
    assert "summary" in documents[0]["document"]


def test_clients_are_listed_before_documents(
    create_client: JsonFactory, create_document: JsonFactory, search: Search
) -> None:
    client = create_client()
    create_document(client["id"], title="John Doe passport", content="Passport copy.")

    results = search("john doe")

    assert [r["type"] for r in results] == ["client", "document"]


def test_client_without_documents_is_found(create_client: JsonFactory, search: Search) -> None:
    create_client()

    assert of_type(search("john"), "document") == []
    assert len(of_type(search("john"), "client")) == 1


def test_no_match_returns_empty_list(
    create_client: JsonFactory, create_document: JsonFactory, search: Search
) -> None:
    client = create_client()
    create_document(client["id"])

    assert search("zebra") == []


@pytest.mark.parametrize("query", ["%", "_", "'; DROP TABLE clients; --"])
def test_wildcards_and_sql_are_treated_as_plain_text(
    create_client: JsonFactory, search: Search, query: str
) -> None:
    create_client()

    assert of_type(search(query), "client") == []
    assert len(of_type(search("john"), "client")) == 1


@pytest.mark.parametrize("params", [{}, {"q": ""}, {"q": "   "}, {"q": "x" * 201}])
def test_invalid_query_is_rejected(api: TestClient, params: dict[str, str]) -> None:
    assert api.get("/search", params=params).status_code == 422
