from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.errors import EmailAlreadyExistsError
from app.models import Client


class ClientRepository:
    """Database access for clients."""

    def add(self, session: Session, client: Client) -> Client:
        session.add(client)
        try:
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise EmailAlreadyExistsError(client.email) from exc
        return client
