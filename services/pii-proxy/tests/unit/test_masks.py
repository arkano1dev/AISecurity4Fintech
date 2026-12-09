from __future__ import annotations

from collections.abc import Callable
from typing import Any

from fastapi.testclient import TestClient

from pii_proxy.api import make_app


def _verify_with_scopes(scopes: list[str]) -> Callable[[str], dict[str, Any]]:
    def _verify(_token: str) -> dict[str, Any]:
        return {"valid": True, "sub": "support", "scopes": list(scopes), "reason": None}

    return _verify


client = TestClient(make_app(verify_token_fn=_verify_with_scopes(["pii:mask"])))
_AUTH = {"Authorization": "Bearer test-token"}


def test_mask_endpoint_redacts_email_and_ssn() -> None:
    response = client.post(
        "/pii/mask",
        json={
            "text": "Contact alice@example.com or SSN 123-45-6789 before 2025-01-01.",
        },
        headers=_AUTH,
    )

    assert response.status_code == 200
    body = response.json()
    assert body["redacted"]
    assert "alice@example.com" not in body["redacted"]
    assert "123-45-6789" not in body["redacted"]
    assert "[EMAIL]" in body["redacted"]
    assert "[SSN]" in body["redacted"]


def test_mask_endpoint_redacts_iban_pan_phone() -> None:
    response = client.post(
        "/pii/mask",
        json={
            "text": (
                "IBAN DE89370400440532013000, card 4111 1111 1111 1111, call +49 170 123 4567."
            ),
        },
        headers=_AUTH,
    )

    assert response.status_code == 200
    body = response.json()
    assert "DE89370400440532013000" not in body["redacted"]
    assert "4111 1111 1111 1111" not in body["redacted"]
    assert "+49 170 123 4567" not in body["redacted"]
    assert "[IBAN]" in body["redacted"]
    assert "[PAN]" in body["redacted"]
    assert "[PHONE]" in body["redacted"]
