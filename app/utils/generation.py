from typing import Protocol

import httpx
from pydantic import BaseModel, SecretStr, ValidationError

from app.errors import GenerationError

MAX_ANSWER_TOKENS = 400
CONNECT_TIMEOUT_SECONDS = 5


class TextGenerator(Protocol):
    def generate(self, system_prompt: str, user_prompt: str) -> str: ...


class _Message(BaseModel):
    content: str


class _Choice(BaseModel):
    message: _Message
    finish_reason: str | None = None


class _ChatCompletion(BaseModel):
    choices: list[_Choice]


class ChatCompletionsGenerator:
    """Any server with an OpenAI-compatible chat completions API, e.g. Ollama or vLLM."""

    def __init__(
        self, base_url: str, model: str, timeout_seconds: float, api_key: SecretStr | None
    ) -> None:
        self._url = f"{base_url.rstrip('/')}/chat/completions"
        self._model = model
        headers = {}
        if api_key and api_key.get_secret_value():
            headers["Authorization"] = f"Bearer {api_key.get_secret_value()}"
        timeout = httpx.Timeout(timeout_seconds, connect=CONNECT_TIMEOUT_SECONDS)
        self._http = httpx.Client(headers=headers, timeout=timeout)

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        body = {
            "model": self._model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0,
            "max_tokens": MAX_ANSWER_TOKENS,
        }
        # Errors keep only the type or status: the response body can repeat document text.
        try:
            response = self._http.post(self._url, json=body)
        except httpx.HTTPError as error:
            raise GenerationError(type(error).__name__) from error
        if not response.is_success:
            raise GenerationError(f"HTTP {response.status_code}")
        return _read_answer(response)


def _read_answer(response: httpx.Response) -> str:
    try:
        completion = _ChatCompletion.model_validate_json(response.content)
    except ValidationError as error:
        raise GenerationError("unexpected response format") from error
    if not completion.choices:
        raise GenerationError("empty response")
    choice = completion.choices[0]
    if choice.finish_reason == "length":
        raise GenerationError("answer cut off at the token limit")
    return choice.message.content.strip()
