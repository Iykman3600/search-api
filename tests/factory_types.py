from collections.abc import Callable
from typing import Any

Json = dict[str, Any]
JsonFactory = Callable[..., Json]
