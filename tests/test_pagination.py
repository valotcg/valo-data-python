"""Cursor pagination, sync and async."""

from __future__ import annotations

import httpx
from conftest import SCHEMAS, sample, success_headers

from valotcg import apaginate, paginate

ID_FIELDS = {"CardSummary": "card_id", "SealedSummary": "sealed_id", "EditionSummary": "edition_id"}


def page_of(schema: str, ids: list[int], next_cursor: str | None) -> httpx.Response:
    item = sample(SCHEMAS[schema])
    items = [{**item, ID_FIELDS[schema]: i} for i in ids]
    return httpx.Response(200, json={"items": items, "next_cursor": next_cursor}, headers=success_headers())


def queue_pages(server, schema: str) -> None:
    server.push(page_of(schema, [1, 2], "c2"))
    server.push(page_of(schema, [3, 4], "c3"))
    server.push(page_of(schema, [5], None))


def test_cards_iter_search_follows_cursors(client, server) -> None:
    queue_pages(server, "CardSummary")
    ids = [card.card_id for card in client.cards.iter_search("pokemon", q="pikachu", page_size=2)]
    assert ids == [1, 2, 3, 4, 5]
    cursors = [request.url.params.get("cursor") for request in server.requests]
    assert cursors == [None, "c2", "c3"]
    assert all(request.url.params["q"] == "pikachu" for request in server.requests)
    assert all(request.url.params["page_size"] == "2" for request in server.requests)


def test_iteration_is_lazy(client, server) -> None:
    queue_pages(server, "CardSummary")
    iterator = client.cards.iter_search("pokemon")
    assert server.requests == []
    assert next(iterator).card_id == 1
    assert next(iterator).card_id == 2
    assert len(server.requests) == 1


def test_sealed_and_editions_iterators(client, server) -> None:
    queue_pages(server, "SealedSummary")
    assert [s.sealed_id for s in client.sealed.iter_search("onepiece", product_type="booster_box")] == [
        1,
        2,
        3,
        4,
        5,
    ]
    queue_pages(server, "EditionSummary")
    assert [e.edition_id for e in client.editions.iter_list("pokemon", language="fr")] == [1, 2, 3, 4, 5]


def test_generic_paginate_with_start_cursor(client, server) -> None:
    server.push(page_of("CardSummary", [7], None))
    assert [c.card_id for c in paginate(client.cards.search, "magic", cursor="start")] == [7]
    assert server.last.url.params["cursor"] == "start"


async def test_async_iterators(aclient, server) -> None:
    queue_pages(server, "CardSummary")
    assert [card.card_id async for card in aclient.cards.iter_search("pokemon")] == [1, 2, 3, 4, 5]
    queue_pages(server, "SealedSummary")
    assert [s.sealed_id async for s in aclient.sealed.iter_search("pokemon")] == [1, 2, 3, 4, 5]
    queue_pages(server, "EditionSummary")
    assert [e.edition_id async for e in apaginate(aclient.editions.list, "lorcana")] == [1, 2, 3, 4, 5]
