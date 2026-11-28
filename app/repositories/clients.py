import uuid

from sqlalchemy import ColumnElement, SQLColumnExpression, case, func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.errors import EmailAlreadyExistsError
from app.models import Client
from app.utils.text import NON_ALPHANUMERIC

NAME_OR_EMAIL_SCORE = 1.0
DESCRIPTION_SCORE = 0.5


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

    def get(self, session: Session, client_id: uuid.UUID) -> Client | None:
        return session.get(Client, client_id)

    def search(
        self, session: Session, normalized_query: str, limit: int
    ) -> list[tuple[Client, float]]:
        """Clients whose name, email or description contains the query, best match first.

        Name/email matches rank first, so they fill the limit before description-only ones.
        """
        contains_query = f"%{normalized_query}%"

        full_name = _normalized(Client.first_name + Client.last_name)
        email = _normalized(Client.email)
        description = _normalized(func.coalesce(Client.description, ""))

        matches_name_or_email = or_(full_name.like(contains_query), email.like(contains_query))
        matches_description = description.like(contains_query)

        score = case((matches_name_or_email, NAME_OR_EMAIL_SCORE), else_=DESCRIPTION_SCORE)

        statement = (
            select(Client, score)
            .where(or_(matches_name_or_email, matches_description))
            .order_by(score.desc(), Client.last_name, Client.first_name)
            .limit(limit)
        )
        rows = session.execute(statement)
        return [(client, float(client_score)) for client, client_score in rows]


def _normalized(column: SQLColumnExpression[str]) -> ColumnElement[str]:
    """Lowercase the column and keep only letters and digits."""
    return func.regexp_replace(func.lower(column), NON_ALPHANUMERIC, "", "g")
