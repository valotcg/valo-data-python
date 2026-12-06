"""Calls the real API. Skipped unless VALO_DATA_API_KEY is set; about 25 credits."""

from __future__ import annotations

import os

import pytest

from valotcg import AsyncValoData, PermissionDeniedError, ValoData, models

pytestmark = [
    pytest.mark.live,
    pytest.mark.skipif(not os.environ.get("VALO_DATA_API_KEY"), reason="VALO_DATA_API_KEY not set"),
]


def test_identify_then_summary() -> None:
    with ValoData() as client:
        found = client.analysis.identify("charizard", game="pokemon")
        assert isinstance(found.data, models.IdentifyResponse)
        assert found.meta.request_id
        assert found.data.candidates, "no candidate for charizard"
        summary = client.analysis.card_summary(found.data.candidates[0].card.card_id)
        assert isinstance(summary.data, models.PriceSummary)
        assert summary.meta.credits_remaining is not None


async def test_async_games() -> None:
    async with AsyncValoData() as client:
        games = await client.games.list()
        assert games.data.items


CARD_ID = 28246  # Dracaufeu-ex 151 FR, the card of the OpenAPI examples


def test_summary_carries_the_valotcg_price() -> None:
    with ValoData() as client:
        summary = client.analysis.card_summary(CARD_ID).data
        price = summary.valotcg_price
        assert price.status in ("available", "stale", "missing")
        assert (price.amount is None) == (price.status == "missing")
        assert price.currency == "EUR"
        assert summary.valotcg_price_variants[0].variant == "default"
        assert summary.card.printed_number
        for quote in summary.prices:
            assert isinstance(quote.flags, list)
            assert (quote.amount_eur is not None) == (quote.currency == "USD" and quote.amount is not None)


def test_resolve_and_marketplace_search() -> None:
    with ValoData() as client:
        resolved = client.cards.resolve(
            [{"query": "dracaufeu ex 199 151", "language": "fr"}, {"cardmarket_product_id": 2147483000}],
            game="pokemon",
        ).data
        assert [item.index for item in resolved.items] == [0, 1]
        assert resolved.items[1].status == "not_found"
        detail = client.cards.get(CARD_ID).data
        if detail.cardmarket_product_id is not None:  # ids are Growth+, null below
            page = client.cards.search("pokemon", cardmarket_product_id=detail.cardmarket_product_id).data
            assert CARD_ID in [card.card_id for card in page.items]


def test_listings_and_graded_history() -> None:
    with ValoData() as client:
        assert client.cards.listings(CARD_ID).data.card_id == CARD_ID
        try:
            history = client.cards.graded_history(CARD_ID, grader="psa", grade=10).data
        except PermissionDeniedError as error:  # Starter plan and above
            assert error.code == "plan_feature_unavailable"
        else:
            assert history.card_id == CARD_ID


def test_scale_routes_answer_or_refuse_by_plan() -> None:
    with ValoData() as client:
        calls = (
            lambda: client.cards.sales(CARD_ID, days=365).data.items,
            lambda: (
                client.cards.changes("pokemon", updated_after="2026-12-01T00:00:00Z", page_size=5).data.items
            ),
            lambda: (
                client.sealed.changes("pokemon", updated_after="2026-12-01T00:00:00Z", page_size=5).data.items
            ),
        )
        for call in calls:
            try:
                assert isinstance(call(), list)
            except PermissionDeniedError as error:  # Scale plan
                assert error.code == "plan_feature_unavailable"
