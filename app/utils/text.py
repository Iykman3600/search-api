import re

# Any character that isn't a lowercase letter or digit, e.g. ".", "@", " ".
NON_ALPHANUMERIC = "[^a-z0-9]"


def normalize(text: str) -> str:
    """Lowercase and keep only letters and digits ("Nevis Wealth!" -> "neviswealth")."""
    return re.sub(NON_ALPHANUMERIC, "", text.lower())
