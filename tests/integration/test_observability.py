import logging

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


def failing_route() -> None:
    raise RuntimeError("database password is hunter2")


def app_log(caplog: pytest.LogCaptureFixture) -> str:
    return "\n".join(
        f"{record.getMessage()} {record.exc_text or ''}"
        for record in caplog.records
        if record.name == "app.requests"
    )


def test_unexpected_error_returns_generic_500_and_logs_traceback(
    caplog: pytest.LogCaptureFixture,
) -> None:
    app = create_app()
    app.add_api_route("/boom", failing_route)

    with caplog.at_level(logging.INFO, logger="app.requests"):
        response = TestClient(app).get("/boom")

    assert response.status_code == 500
    assert response.json() == {"detail": "Internal server error"}
    assert "hunter2" in app_log(caplog)  # the cause is in the log, not in the response
    assert "method=GET path=/boom status=500" in app_log(caplog)


def test_request_is_logged_without_query_string(
    api: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.INFO, logger="app.requests"):
        api.get("/health", params={"q": "john.doe@neviswealth.com"})

    assert "method=GET path=/health status=200" in app_log(caplog)
    assert "neviswealth" not in app_log(caplog)


def request_levels(caplog: pytest.LogCaptureFixture) -> list[str]:
    return [r.levelname for r in caplog.records if r.getMessage().startswith("method=")]


def test_request_log_level_follows_status(
    api: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    app = create_app()
    app.add_api_route("/boom", failing_route)

    with caplog.at_level(logging.INFO, logger="app.requests"):
        api.get("/health")
        api.get("/no-such-page")
        TestClient(app).get("/boom")

    assert request_levels(caplog) == ["INFO", "WARNING", "ERROR"]
