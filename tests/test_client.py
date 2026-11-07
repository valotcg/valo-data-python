"""Authentication, configuration and response metadata."""

from __future__ import annotations

import httpx
import pytest
from conftest import API_KEY, MockServer

import valotcg
from valotcg import AsyncValoData, Response, ValoData, ValoDataError, models


def test_bearer_key_and_user_agent(client, server) -> None:
    client.games.list()
    assert server.last.headers["Authorization"] == f"Bearer {API_KEY}"
    assert server.last.headers["Accept"] == "application/json"
    assert server.last.headers["User-Agent"] == f"valotcg-python/{valotcg.__version__}"


def test_default_base_url(client, server) -> None:
    client.games.list()
    assert str(server.last.url) == "https://api.valotcg.com/data/v1/games"


def test_key_and_base_url_from_environment(monkeypatch: pytest.MonkeyPatch, server: MockServer) -> None:
    monkeypatch.setenv("VALO_DATA_API_KEY", "vd_test_env")
    monkeypatch.setenv("VALO_DATA_BASE_URL", "https://api.preprod.valotcg.com/")
    with ValoData(http_client=httpx.Client(transport=httpx.MockTransport(server))) as client:
        client.games.list()
    assert server.last.headers["Authorization"] == "Bearer vd_test_env"
    assert str(server.last.url) == "https://api.preprod.valotcg.com/data/v1/games"


def test_explicit_arguments_win_over_environment(monkeypatch: pytest.MonkeyPatch, server: MockServer) -> None:
    monkeypatch.setenv("VALO_DATA_API_KEY", "vd_test_env")
    http = httpx.Client(transport=httpx.MockTransport(server))
    with ValoData("vd_test_arg", base_url="http://localhost:8007", http_client=http) as client:
        client.games.list()
    assert server.last.headers["Authorization"] == "Bearer vd_test_arg"
    assert str(server.last.url) == "http://localhost:8007/data/v1/games"


@pytest.mark.parametrize("cls", [ValoData, AsyncValoData])
def test_missing_key_is_rejected(monkeypatch: pytest.MonkeyPatch, cls) -> None:
    monkeypatch.delenv("VALO_DATA_API_KEY", raising=False)
    with pytest.raises(ValoDataError, match="VALO_DATA_API_KEY"):
        cls()


def test_negative_max_retries_is_rejected() -> None:
    with pytest.raises(ValueError):
        ValoData(API_KEY, max_retries=-1)


def test_meta_from_headers(client) -> None:
    response = client.analysis.identify("pikachu")
    assert isinstance(response, Response)
    assert isinstance(response.data, models.IdentifyResponse)
    meta = response.meta
    assert meta.request_id == "req_0123456789abcdef01234567"
    assert meta.credits_used == 1
    assert meta.credits_remaining == 499
    assert (meta.rate_limit_limit, meta.rate_limit_remaining, meta.rate_limit_reset) == (60, 59, 1793520000)
    assert meta.status_code == 200
    assert (response.credits_used, response.credits_remaining, response.request_id) == (
        1,
        499,
        "req_0123456789abcdef01234567",
    )


def test_attribute_access_falls_through_to_data(client) -> None:
    response = client.analysis.identify("pikachu")
    assert response.candidates is response.data.candidates
    with pytest.raises(AttributeError):
        _ = response.not_a_field


def test_free_route_without_credit_headers(client, server) -> None:
    server.push(httpx.Response(200, json={"items": []}, headers={"X-Request-Id": "req_free"}))
    response = client.games.list()
    assert response.meta.credits_used is None
    assert response.meta.credits_remaining is None
    assert response.meta.request_id == "req_free"


def test_connection_error_is_wrapped(server: MockServer) -> None:
    def fail(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("refused", request=request)

    server.push(fail)
    http = httpx.Client(transport=httpx.MockTransport(server))
    with ValoData(API_KEY, http_client=http) as client, pytest.raises(valotcg.APIConnectionError):
        client.games.list()


def test_owned_http_client_is_closed() -> None:
    client = ValoData(API_KEY)
    client.close()
    assert client._http.is_closed


def test_injected_http_client_is_left_open(server: MockServer) -> None:
    http = httpx.Client(transport=httpx.MockTransport(server))
    ValoData(API_KEY, http_client=http).close()
    assert not http.is_closed
    http.close()


async def test_async_owned_http_client_is_closed() -> None:
    async with AsyncValoData(API_KEY) as client:
        pass
    assert client._http.is_closed
