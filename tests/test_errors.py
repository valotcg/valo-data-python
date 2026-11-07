"""Typed errors, 429 retries and their limits."""

from __future__ import annotations

from datetime import datetime, timezone

import httpx
import pytest
from conftest import API_KEY, MockServer, error_body, success_headers

from valotcg import (
    AsyncValoData,
    AuthenticationError,
    NotFoundError,
    PermissionDeniedError,
    RateLimitError,
    ServerError,
    ValidationError,
    ValoData,
    ValoDataError,
)


@pytest.mark.parametrize(
    ("status", "code", "error_class"),
    [
        (401, "invalid_api_key", AuthenticationError),
        (403, "plan_feature_unavailable", PermissionDeniedError),
        (404, "card_not_found", NotFoundError),
        (400, "invalid_request", ValidationError),
        (422, "range_exceeds_plan", ValidationError),
        (429, "quota_exceeded", RateLimitError),
        (500, "internal_error", ServerError),
        (503, "quota_unavailable", ServerError),
        (409, "conflict", ValoDataError),
    ],
)
def test_status_maps_to_error_class(client, server, status, code, error_class) -> None:
    server.push(
        httpx.Response(status, json=error_body(code, "explained"), headers={"X-Request-Id": "req_err"})
    )
    with pytest.raises(error_class) as info:
        client.cards.get(1)
    error = info.value
    assert type(error) is error_class
    assert isinstance(error, ValoDataError)
    assert error.status_code == status
    assert error.code == code
    assert error.message == "explained"
    assert error.request_id == "req_err"
    assert error.docs_url == f"https://valotcg.com/developers/docs#error-{code}"
    assert str(error) == f"[{status}] {code}: explained"


def test_non_json_error_body(client, server) -> None:
    server.push(httpx.Response(502, text="Bad Gateway", headers={"X-Request-Id": "req_gw"}))
    with pytest.raises(ServerError) as info:
        client.games.list()
    assert info.value.code == "http_error"
    assert info.value.message == "Bad Gateway"
    assert info.value.request_id == "req_gw"


@pytest.mark.parametrize(
    "code", ["quota_exceeded", "daily_limit_reached", "catalog_limit_reached", "key_credit_cap_reached"]
)
def test_credit_limits_are_never_retried(client, server, no_sleep, code) -> None:
    server.push(
        httpx.Response(
            429,
            json=error_body(code, resets_at="2026-12-01T00:00:00+00:00"),
            headers={"Retry-After": "1"},
        )
    )
    with pytest.raises(RateLimitError) as info:
        client.cards.get(1)
    assert len(server.requests) == 1
    assert no_sleep == []
    assert info.value.code == code
    assert info.value.resets_at == datetime(2026, 12, 1, tzinfo=timezone.utc)
    assert not info.value.is_transient


def rate_limited(retry_after: str = "2") -> httpx.Response:
    return httpx.Response(429, json=error_body("rate_limited"), headers={"Retry-After": retry_after})


def test_rate_limited_is_retried_after_retry_after(client, server, no_sleep) -> None:
    server.push(rate_limited("2"))
    server.push(rate_limited("3"))
    response = client.cards.get(1)
    assert response.meta.status_code == 200
    assert len(server.requests) == 3
    assert no_sleep == [2.0, 3.0]


def test_concurrency_limited_is_retried(client, server, no_sleep) -> None:
    server.push(httpx.Response(429, json=error_body("concurrency_limited"), headers={"Retry-After": "1"}))
    client.cards.get(1)
    assert no_sleep == [1.0]


def test_retries_are_bounded(client, server, no_sleep) -> None:
    for _ in range(3):
        server.push(rate_limited("1"))
    with pytest.raises(RateLimitError) as info:
        client.cards.get(1)
    assert len(server.requests) == 3  # first attempt + max_retries=2
    assert no_sleep == [1.0, 1.0]
    assert info.value.code == "rate_limited"
    assert info.value.retry_after == 1.0
    assert info.value.is_transient


def test_max_retries_zero_disables_retry(server: MockServer, no_sleep) -> None:
    server.push(rate_limited("5"))
    http = httpx.Client(transport=httpx.MockTransport(server))
    with ValoData(API_KEY, max_retries=0, http_client=http) as client, pytest.raises(RateLimitError) as info:
        client.cards.get(1)
    assert len(server.requests) == 1
    assert no_sleep == []
    assert info.value.retry_after == 5.0


def test_retry_delay_is_capped_and_defaults(client, server, no_sleep) -> None:
    server.push(rate_limited("3600"))
    server.push(httpx.Response(429, json=error_body("rate_limited")))
    client.cards.get(1)
    assert no_sleep == [60.0, 1.0]


async def test_async_retry_and_error(aclient, server, no_sleep) -> None:
    server.push(rate_limited("2"))
    response = await aclient.cards.get(1)
    assert response.meta.credits_used == 1
    assert no_sleep == [2.0]
    server.push(httpx.Response(404, json=error_body("card_not_found")))
    with pytest.raises(NotFoundError):
        await aclient.cards.get(2)


async def test_async_max_retries_zero(server: MockServer, no_sleep) -> None:
    server.push(rate_limited("1"))
    http = httpx.AsyncClient(transport=httpx.MockTransport(server))
    async with AsyncValoData(API_KEY, max_retries=0, http_client=http) as client:
        with pytest.raises(RateLimitError):
            await client.games.list()
    assert no_sleep == []
    await http.aclose()


def test_success_after_retry_keeps_headers(client, server, no_sleep) -> None:
    server.push(rate_limited("1"))
    server.push(httpx.Response(200, json={"items": []}, headers=success_headers(0, 120)))
    response = client.games.list()
    assert response.meta.credits_remaining == 120
