import httpx


def test_health(api: httpx.Client) -> None:
    assert api.get("/health").json() == {"status": "ok"}
