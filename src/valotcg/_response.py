"""Response wrapper carrying the parsed body and the metering headers."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Generic, TypeVar

import httpx

T = TypeVar("T")


def _int_header(headers: httpx.Headers, name: str) -> int | None:
    value = headers.get(name)
    if value is None:
        return None
    try:
        return int(value)
    except ValueError:
        return None


@dataclass(frozen=True)
class Meta:
    """Metering information read from the response headers."""

    request_id: str | None
    """`X-Request-Id`, to quote when contacting support."""
    credits_used: int | None
    """`X-Credits-Used`: credits billed for this request."""
    credits_remaining: int | None
    """`X-Credits-Remaining`: credits left in the current monthly window."""
    rate_limit_limit: int | None = None
    """`X-RateLimit-Limit`: requests allowed per minute."""
    rate_limit_remaining: int | None = None
    """`X-RateLimit-Remaining`."""
    rate_limit_reset: int | None = None
    """`X-RateLimit-Reset` (Unix time)."""
    status_code: int = 200
    headers: httpx.Headers = field(default_factory=httpx.Headers, repr=False, compare=False)

    @classmethod
    def from_response(cls, response: httpx.Response) -> Meta:
        headers = response.headers
        return cls(
            request_id=headers.get("X-Request-Id"),
            credits_used=_int_header(headers, "X-Credits-Used"),
            credits_remaining=_int_header(headers, "X-Credits-Remaining"),
            rate_limit_limit=_int_header(headers, "X-RateLimit-Limit"),
            rate_limit_remaining=_int_header(headers, "X-RateLimit-Remaining"),
            rate_limit_reset=_int_header(headers, "X-RateLimit-Reset"),
            status_code=response.status_code,
            headers=headers,
        )


@dataclass(frozen=True)
class Response(Generic[T]):
    """A parsed response: `.data` is the typed model, `.meta` the metering headers.

    Attribute access falls through to `.data`, so `response.candidates` equals
    `response.data.candidates`.
    """

    data: T
    meta: Meta

    @property
    def credits_used(self) -> int | None:
        return self.meta.credits_used

    @property
    def credits_remaining(self) -> int | None:
        return self.meta.credits_remaining

    @property
    def request_id(self) -> str | None:
        return self.meta.request_id

    def __getattr__(self, name: str) -> Any:
        if name.startswith("_") or name in ("data", "meta"):
            raise AttributeError(name)
        return getattr(self.data, name)
