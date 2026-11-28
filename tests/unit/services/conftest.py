import uuid
from datetime import UTC, datetime

import pytest

from app.models import Client


@pytest.fixture
def client() -> Client:
    return Client(
        id=uuid.uuid4(),
        first_name="John",
        last_name="Doe",
        email="john.doe@neviswealth.com",
        description=None,
        social_links=[],
        created_at=datetime.now(UTC),
    )
