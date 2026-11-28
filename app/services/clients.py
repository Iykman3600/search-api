from sqlalchemy.orm import Session

from app.models import Client
from app.repositories.clients import ClientRepository
from app.schemas import ClientCreate


class ClientService:
    """Creates clients."""

    def __init__(self, clients: ClientRepository) -> None:
        self._clients = clients

    def create(self, session: Session, data: ClientCreate) -> Client:
        return self._clients.add(session, Client(**data.model_dump()))
