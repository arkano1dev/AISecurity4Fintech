from __future__ import annotations

from collections.abc import Callable
from typing import Any

from fastapi.testclient import TestClient

from pii_proxy.api import make_app


def _verify_with_scopes(scopes: list[str]) -> Callable[[str], dict[str, Any]]:
    def _verify(_token: str) -> dict[str, Any]:
        return {"valid": True, "sub": "support", "scopes": list(scopes), "reason": None}

    return _verify


def _client(scopes: list[str]) -> TestClient:
    return TestClient(make_app(verify_token_fn=_verify_with_scopes(scopes)))


def test_mask_requires_token() -> None:
    client = _client(["pii:mask"])
    response = client.post("/pii/mask", json={"text": "Contact alice@example.com."})
    assert response.status_code == 401
    assert response.json()["detail"] == "missing_token"


def test_mask_rejects_wrong_scope() -> None:
    client = _client(["chat:send"])
    response = client.post(
        "/pii/mask",
        json={"text": "Contact alice@example.com."},
        headers={"Authorization": "Bearer x"},
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "insufficient_scope"


def test_mask_accepts_valid_scope() -> None:
    client = _client(["pii:mask"])
    response = client.post(
        "/pii/mask",
        json={"text": "Contact alice@example.com."},
        headers={"Authorization": "Bearer x"},
    )
    assert response.status_code == 200
    assert "[EMAIL]" in response.json()["redacted"]
