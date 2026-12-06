"""Every OpenAPI operation: method, path, query parameters, body and parsed model, sync and async."""

from __future__ import annotations

import json
from datetime import date, datetime, timezone
from typing import Any

import httpx
import pytest
from conftest import SCHEMAS, SPEC, sample

from valotcg import models

# (call on the client, method, path, expected query, expected JSON body, model)
ROUTES: list[tuple[str, Any, str, str, dict[str, str], Any, type]] = [
    ("games.list", lambda c: c.games.list(), "GET", "/data/v1/games", {}, None, models.GamesResponse),
    (
        "games.rarities",
        lambda c: c.games.rarities("onepiece"),
        "GET",
        "/data/v1/games/onepiece/rarities",
        {},
        None,
        models.GameRarities,
    ),
    (
        "editions.list",
        lambda c: c.editions.list("pokemon", q="evolutions", language="fr", cursor="abc", page_size=20),
        "GET",
        "/data/v1/editions",
        {"game": "pokemon", "q": "evolutions", "language": "fr", "cursor": "abc", "page_size": "20"},
        None,
        models.PageEditionSummary,
    ),
    (
        "cards.search",
        lambda c: c.cards.search(
            "pokemon", q="pikachu", edition_id=12, language="en", rarity="rare", cursor="c1", page_size=100
        ),
        "GET",
        "/data/v1/cards",
        {
            "game": "pokemon",
            "q": "pikachu",
            "edition_id": "12",
            "language": "en",
            "rarity": "rare",
            "cursor": "c1",
            "page_size": "100",
        },
        None,
        models.PageCardSummary,
    ),
    ("cards.get", lambda c: c.cards.get(42), "GET", "/data/v1/cards/42", {}, None, models.CardDetail),
    (
        "cards.prices",
        lambda c: c.cards.prices(42, include=["graded", "population"]),
        "GET",
        "/data/v1/cards/42/prices",
        {"include": "graded,population"},
        None,
        models.CardPrices,
    ),
    (
        "cards.batch",
        lambda c: c.cards.batch([1, 2, "sealed:7"], include=["graded"]),
        "POST",
        "/data/v1/cards/batch",
        {},
        {"ids": [1, 2, "sealed:7"], "include": ["graded"]},
        models.BatchResponse,
    ),
    (
        "cards.price_history",
        lambda c: c.cards.price_history(
            42,
            source="cardmarket",
            variant="foil",
            from_=date(2026, 1, 1),
            to="2026-06-30",
            market_language="fr",
            condition="NM",
        ),
        "GET",
        "/data/v1/cards/42/price-history",
        {
            "source": "cardmarket",
            "variant": "foil",
            "from": "2026-01-01",
            "to": "2026-06-30",
            "market_language": "fr",
            "condition": "NM",
        },
        None,
        models.CardPriceHistory,
    ),
    (
        "sealed.search",
        lambda c: c.sealed.search(
            "lorcana", q="booster", edition_id=3, product_type="booster_box", language="de"
        ),
        "GET",
        "/data/v1/sealed",
        {
            "game": "lorcana",
            "q": "booster",
            "edition_id": "3",
            "product_type": "booster_box",
            "language": "de",
        },
        None,
        models.PageSealedSummary,
    ),
    ("sealed.get", lambda c: c.sealed.get(9), "GET", "/data/v1/sealed/9", {}, None, models.SealedDetail),
    (
        "sealed.prices",
        lambda c: c.sealed.prices(9),
        "GET",
        "/data/v1/sealed/9/prices",
        {},
        None,
        models.SealedPrices,
    ),
    (
        "sealed.price_history",
        lambda c: c.sealed.price_history(9, source="us_market", from_="2026-01-01"),
        "GET",
        "/data/v1/sealed/9/price-history",
        {"source": "us_market", "from": "2026-01-01"},
        None,
        models.SealedPriceHistory,
    ),
    (
        "analysis.identify",
        lambda c: c.analysis.identify("charizard 4/102", game="pokemon", language="en"),
        "GET",
        "/data/v1/analysis/identify",
        {"q": "charizard 4/102", "game": "pokemon", "language": "en"},
        None,
        models.IdentifyResponse,
    ),
    (
        "analysis.card_summary",
        lambda c: c.analysis.card_summary(42, include="graded"),
        "GET",
        "/data/v1/analysis/cards/42/summary",
        {"include": "graded"},
        None,
        models.PriceSummary,
    ),
    (
        "analysis.sealed_summary",
        lambda c: c.analysis.sealed_summary(9),
        "GET",
        "/data/v1/analysis/sealed/9/summary",
        {},
        None,
        models.PriceSummary,
    ),
    (
        "analysis.compare",
        lambda c: c.analysis.compare([42, "sealed:9"]),
        "POST",
        "/data/v1/analysis/compare",
        {},
        {"ids": [42, "sealed:9"]},
        models.CompareResponse,
    ),
    (
        "analysis.top_movers",
        lambda c: c.analysis.top_movers(
            "magic", period=7, direction="down", edition_id=5, language="en", limit=25, reliable=True
        ),
        "GET",
        "/data/v1/analysis/top-movers",
        {
            "game": "magic",
            "period": "7",
            "direction": "down",
            "edition_id": "5",
            "language": "en",
            "limit": "25",
            "reliable": "true",
        },
        None,
        models.TopMovers,
    ),
    (
        "analysis.top_priced",
        lambda c: c.analysis.top_priced(
            "yugioh", kind="sealed", language="ja", edition_id=4, product_type="booster_box", limit=5
        ),
        "GET",
        "/data/v1/analysis/top-priced",
        {
            "game": "yugioh",
            "kind": "sealed",
            "language": "ja",
            "edition_id": "4",
            "product_type": "booster_box",
            "limit": "5",
        },
        None,
        models.TopPriced,
    ),
    (
        "analysis.edition_overview",
        lambda c: c.analysis.edition_overview(77),
        "GET",
        "/data/v1/analysis/editions/77/overview",
        {},
        None,
        models.EditionOverview,
    ),
    (
        "cards.search by marketplace id",
        lambda c: c.cards.search("pokemon", cardmarket_product_id=733794, tcgplayer_product_id=517045),
        "GET",
        "/data/v1/cards",
        {"game": "pokemon", "cardmarket_product_id": "733794", "tcgplayer_product_id": "517045"},
        None,
        models.PageCardSummary,
    ),
    (
        "cards.batch with listings",
        lambda c: c.cards.batch([1], include=["listings"]),
        "POST",
        "/data/v1/cards/batch",
        {},
        {"ids": [1], "include": ["listings"]},
        models.BatchResponse,
    ),
    (
        "cards.graded_history",
        lambda c: c.cards.graded_history(
            42,
            grader="psa",
            grade=9.5,
            label="gold",
            variant="first_edition",
            from_=date(2026, 1, 1),
            to="2026-06-30",
        ),
        "GET",
        "/data/v1/cards/42/graded-history",
        {
            "grader": "psa",
            "grade": "9.5",
            "label": "gold",
            "variant": "first_edition",
            "from": "2026-01-01",
            "to": "2026-06-30",
        },
        None,
        models.GradedPriceHistory,
    ),
    (
        "cards.listings",
        lambda c: c.cards.listings(42),
        "GET",
        "/data/v1/cards/42/listings",
        {},
        None,
        models.CardListings,
    ),
    (
        "cards.sales",
        lambda c: c.cards.sales(42, graded=True, grader="psa", grade=10, country="FR", days=30, cursor="s1"),
        "GET",
        "/data/v1/cards/42/sales",
        {"graded": "true", "grader": "psa", "grade": "10", "country": "FR", "days": "30", "cursor": "s1"},
        None,
        models.CardSales,
    ),
    (
        "cards.resolve",
        lambda c: c.cards.resolve(
            [
                {"query": "dracaufeu ex 199 151", "language": "fr"},
                models.ResolveItem(cardmarket_product_id=733794),
            ],
            game="pokemon",
        ),
        "POST",
        "/data/v1/cards/resolve",
        {},
        {
            "items": [{"query": "dracaufeu ex 199 151", "language": "fr"}, {"cardmarket_product_id": 733794}],
            "game": "pokemon",
        },
        models.ResolveResponse,
    ),
    (
        "cards.changes",
        lambda c: c.cards.changes(
            "pokemon",
            updated_after=datetime(2026, 12, 6, 8, 55, tzinfo=timezone.utc),
            cursor="k1",
            page_size=100,
        ),
        "GET",
        "/data/v1/cards/changes",
        {"game": "pokemon", "updated_after": "2026-12-06T08:55:00+00:00", "cursor": "k1", "page_size": "100"},
        None,
        models.CardChanges,
    ),
    (
        "sealed.changes",
        lambda c: c.sealed.changes("pokemon", updated_after="2026-12-06T08:55:00Z"),
        "GET",
        "/data/v1/sealed/changes",
        {"game": "pokemon", "updated_after": "2026-12-06T08:55:00Z"},
        None,
        models.SealedChanges,
    ),
    (
        "usage",
        lambda c: c.usage(product="vision"),
        "GET",
        "/developer/v1/usage",
        {"product": "vision"},
        None,
        models.UsageResponse,
    ),
]

