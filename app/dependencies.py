"""Services and repositories, each built once and shared by all requests."""

from collections.abc import Callable, Mapping
from functools import lru_cache
from typing import Annotated, Any

from fastapi import Depends

from app.config import get_settings
from app.repositories.clients import ClientRepository
from app.repositories.documents import DocumentRepository
from app.services.answers import AnswerService
from app.services.clients import ClientService
from app.services.documents import DocumentService
from app.services.search import SearchService
from app.utils.embeddings import get_embedder
from app.utils.generation import ChatCompletionsGenerator, TextGenerator


@lru_cache
def get_client_repository() -> ClientRepository:
    return ClientRepository()


@lru_cache
def get_document_repository() -> DocumentRepository:
    return DocumentRepository()


@lru_cache
def get_client_service() -> ClientService:
    return ClientService(get_client_repository())


@lru_cache
def get_document_service() -> DocumentService:
    return DocumentService(get_client_repository(), get_document_repository(), get_embedder())


@lru_cache
def get_search_service() -> SearchService:
    return SearchService(
        get_client_repository(), get_document_repository(), get_embedder(), get_settings()
    )


@lru_cache
def get_generator() -> TextGenerator:
    settings = get_settings()
    return ChatCompletionsGenerator(
        settings.llm_base_url,
        settings.llm_model,
        settings.llm_timeout_seconds,
        settings.llm_api_key,
    )


@lru_cache
def get_answer_service() -> AnswerService:
    return AnswerService(
        get_client_repository(),
        get_document_repository(),
        get_embedder(),
        get_generator(),
        get_settings(),
    )


def create_singletons(overrides: Mapping[Callable[..., Any], Callable[..., Any]]) -> None:
    """Build the services at startup, using test replacements where given."""
    for provider in (
        get_client_service,
        get_document_service,
        get_search_service,
        get_answer_service,
    ):
        build_service = overrides.get(provider, provider)
        build_service()


ClientServiceDep = Annotated[ClientService, Depends(get_client_service)]
DocumentServiceDep = Annotated[DocumentService, Depends(get_document_service)]
SearchServiceDep = Annotated[SearchService, Depends(get_search_service)]
AnswerServiceDep = Annotated[AnswerService, Depends(get_answer_service)]
