"""Calls the real API. Skipped unless VALO_DATA_API_KEY is set; costs about 2 credits."""

from __future__ import annotations

import os

import pytest

from valotcg import AsyncValoData, ValoData, models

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
