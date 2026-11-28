from unittest.mock import Mock, patch

from app.dependencies import create_singletons, get_client_repository, get_client_service


def test_providers_return_one_shared_instance() -> None:
    for provider in (get_client_repository, get_client_service):
        assert provider() is provider()


def test_services_reuse_the_shared_repository() -> None:
    assert get_client_service()._clients is get_client_repository()


def test_startup_builds_overrides_instead_of_real_providers() -> None:
    real_clients, fake_clients = Mock(), Mock()

    with patch("app.dependencies.get_client_service", real_clients):
        create_singletons({real_clients: fake_clients})

    fake_clients.assert_called_once()
    real_clients.assert_not_called()
