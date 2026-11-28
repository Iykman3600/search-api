from unittest.mock import Mock

import pytest

from app.errors import EmailAlreadyExistsError
from app.repositories.clients import ClientRepository
from app.schemas import ClientCreate
from app.services.clients import ClientService

DATA = ClientCreate(first_name="John", last_name="Doe", email="john.doe@neviswealth.com")


@pytest.fixture
def clients() -> Mock:
    repository = Mock(spec=ClientRepository)
    repository.add.side_effect = lambda _, client: client
    return repository


@pytest.fixture
def service(clients: Mock) -> ClientService:
    return ClientService(clients)


def test_create_saves_a_client_built_from_the_request(
    service: ClientService, clients: Mock, session: Mock
) -> None:
    client = service.create(session, DATA)

    clients.add.assert_called_once_with(session, client)
    assert (client.first_name, client.email) == ("John", "john.doe@neviswealth.com")


def test_create_propagates_duplicate_email(
    service: ClientService, clients: Mock, session: Mock
) -> None:
    clients.add.side_effect = EmailAlreadyExistsError(DATA.email)

    with pytest.raises(EmailAlreadyExistsError):
        service.create(session, DATA)
