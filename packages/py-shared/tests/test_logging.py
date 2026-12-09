from __future__ import annotations

import logging

import pytest

from shared.logging import log_event


@pytest.fixture(autouse=True)
def _enable_info_logging(caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.INFO)


def test_log_event_redacts_sensitive_fields(caplog: pytest.LogCaptureFixture) -> None:
    log_event("auth", password="hunter2", token="abc123", user="alice")

    message = caplog.records[-1].getMessage()
    assert "hunter2" not in message
    assert "abc123" not in message
    assert "[REDACTED]" in message
    assert "user=alice" in message


def test_log_event_serializes_dict_field(caplog: pytest.LogCaptureFixture) -> None:
    log_event("audit", payload={"q": "x"})

    assert 'payload={"q": "x"}' in caplog.records[-1].getMessage()


def test_log_event_keeps_plain_values(caplog: pytest.LogCaptureFixture) -> None:
    log_event("metric", latency_ms=42, route="/chat/send")

    message = caplog.records[-1].getMessage()
    assert "latency_ms=42" in message
    assert "route=/chat/send" in message
