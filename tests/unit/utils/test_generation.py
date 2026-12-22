import json
from collections.abc import Callable

import httpx
import pytest
from pydantic import SecretStr

from app.errors import GenerationError
from app.utils.generation import ChatCompletionsGenerator

Handler = Callable[[httpx.Request], httpx.Response]


def generator_with(handler: Handler, api_key: str | None = None) -> ChatCompletionsGenerator:
    """A generator whose requests go to the handler instead of the network."""
    generator = ChatCompletionsGenerator(
        "http://llm:11434/v1/", "llama3.2:3b", 5, SecretStr(api_key) if api_key else None
    )
    headers = generator._http.headers
    generator._http = httpx.Client(headers=headers, transport=httpx.MockTransport(handler))
    return generator


def completion(content: str | None, finish_reason: str = "stop") -> httpx.Response:
    choice = {"message": {"content": content}, "finish_reason": finish_reason}
    return httpx.Response(200, json={"choices": [choice]})


def test_sends_a_chat_completions_request() -> None:
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return completion(" CHF 84.20 [1]. ")

    answer = generator_with(handler, api_key="test-key").generate("rules", "question")

    assert answer == "CHF 84.20 [1]."
    assert str(requests[0].url) == "http://llm:11434/v1/chat/completions"
    assert requests[0].headers["Authorization"] == "Bearer test-key"
    body = json.loads(requests[0].content)
    assert body["model"] == "llama3.2:3b"
    assert body["messages"] == [
        {"role": "system", "content": "rules"},
        {"role": "user", "content": "question"},
    ]


def test_sends_no_authorization_header_without_a_key() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert "Authorization" not in request.headers
        return completion("ok")

    assert generator_with(handler).generate("rules", "question") == "ok"


@pytest.mark.parametrize(
    "response",
    [
        httpx.Response(404, json={"error": "model not found: private text"}),
        httpx.Response(500, text="private text"),
        httpx.Response(200, text="private text"),
        httpx.Response(200, json={"choices": []}),
        completion(None),
        completion("private text", finish_reason="length"),
    ],
)
def test_bad_response_raises_without_repeating_its_text(response: httpx.Response) -> None:
    with pytest.raises(GenerationError) as error:
        generator_with(lambda _: response).generate("rules", "question")

    assert "private text" not in str(error.value)


@pytest.mark.parametrize("failure", [httpx.ConnectError, httpx.ReadTimeout])
def test_network_failure_raises_generation_error(failure: type[httpx.TransportError]) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise failure("failed", request=request)

    with pytest.raises(GenerationError, match=failure.__name__):
        generator_with(handler).generate("rules", "question")
