"""Services and repositories, each built once and shared by all requests."""

from collections.abc import Callable, Mapping
from functools import lru_cache
from typing import Annotated, Any

from fastapi import Depends

from app.repositories.clients import ClientRepository
from app.services.clients import ClientService


@lru_cache
def get_client_repository() -> ClientRepository:
    return ClientRepository()


@lru_cache
def get_client_service() -> ClientService:
    return ClientService(get_client_repository())


def create_singletons(overrides: Mapping[Callable[..., Any], Callable[..., Any]]) -> None:
    """Build the services at startup, using test replacements where given."""
    for provider in (get_client_service,):
        build_service = overrides.get(provider, provider)
        build_service()


ClientServiceDep = Annotated[ClientService, Depends(get_client_service)]
