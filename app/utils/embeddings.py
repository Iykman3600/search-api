from functools import lru_cache
from typing import Protocol

from fastembed import TextEmbedding

# Changing the model means re-embedding every document (see docs/adr/0003).
EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"
EMBEDDING_DIM = 384  # vector size EMBEDDING_MODEL produces


class Embedder(Protocol):
    def embed_passage(self, text: str) -> list[float]: ...

    def embed_query(self, text: str) -> list[float]: ...


class FastEmbedEmbedder:
    def __init__(self, model_name: str) -> None:
        self._model = TextEmbedding(model_name)

    def embed_passage(self, text: str) -> list[float]:
        vector: list[float] = next(iter(self._model.passage_embed([text]))).tolist()
        return vector

    def embed_query(self, text: str) -> list[float]:
        vector: list[float] = next(iter(self._model.query_embed(text))).tolist()
        return vector


@lru_cache
def get_embedder() -> Embedder:
    """The embedding model, loaded once."""
    return FastEmbedEmbedder(EMBEDDING_MODEL)