IDS = [route[0] for route in ROUTES]


def test_every_openapi_operation_is_covered() -> None:
    documented = {(m.upper(), p) for p, ops in SPEC["paths"].items() for m in ops if m in ("get", "post")}
    assert len(documented) == 26
    covered = set()
    for _name, _call, method, path, *_ in ROUTES:
        candidates = [
            template
            for template in SPEC["paths"]
            if method.lower() in SPEC["paths"][template]
            and len(path.split("/")) == len(template.split("/"))
            and all(
                t.startswith("{") or t == p for p, t in zip(path.split("/"), template.split("/"), strict=True)
            )
        ]
        covered.add((method, candidates[0]))
    assert covered == documented


def check(server, response, method, path, query, body, model) -> None:
    request = server.last
    assert request.method == method
    assert request.url.path == path
    assert dict(request.url.params) == query
    if body is None:
        assert request.content == b""
    else:
        assert json.loads(request.content) == body
        assert request.headers["Content-Type"] == "application/json"
    assert isinstance(response.data, model)
    assert response.meta.credits_used == 1


@pytest.mark.parametrize(("name", "call", "method", "path", "query", "body", "model"), ROUTES, ids=IDS)
def test_sync_route(client, server, name, call, method, path, query, body, model) -> None:
    check(server, call(client), method, path, query, body, model)


@pytest.mark.parametrize(("name", "call", "method", "path", "query", "body", "model"), ROUTES, ids=IDS)
async def test_async_route(aclient, server, name, call, method, path, query, body, model) -> None:
    check(server, await call(aclient), method, path, query, body, model)


def test_defaults_are_left_to_the_server(client, server) -> None:
    client.cards.search("pokemon")
    assert dict(server.last.url.params) == {"game": "pokemon"}
    client.analysis.top_movers("pokemon", reliable=False)
    assert dict(server.last.url.params) == {"game": "pokemon", "reliable": "false"}


def test_path_segments_are_escaped(client, server) -> None:
    server.push(httpx.Response(200, json=sample(SCHEMAS["GameRarities"])))
    client.games.rarities("one piece/x")
    assert server.last.url.raw_path == b"/data/v1/games/one%20piece%2Fx/rarities"
