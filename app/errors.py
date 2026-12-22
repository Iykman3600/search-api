import uuid


class ClientNotFoundError(Exception):
    def __init__(self, client_id: uuid.UUID) -> None:
        super().__init__(f"Client {client_id} not found")


class EmailAlreadyExistsError(Exception):
    def __init__(self, email: str) -> None:
        super().__init__(f"A client with email {email} already exists")


class GenerationError(Exception):
    """The language model failed. The message is logged, so it must not contain client data."""
