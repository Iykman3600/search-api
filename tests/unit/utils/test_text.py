import pytest

from app.utils.text import normalize


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("NevisWealth", "neviswealth"),
        ("John Doe", "johndoe"),
        ("john.doe@neviswealth.com", "johndoeneviswealthcom"),
        ("  O'Brien-Smith ", "obriensmith"),
        ("%_'; --", ""),
        ("", ""),
    ],
)
def test_normalize(raw: str, expected: str) -> None:
    assert normalize(raw) == expected
