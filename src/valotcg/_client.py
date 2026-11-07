"""Sync and async HTTP clients."""

from __future__ import annotations

import os
from asyncio import sleep as _async_sleep
from time import sleep as _sleep
from typing import Any, TypeVar

import httpx
from pydantic import BaseModel

from . import _routes
from ._errors import RETRYABLE_429_CODES, APIConnectionError, ValoDataError, error_code, error_from_response
from ._resources import (
    Analysis,
    AsyncAnalysis,
    AsyncCards,
    AsyncEditions,
    AsyncGames,
    AsyncSealed,
    Cards,
    Editions,
    Games,
    Sealed,
)
from ._response import Meta, Response
from ._version import __version__
from .models import UsageResponse
from .types import Product

M = TypeVar("M", bound=BaseModel)

DEFAULT_BASE_URL = "https://api.valotcg.com"
DEFAULT_TIMEOUT = 30.0
DEFAULT_MAX_RETRIES = 2
MAX_RETRY_DELAY = 60.0
API_KEY_ENV = "VALO_DATA_API_KEY"
BASE_URL_ENV = "VALO_DATA_BASE_URL"


class _BaseClient:
    def __init__(
        self,
        api_key: str | None,
        base_url: str | None,
        max_retries: int,
    ) -> None:
        key = api_key if api_key is not None else os.environ.get(API_KEY_ENV)
        if not key:
            raise ValoDataError(
                f"No API key: pass api_key= or set {API_KEY_ENV}. "
                "Create a free Sandbox key at https://valotcg.com/developers/account"
            )
        if max_retries < 0:
            raise ValueError("max_retries must be >= 0")
        self.api_key = key
        self.base_url = (base_url or os.environ.get(BASE_URL_ENV) or DEFAULT_BASE_URL).rstrip("/")
        self.max_retries = max_retries

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Accept": "application/json",
            "User-Agent": f"valotcg-python/{__version__}",
        }

    def _retry_delay(self, response: httpx.Response, attempt: int) -> float | None:
        """Seconds to wait before retrying, or None when the response must be raised."""
        if response.status_code != 429 or attempt >= self.max_retries:
            return None
        if error_code(response) not in RETRYABLE_429_CODES:
            return None
        value = response.headers.get("Retry-After")
        try:
            delay = float(value) if value is not None else 1.0
        except ValueError:
            delay = 1.0
        return min(max(delay, 0.0), MAX_RETRY_DELAY)

    @staticmethod
    def _parse(route: _routes.Route[M], response: httpx.Response) -> Response[M]:
        if response.status_code >= 400:
            raise error_from_response(response)
        return Response(data=route.model.model_validate(response.json()), meta=Meta.from_response(response))


class ValoData(_BaseClient):
    """Synchronous Valo.Data client.

    >>> client = ValoData()  # reads VALO_DATA_API_KEY
    >>> client.analysis.identify("charizard 4/102", game="pokemon").data.candidates[0].card.name
    """

    def __init__(
        self,
        api_key: str | None = None,
        *,
        base_url: str | None = None,
        timeout: float | httpx.Timeout = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
        http_client: httpx.Client | None = None,
    ) -> None:
        super().__init__(api_key, base_url, max_retries)
        self._owns_http_client = http_client is None
        self._http = http_client or httpx.Client(timeout=timeout)
        self.games = Games(self)
        self.editions = Editions(self)
        self.cards = Cards(self)
        self.sealed = Sealed(self)
        self.analysis = Analysis(self)

    def usage(self, product: Product | None = None) -> Response[UsageResponse]:
        """`GET /developer/v1/usage`: plan, credits used and remaining, daily breakdown. Free."""
        return self._request(_routes.usage(product))

    def _request(self, route: _routes.Route[M]) -> Response[M]:
        attempt = 0
        while True:
            try:
                response = self._http.request(
                    route.method,
                    self.base_url + route.path,
                    params=route.params,
                    json=route.json,
                    headers=self._headers(),
                )
            except httpx.TransportError as exc:
                raise APIConnectionError(f"Connection error: {exc}") from exc
            delay = self._retry_delay(response, attempt)
            if delay is None:
                return self._parse(route, response)
            response.close()
            attempt += 1
            _sleep(delay)

    def close(self) -> None:
        if self._owns_http_client:
            self._http.close()

    def __enter__(self) -> ValoData:
        return self

    def __exit__(self, *exc: Any) -> None:
        self.close()


class AsyncValoData(_BaseClient):
    """Asynchronous Valo.Data client, same surface as `ValoData` with awaitable methods."""

    def __init__(
        self,
        api_key: str | None = None,
        *,
        base_url: str | None = None,
        timeout: float | httpx.Timeout = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        super().__init__(api_key, base_url, max_retries)
        self._owns_http_client = http_client is None
        self._http = http_client or httpx.AsyncClient(timeout=timeout)
        self.games = AsyncGames(self)
        self.editions = AsyncEditions(self)
        self.cards = AsyncCards(self)
        self.sealed = AsyncSealed(self)
        self.analysis = AsyncAnalysis(self)

    async def usage(self, product: Product | None = None) -> Response[UsageResponse]:
        """`GET /developer/v1/usage`: plan, credits used and remaining, daily breakdown. Free."""
        return await self._request(_routes.usage(product))

    async def _request(self, route: _routes.Route[M]) -> Response[M]:
        attempt = 0
        while True:
            try:
                response = await self._http.request(
                    route.method,
                    self.base_url + route.path,
                    params=route.params,
                    json=route.json,
                    headers=self._headers(),
                )
            except httpx.TransportError as exc:
                raise APIConnectionError(f"Connection error: {exc}") from exc
            delay = self._retry_delay(response, attempt)
            if delay is None:
                return self._parse(route, response)
            await response.aclose()
            attempt += 1
            await _async_sleep(delay)

    async def close(self) -> None:
        if self._owns_http_client:
            await self._http.aclose()

    async def __aenter__(self) -> AsyncValoData:
        return self

    async def __aexit__(self, *exc: Any) -> None:
        await self.close()
