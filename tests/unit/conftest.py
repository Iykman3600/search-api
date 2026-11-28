from unittest.mock import Mock

import pytest
from sqlalchemy.orm import Session


@pytest.fixture
def session() -> Mock:
    """Stands in for the per-request database session; unit tests never open one."""
    return Mock(spec=Session)
