from unittest.mock import Mock, patch

from app.dependencies import (
    create_singletons,
    get_client_repository,
    get_client_service,
    get_document_repository,
)


def test_providers_return_one_shared_instance() -> None:
    for provider in (get_client_repository, get_document_repository, get_client_service):
        assert provider() is provider()


def test_services_reuse_the_shared_repository() -> None:
    assert get_client_service()._clients is get_client_repository()


def test_startup_builds_overrides_instead_of_real_providers() -> None:
    real_clients, real_documents, real_search = Mock(), Mock(), Mock()
    real_answers, fake_documents = Mock(), Mock()

    with (
        patch("app.dependencies.get_client_service", real_clients),
        patch("app.dependencies.get_document_service", real_documents),
        patch("app.dependencies.get_search_service", real_search),
        patch("app.dependencies.get_answer_service", real_answers),
    ):
        create_singletons({real_documents: fake_documents})

    fake_documents.assert_called_once()
    real_documents.assert_not_called()
    real_clients.assert_called_once()
    real_search.assert_called_once()
    real_answers.assert_called_once()
