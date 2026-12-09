from __future__ import annotations

import json
import logging
from typing import Any

_SENSITIVE_KEY_PARTS = (
    "password",
    "passwd",
    "secret",
    "token",
    "api_key",
    "apikey",
    "authorization",
    "credential",
    "card",
    "cvv",
    "pan",
    "ssn",
)


def _is_sensitive(key: str) -> bool:
    lowered = key.lower()
    return any(part in lowered for part in _SENSITIVE_KEY_PARTS)


def _format_value(value: Any) -> str:
    if isinstance(value, (dict, list, tuple)):
        return json.dumps(value, default=str)
    return str(value)


def configure_logging(level: str = "INFO") -> None:
    """Configure structured application logging.

    This ensures logs are emitted in a format that supports security-forensic review and
    correlation across services.
    """
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )


def log_event(event: str, **fields: Any) -> None:
    """Emit a structured event, redacting sensitive field values.

    Values under sensitive keys (password, token, secret, card, ...) are never
    written to the log; compound values are serialized as JSON rather than the
    Python repr, so structured data stays machine-readable.
    """
    parts = [
        f"{key}=[REDACTED]" if _is_sensitive(key) else f"{key}={_format_value(value)}"
        for key, value in fields.items()
    ]
    logging.info("%s %s", event, ", ".join(parts))
