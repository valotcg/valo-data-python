"""Responses must keep parsing when the API adds an enum value or a field."""

from __future__ import annotations

import httpx
import pydantic
import pytest
from conftest import SCHEMAS, sample, success_headers

from valotcg import models


def test_unknown_enum_value_and_field_parse(client, server) -> None:
    body = sample(SCHEMAS["PriceSummary"])
    body["valotcg_price"]["status"] = "brand_new_state"
    body["prices"][0]["source"] = "new_marketplace"
    body["prices"][0]["new_quote_field"] = 1
    body["prices"][0]["flags"] = ["divergent", "flag_added_later"]
    body["field_added_later"] = {"nested": True}
    server.push(httpx.Response(200, json=body, headers=success_headers()))
    summary = client.analysis.card_summary(1).data
    assert summary.valotcg_price.status == "brand_new_state"
    assert summary.prices[0].source == "new_marketplace"
    assert summary.prices[0].flags == ["divergent", "flag_added_later"]


def test_known_enum_values_still_parse() -> None:
    quote = models.PriceQuote.model_validate(sample(SCHEMAS["PriceQuote"]))
    assert quote.source == "cardmarket"


def test_request_models_stay_strict() -> None:
    with pytest.raises(pydantic.ValidationError):
        models.BatchRequest(ids=[1], include=["unknown"])
