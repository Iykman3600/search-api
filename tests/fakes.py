import hashlib
import math
import re

from app.errors import GenerationError
from app.utils.embeddings import EMBEDDING_DIM


class FakeEmbedder:
    """Deterministic bag-of-words vectors: texts sharing words are similar."""

    def embed_passage(self, text: str) -> list[float]:
        return _bag_of_words(text)

    def embed_query(self, text: str) -> list[float]:
        return _bag_of_words(text)


def _bag_of_words(text: str) -> list[float]:
    vector = [0.0] * EMBEDDING_DIM
    for word in re.findall(r"[a-z0-9]+", text.lower()):
        vector[_bucket(word)] += 1.0
    norm = math.sqrt(sum(v * v for v in vector)) or 1.0
    return [v / norm for v in vector]


def _bucket(word: str) -> int:
    return int(hashlib.md5(word.encode()).hexdigest(), 16) % EMBEDDING_DIM


class FakeGenerator:
    """Records each prompt, and returns `answer` or raises `error`."""

    def __init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        self.answer = "It is in the document [1]."
        self.error: GenerationError | None = None
        self.system_prompts: list[str] = []
        self.prompts: list[str] = []

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        self.system_prompts.append(system_prompt)
        self.prompts.append(user_prompt)
        if self.error:
            raise self.error
        return self.answer
