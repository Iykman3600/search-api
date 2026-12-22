"""The system stack runs without a language model, so these cover answers that don't need one."""

import httpx

from tests.factory_types import JsonFactory


def test_question_without_documents_is_not_answered(
    api: httpx.Client, create_client: JsonFactory
) -> None:
    client = create_client()

    response = api.post(
        "/answers", json={"question": "When is the bill due?", "client_id": client["id"]}
    )

    assert response.status_code == 200, response.text
    assert response.json()["answered"] is False


def test_search_works_while_the_model_is_down(
    api: httpx.Client, create_client: JsonFactory, create_document: JsonFactory
) -> None:
    client = create_client()
    create_document(client["id"], "Utility bill", "Electricity bill due on 30 April.")
    question = {"question": "When is the electricity bill due?", "client_id": client["id"]}

    assert api.post("/answers", json=question).status_code == 503
    assert api.get("/search", params={"q": "electricity bill"}).json() != []
