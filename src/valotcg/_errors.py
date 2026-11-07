"""Typed errors raised from the `{"error": {"code", "message", "request_id", "docs_url"}}` body."""

from __future__ import annotations

from datetime import datetime
from typing import Any

import httpx

RETRYABLE_429_CODES = frozenset({"rate_limited", "concurrency_limited"})
"""Transient 429 codes worth waiting for. Credit limits (`quota_exceeded`, `daily_limit_reached`,
`catalog_limit_reached`, `key_credit_cap_reached`) are never retried."""


class ValoDataError(Exception):
    """Base class of every error raised by this package."""

    def __init__(
        self,
        message: str,
        *,
        status_code: int | None = None,
        code: str | None = None,
        request_id: str | None = None,
        docs_url: str | None = None,
        body: dict[str, Any] | None = None,
        response: httpx.Response | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = code
        self.request_id = request_id
        self.docs_url = docs_url
        self.body = body
        self.response = response

    def __str__(self) -> str:
        parts = [f"[{self.status_code}]" if self.status_code else "", f"{self.code}:" if self.code else ""]
        prefix = " ".join(part for part in parts if part)
        return f"{prefix} {self.message}" if prefix else self.message


class APIConnectionError(ValoDataError):
    """The request never got an HTTP response (DNS, TLS, timeout, connection reset)."""


class AuthenticationError(ValoDataError):
    """401: missing, invalid or expired API key."""


class PermissionDeniedError(ValoDataError):
    """403: scope, plan feature, inactive subscription or IP allowlist."""


class NotFoundError(ValoDataError):
    """404: unknown game, card, sealed product or edition."""


class ValidationError(ValoDataError):
    """400 or 422: invalid parameter, cursor or date range beyond the plan."""


class RateLimitError(ValoDataError):
    """429. `code` tells why: `rate_limited` or `concurrency_limited` are transient (see `retry_after`);
    `quota_exceeded`, `daily_limit_reached`, `catalog_limit_reached` and `key_credit_cap_reached`
    last until `resets_at`."""

    def __init__(
        self,
        message: str,
        *,
        retry_after: float | None = None,
        resets_at: datetime | None = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(message, **kwargs)
        self.retry_after = retry_after
        self.resets_at = resets_at

    @property
    def is_transient(self) -> bool:
        return self.code in RETRYABLE_429_CODES


class ServerError(ValoDataError):
    """5xx, including `503 quota_unavailable`."""


def parse_retry_after(response: httpx.Response) -> float | None:
    value = response.headers.get("Retry-After")
    if value is None:
        return None
    try:
        return max(float(value), 0.0)
    except ValueError:
        return None


def _parse_datetime(value: Any) -> datetime | None:
    if not isinstance(value, str):
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def error_code(response: httpx.Response) -> str | None:
    try:
        payload = response.json()
    except ValueError:
        return None
    error = payload.get("error") if isinstance(payload, dict) else None
    return error.get("code") if isinstance(error, dict) else None


def error_from_response(response: httpx.Response) -> ValoDataError:
    status = response.status_code
    body: dict[str, Any] | None = None
    detail: dict[str, Any] = {}
    try:
        payload = response.json()
    except ValueError:
        payload = None
    if isinstance(payload, dict):
        body = payload
        if isinstance(payload.get("error"), dict):
            detail = payload["error"]
    message = detail.get("message") or response.text[:300] or response.reason_phrase or "HTTP error"
    kwargs: dict[str, Any] = {
        "status_code": status,
        "code": detail.get("code") or "http_error",
        "request_id": detail.get("request_id") or response.headers.get("X-Request-Id"),
        "docs_url": detail.get("docs_url"),
        "body": body,
        "response": response,
    }
    if status == 401:
        return AuthenticationError(message, **kwargs)
    if status == 403:
        return PermissionDeniedError(message, **kwargs)
    if status == 404:
        return NotFoundError(message, **kwargs)
    if status in (400, 422):
        return ValidationError(message, **kwargs)
    if status == 429:
        return RateLimitError(
            message,
            retry_after=parse_retry_after(response),
            resets_at=_parse_datetime(detail.get("resets_at")),
            **kwargs,
        )
    if status >= 500:
        return ServerError(message, **kwargs)
    return ValoDataError(message, **kwargs)
