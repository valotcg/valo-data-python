"""One request builder per OpenAPI operation, shared by the sync and async clients."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, datetime
from typing import Any, Generic, Literal, TypeVar
from urllib.parse import quote

from pydantic import BaseModel

from . import models
from .types import (
    BatchInclude,
    Condition,
    Country,
    Direction,
    Grader,
    HistoryGrader,
    Include,
    Kind,
    Label,
    Language,
    Period,
    Product,
    Source,
    Variant,
)

M = TypeVar("M", bound=BaseModel)


@dataclass(frozen=True)
class Route(Generic[M]):
    method: str
    path: str
    model: type[M]
    params: dict[str, Any] | None = None
    json: dict[str, Any] | None = None


def _params(**values: Any) -> dict[str, Any]:
    params: dict[str, Any] = {}
    for key, value in values.items():
        if value is None:
            continue
        if isinstance(value, bool):
            value = "true" if value else "false"
        elif isinstance(value, date):
            value = value.isoformat()
        params[key] = value
    return params


def _include(include: str | Sequence[Include] | None) -> str | None:
    if include is None or isinstance(include, str):
        return include or None
    return ",".join(include) or None


def _segment(value: str | int) -> str:
    return quote(str(value), safe="")


def games_list() -> Route[models.GamesResponse]:
    return Route("GET", "/data/v1/games", models.GamesResponse)


def games_rarities(game: str) -> Route[models.GameRarities]:
    return Route("GET", f"/data/v1/games/{_segment(game)}/rarities", models.GameRarities)


def editions_list(
    game: str,
    *,
    q: str | None = None,
    language: Language | None = None,
    cursor: str | None = None,
    page_size: int | None = None,
) -> Route[models.PageEditionSummary]:
    params = _params(game=game, q=q, language=language, cursor=cursor, page_size=page_size)
    return Route("GET", "/data/v1/editions", models.PageEditionSummary, params)


def cards_search(
    game: str,
    *,
    q: str | None = None,
    edition_id: int | None = None,
    language: Language | None = None,
    rarity: str | None = None,
    cardmarket_product_id: int | None = None,
    tcgplayer_product_id: int | None = None,
    cursor: str | None = None,
    page_size: int | None = None,
) -> Route[models.PageCardSummary]:
    params = _params(
        game=game,
        q=q,
        edition_id=edition_id,
        language=language,
        rarity=rarity,
        cardmarket_product_id=cardmarket_product_id,
        tcgplayer_product_id=tcgplayer_product_id,
        cursor=cursor,
        page_size=page_size,
    )
    return Route("GET", "/data/v1/cards", models.PageCardSummary, params)


def cards_get(card_id: int) -> Route[models.CardDetail]:
    return Route("GET", f"/data/v1/cards/{int(card_id)}", models.CardDetail)


def cards_prices(card_id: int, *, include: str | Sequence[Include] | None = None) -> Route[models.CardPrices]:
    params = _params(include=_include(include))
    return Route("GET", f"/data/v1/cards/{int(card_id)}/prices", models.CardPrices, params)


def cards_batch(
    ids: Sequence[int | str], *, include: Sequence[BatchInclude] | None = None
) -> Route[models.BatchResponse]:
    body: dict[str, Any] = {"ids": list(ids)}
    if include:
        body["include"] = list(include)
    return Route("POST", "/data/v1/cards/batch", models.BatchResponse, json=body)


def cards_price_history(
    card_id: int,
    *,
    source: Source,
    variant: Variant | None = None,
    from_: date | str | None = None,
    to: date | str | None = None,
    market_language: Literal["fr"] | None = None,
    condition: Condition | None = None,
) -> Route[models.CardPriceHistory]:
    params = _params(
        source=source,
        variant=variant,
        to=to,
        market_language=market_language,
        condition=condition,
        **{"from": from_},
    )
    return Route("GET", f"/data/v1/cards/{int(card_id)}/price-history", models.CardPriceHistory, params)


def cards_graded_history(
    card_id: int,
    *,
    grader: HistoryGrader,
    grade: float,
    label: Label | None = None,
    variant: Literal["default", "first_edition"] | None = None,
    from_: date | str | None = None,
    to: date | str | None = None,
) -> Route[models.GradedPriceHistory]:
    params = _params(grader=grader, grade=grade, label=label, variant=variant, to=to, **{"from": from_})
    return Route("GET", f"/data/v1/cards/{int(card_id)}/graded-history", models.GradedPriceHistory, params)


def cards_listings(card_id: int) -> Route[models.CardListings]:
    return Route("GET", f"/data/v1/cards/{int(card_id)}/listings", models.CardListings)


def cards_sales(
    card_id: int,
    *,
    graded: bool | None = None,
    grader: Grader | None = None,
    grade: float | None = None,
    country: Country | None = None,
    days: int | None = None,
    cursor: str | None = None,
) -> Route[models.CardSales]:
    params = _params(graded=graded, grader=grader, grade=grade, country=country, days=days, cursor=cursor)
    return Route("GET", f"/data/v1/cards/{int(card_id)}/sales", models.CardSales, params)


def cards_resolve(
    items: Sequence[models.ResolveItem | dict[str, Any]], *, game: str | None = None
) -> Route[models.ResolveResponse]:
    body: dict[str, Any] = {
        "items": [
            item.model_dump(mode="json", exclude_none=True, exclude_unset=True)
            if isinstance(item, BaseModel)
            else dict(item)
            for item in items
        ]
    }
    if game is not None:
        body["game"] = game
    return Route("POST", "/data/v1/cards/resolve", models.ResolveResponse, json=body)


def cards_changes(
    game: str, *, updated_after: datetime | str, cursor: str | None = None, page_size: int | None = None
) -> Route[models.CardChanges]:
    params = _params(game=game, updated_after=updated_after, cursor=cursor, page_size=page_size)
    return Route("GET", "/data/v1/cards/changes", models.CardChanges, params)


def sealed_changes(
    game: str, *, updated_after: datetime | str, cursor: str | None = None, page_size: int | None = None
) -> Route[models.SealedChanges]:
    params = _params(game=game, updated_after=updated_after, cursor=cursor, page_size=page_size)
    return Route("GET", "/data/v1/sealed/changes", models.SealedChanges, params)


def sealed_search(
    game: str,
    *,
    q: str | None = None,
    edition_id: int | None = None,
    product_type: str | None = None,
    language: Language | None = None,
    cursor: str | None = None,
    page_size: int | None = None,
) -> Route[models.PageSealedSummary]:
    params = _params(
        game=game,
        q=q,
        edition_id=edition_id,
        product_type=product_type,
        language=language,
        cursor=cursor,
        page_size=page_size,
    )
    return Route("GET", "/data/v1/sealed", models.PageSealedSummary, params)


def sealed_get(sealed_id: int) -> Route[models.SealedDetail]:
    return Route("GET", f"/data/v1/sealed/{int(sealed_id)}", models.SealedDetail)


def sealed_prices(sealed_id: int) -> Route[models.SealedPrices]:
    return Route("GET", f"/data/v1/sealed/{int(sealed_id)}/prices", models.SealedPrices)


def sealed_price_history(
    sealed_id: int,
    *,
    source: Source,
    from_: date | str | None = None,
    to: date | str | None = None,
) -> Route[models.SealedPriceHistory]:
    params = _params(source=source, to=to, **{"from": from_})
    return Route("GET", f"/data/v1/sealed/{int(sealed_id)}/price-history", models.SealedPriceHistory, params)


def analysis_identify(
    q: str, *, game: str | None = None, language: Language | None = None
) -> Route[models.IdentifyResponse]:
    params = _params(q=q, game=game, language=language)
    return Route("GET", "/data/v1/analysis/identify", models.IdentifyResponse, params)


def analysis_card_summary(
    card_id: int, *, include: str | Sequence[Include] | None = None
) -> Route[models.PriceSummary]:
    params = _params(include=_include(include))
    return Route("GET", f"/data/v1/analysis/cards/{int(card_id)}/summary", models.PriceSummary, params)


def analysis_sealed_summary(sealed_id: int) -> Route[models.PriceSummary]:
    return Route("GET", f"/data/v1/analysis/sealed/{int(sealed_id)}/summary", models.PriceSummary)


def analysis_compare(
    ids: Sequence[int | str], *, include: Sequence[Include] | None = None
) -> Route[models.CompareResponse]:
    body: dict[str, Any] = {"ids": list(ids)}
    if include:
        body["include"] = list(include)
    return Route("POST", "/data/v1/analysis/compare", models.CompareResponse, json=body)


def analysis_top_movers(
    game: str,
    *,
    period: Period | None = None,
    direction: Direction | None = None,
    edition_id: int | None = None,
    language: Language | None = None,
    limit: int | None = None,
    reliable: bool | None = None,
) -> Route[models.TopMovers]:
    params = _params(
        game=game,
        period=period,
        direction=direction,
        edition_id=edition_id,
        language=language,
        limit=limit,
        reliable=reliable,
    )
    return Route("GET", "/data/v1/analysis/top-movers", models.TopMovers, params)


def analysis_top_priced(
    game: str,
    *,
    kind: Kind,
    language: Language | None = None,
    edition_id: int | None = None,
    product_type: str | None = None,
    limit: int | None = None,
) -> Route[models.TopPriced]:
    params = _params(
        game=game,
        kind=kind,
        language=language,
        edition_id=edition_id,
        product_type=product_type,
        limit=limit,
    )
    return Route("GET", "/data/v1/analysis/top-priced", models.TopPriced, params)


def analysis_edition_overview(edition_id: int) -> Route[models.EditionOverview]:
    return Route("GET", f"/data/v1/analysis/editions/{int(edition_id)}/overview", models.EditionOverview)


def usage(product: Product | None = None) -> Route[models.UsageResponse]:
    return Route("GET", "/developer/v1/usage", models.UsageResponse, _params(product=product))
