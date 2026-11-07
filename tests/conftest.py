"""Mock Valo.Data server built from the pinned openapi.json.

Response bodies are synthesised from the OpenAPI schemas (every property filled, first enum value,
first non-null `anyOf` branch), so each route's model is parsed against the documented shape.
"""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

import httpx
import pytest

SPEC = json.loads((Path(__file__).resolve().parent.parent / "openapi.json").read_text(encoding="utf-8"))
SCHEMAS = SPEC["components"]["schemas"]
API_KEY = "vd_test_unit"


def sample(schema: dict[str, Any], depth: int = 0) -> Any:
    """Build an instance matching `schema`."""
    if "$ref" in schema:
        return sample(SCHEMAS[schema["$ref"].rsplit("/", 1)[-1]], depth)
    if "const" in schema:
        return schema["const"]
    if "enum" in schema:
        return schema["enum"][0]
    for key in ("anyOf", "oneOf"):
        if key in schema:
            branches = [b for b in schema[key] if b.get("type") != "null"]
            return sample(branches[0], depth) if branches else None
    if "allOf" in schema:
        return sample(schema["allOf"][0], depth)
    kind = schema.get("type")
    if kind == "object" or "properties" in schema:
        if depth > 12:
            return {}
        return {name: sample(prop, depth + 1) for name, prop in schema.get("properties", {}).items()}
    if kind == "array":
        return [sample(schema.get("items", {}), depth + 1)] if depth <= 12 else []
    if kind == "string":
        fmt = schema.get("format")
        if fmt == "date":
            return "2026-11-01"
        if fmt == "date-time":
            return "2026-11-01T08:00:00Z"
        return "sample"
    if kind == "integer":
        return max(int(schema.get("minimum", 1)), 1)
    if kind == "number":
        return 12.5
    if kind == "boolean":
        return True
    return None


def operation_schema(method: str, path: str) -> dict[str, Any]:
    """200 schema of the OpenAPI operation whose template matches `path`."""
    for template, operations in SPEC["paths"].items():
        pattern = "^" + re.sub(r"\{[^}]+\}", r"[^/]+", template) + "$"
        if re.match(pattern, path) and method.lower() in operations:
            content = operations[method.lower()]["responses"]["200"]["content"]["application/json"]
            return content["schema"]
    raise AssertionError(f"no OpenAPI operation for {method} {path}")


def success_headers(credits_used: int = 1, credits_remaining: int = 499) -> dict[str, str]:
    return {
        "X-Request-Id": "req_0123456789abcdef01234567",
        "X-Credits-Used": str(credits_used),
        "X-Credits-Remaining": str(credits_remaining),
        "X-RateLimit-Limit": "60",
        "X-RateLimit-Remaining": "59",
        "X-RateLimit-Reset": "1793520000",
    }


def error_body(code: str, message: str = "error", **extra: Any) -> dict[str, Any]:
    return {
        "error": {
            "code": code,
            "message": message,
            "request_id": "req_err",
            "docs_url": f"https://valotcg.com/developers/docs#error-{code}",
            **extra,
        }
    }


class MockServer:
    """Records requests; answers from the OpenAPI schema unless a handler is queued."""

    def __init__(self) -> None:
        self.requests: list[httpx.Request] = []
        self.queue: list[Callable[[httpx.Request], httpx.Response]] = []

    def push(self, handler: Callable[[httpx.Request], httpx.Response] | httpx.Response) -> None:
        self.queue.append(handler if callable(handler) else (lambda _request, r=handler: r))

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        if self.queue:
            return self.queue.pop(0)(request)
        body = sample(operation_schema(request.method, request.url.path))
        return httpx.Response(200, json=body, headers=success_headers())

    @property
    def last(self) -> httpx.Request:
        return self.requests[-1]


@pytest.fixture
def server() -> MockServer:
    return MockServer()


@pytest.fixture
def client(server: MockServer):
    from valotcg import ValoData

    http = httpx.Client(transport=httpx.MockTransport(server))
    with ValoData(API_KEY, http_client=http) as c:
        yield c
    http.close()


@pytest.fixture
async def aclient(server: MockServer):
    from valotcg import AsyncValoData

    http = httpx.AsyncClient(transport=httpx.MockTransport(server))
    async with AsyncValoData(API_KEY, http_client=http) as c:
        yield c
    await http.aclose()


@pytest.fixture
def no_sleep(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    """Capture retry delays instead of sleeping."""
    delays: list[float] = []

    async def fake_async_sleep(delay: float) -> None:
        delays.append(delay)

    monkeypatch.setattr("valotcg._client._sleep", delays.append)
    monkeypatch.setattr("valotcg._client._async_sleep", fake_async_sleep)
    return delays
