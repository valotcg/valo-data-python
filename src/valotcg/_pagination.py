"""Cursor pagination over `next_cursor`."""

from __future__ import annotations

from collections.abc import AsyncIterator, Awaitable, Callable, Iterator, Sequence
from typing import Any, Protocol, TypeVar

from ._response import Response

T_co = TypeVar("T_co", covariant=True)


class Page(Protocol[T_co]):
    @property
    def items(self) -> Sequence[T_co]: ...

    @property
    def next_cursor(self) -> str | None: ...


def paginate(method: Callable[..., Response[Page[T_co]]], *args: Any, **kwargs: Any) -> Iterator[T_co]:
    """Yield every item of a cursor-paginated method, fetching pages lazily.

    >>> for card in paginate(client.cards.search, "pokemon", q="pikachu"):
    ...     print(card.id)

    Each page is a billed request; stop iterating to stop fetching.
    """
    cursor = kwargs.pop("cursor", None)
    while True:
        page = method(*args, cursor=cursor, **kwargs).data
        yield from page.items
        cursor = page.next_cursor
        if not cursor:
            return


async def apaginate(
    method: Callable[..., Awaitable[Response[Page[T_co]]]], *args: Any, **kwargs: Any
) -> AsyncIterator[T_co]:
    """Async counterpart of `paginate`, for `AsyncValoData` methods."""
    cursor = kwargs.pop("cursor", None)
    while True:
        page = (await method(*args, cursor=cursor, **kwargs)).data
        for item in page.items:
            yield item
        cursor = page.next_cursor
        if not cursor:
            return
