"""Resource groups. Each method maps to one OpenAPI operation; see `_routes.py` for the parameters."""

from __future__ import annotations

from collections.abc import AsyncIterator, Iterator, Sequence
from datetime import date, datetime
from typing import TYPE_CHECKING, Any, Literal

from . import _routes
from ._pagination import apaginate, paginate
from ._response import Response
from .models import (
    BatchResponse,
    CardChange,
    CardChanges,
    CardDetail,
    CardListings,
    CardPriceHistory,
    CardPrices,
    CardSale,
    CardSales,
    CardSummary,
    CompareResponse,
    EditionOverview,
    EditionSummary,
    GameRarities,
    GamesResponse,
    GradedPriceHistory,
    IdentifyResponse,
    PageCardSummary,
    PageEditionSummary,
    PageSealedSummary,
    PriceSummary,
    ResolveItem,
    ResolveResponse,
    SealedChange,
    SealedChanges,
    SealedDetail,
    SealedPriceHistory,
    SealedPrices,
    SealedSummary,
    TopMovers,
    TopPriced,
)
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
    Source,
    Variant,
)

if TYPE_CHECKING:
    from ._client import AsyncValoData, ValoData


class _Resource:
    def __init__(self, client: ValoData) -> None:
        self._client = client


class _AsyncResource:
    def __init__(self, client: AsyncValoData) -> None:
        self._client = client


class Games(_Resource):
    """Games and their rarities."""

    def list(self) -> Response[GamesResponse]:
        """`GET /data/v1/games`: the 14 TCGs, their languages and source coverage. Free."""
        return self._client._request(_routes.games_list())

    def rarities(self, game: str) -> Response[GameRarities]:
        """`GET /data/v1/games/{game}/rarities`: canonical rarity codes of a game. Free."""
        return self._client._request(_routes.games_rarities(game))


class Editions(_Resource):
    """Editions (sets) of a game."""

    def list(
        self,
        game: str,
        *,
        q: str | None = None,
        language: Language | None = None,
        cursor: str | None = None,
        page_size: int | None = None,
    ) -> Response[PageEditionSummary]:
        """`GET /data/v1/editions`: one page of editions (`page_size` 1-100, default 50)."""
        return self._client._request(
            _routes.editions_list(game, q=q, language=language, cursor=cursor, page_size=page_size)
        )

    def iter_list(
        self,
        game: str,
        *,
        q: str | None = None,
        language: Language | None = None,
        page_size: int | None = None,
    ) -> Iterator[EditionSummary]:
        """Iterate over every result of `list`, page after page (one billed request per page)."""
        return paginate(self.list, game, q=q, language=language, page_size=page_size)


class Cards(_Resource):
    """Card catalogue, prices and history."""

    def search(
        self,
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
    ) -> Response[PageCardSummary]:
        """`GET /data/v1/cards`: one page of cards (`page_size` 1-100, default 50).

        `cardmarket_product_id` and `tcgplayer_product_id` find the cards of a marketplace id (Growth+).
        """
        return self._client._request(
            _routes.cards_search(
                game,
                q=q,
                edition_id=edition_id,
                language=language,
                rarity=rarity,
                cardmarket_product_id=cardmarket_product_id,
                tcgplayer_product_id=tcgplayer_product_id,
                cursor=cursor,
                page_size=page_size,
            )
        )

    def get(self, card_id: int) -> Response[CardDetail]:
        """`GET /data/v1/cards/{card_id}`: card detail with marketplace ids."""
        return self._client._request(_routes.cards_get(card_id))

    def prices(self, card_id: int, *, include: str | Sequence[Include] | None = None) -> Response[CardPrices]:
        """`GET /data/v1/cards/{card_id}/prices`. `include`: `graded`, `population` (+1 credit each)."""
        return self._client._request(_routes.cards_prices(card_id, include=include))

    def batch(
        self, ids: Sequence[int | str], *, include: Sequence[BatchInclude] | None = None
    ) -> Response[BatchResponse]:
        """`POST /data/v1/cards/batch`: prices of up to 100 ids; sealed ids are written `"sealed:1234"`.

        `include`: `graded`, `population`, `listings`, `valotcg_price` (+1 credit per item each).
        """
        return self._client._request(_routes.cards_batch(ids, include=include))

    def price_history(
        self,
        card_id: int,
        *,
        source: Source,
        variant: Variant | None = None,
        from_: date | str | None = None,
        to: date | str | None = None,
        market_language: Literal["fr"] | None = None,
        condition: Condition | None = None,
    ) -> Response[CardPriceHistory]:
        """`GET /data/v1/cards/{card_id}/price-history`. `from_` maps to the `from` query parameter."""
        return self._client._request(
            _routes.cards_price_history(
                card_id,
                source=source,
                variant=variant,
                from_=from_,
                to=to,
                market_language=market_language,
                condition=condition,
            )
        )

    def iter_search(
        self,
        game: str,
        *,
        q: str | None = None,
        edition_id: int | None = None,
        language: Language | None = None,
        rarity: str | None = None,
        page_size: int | None = None,
    ) -> Iterator[CardSummary]:
        """Iterate over every result of `search`, page after page (one billed request per page)."""
        return paginate(
            self.search,
            game,
            q=q,
            edition_id=edition_id,
            language=language,
            rarity=rarity,
            page_size=page_size,
        )

    def graded_history(
        self,
        card_id: int,
        *,
        grader: HistoryGrader,
        grade: float,
        label: Label | None = None,
        variant: Literal["default", "first_edition"] | None = None,
        from_: date | str | None = None,
        to: date | str | None = None,
    ) -> Response[GradedPriceHistory]:
        """`GET /data/v1/cards/{card_id}/graded-history`: daily sold prices of a grader and grade.

        3 credits, Starter plan and above. `from_` maps to `from`.
        """
        return self._client._request(
            _routes.cards_graded_history(
                card_id, grader=grader, grade=grade, label=label, variant=variant, from_=from_, to=to
            )
        )

    def listings(self, card_id: int) -> Response[CardListings]:
        """`GET /data/v1/cards/{card_id}/listings`: listing prices on eBay and Vinted (1 credit)."""
        return self._client._request(_routes.cards_listings(card_id))

    def sales(
        self,
        card_id: int,
        *,
        graded: bool | None = None,
        grader: Grader | None = None,
        grade: float | None = None,
        country: Country | None = None,
        days: int | None = None,
        cursor: str | None = None,
    ) -> Response[CardSales]:
        """`GET /data/v1/cards/{card_id}/sales`: a page of individual eBay sales (5 credits, Scale)."""
        return self._client._request(
            _routes.cards_sales(
                card_id, graded=graded, grader=grader, grade=grade, country=country, days=days, cursor=cursor
            )
        )

    def iter_sales(
        self,
        card_id: int,
        *,
        graded: bool | None = None,
        grader: Grader | None = None,
        grade: float | None = None,
        country: Country | None = None,
        days: int | None = None,
    ) -> Iterator[CardSale]:
        """Iterate over every sale of `sales`, page after page (5 credits per page)."""
        return paginate(
            self.sales, card_id, graded=graded, grader=grader, grade=grade, country=country, days=days
        )

    def resolve(
        self, items: Sequence[ResolveItem | dict[str, Any]], *, game: str | None = None
    ) -> Response[ResolveResponse]:
        """`POST /data/v1/cards/resolve`: up to 100 references to cards or sealed products (1 credit per 25).

        Each item carries `query` or the printed `name`, `number` and `set` (Starter plan and above), or
        `cardmarket_product_id` or `tcgplayer_product_id` (Growth plan and above), and optionally `type`
        (`card`, `sealed`, `any`), `game`, `language`, `variant` and `row_key`, echoed back.
        """
        return self._client._request(_routes.cards_resolve(items, game=game))

    def changes(
        self,
        game: str,
        *,
        updated_after: datetime | str,
        cursor: str | None = None,
        page_size: int | None = None,
    ) -> Response[CardChanges]:
        """`GET /data/v1/cards/changes`: cards priced anew since `updated_after` (1 credit per card, Scale).

        Pass the `as_of` of your previous synchronisation as `updated_after`.
        """
        return self._client._request(
            _routes.cards_changes(game, updated_after=updated_after, cursor=cursor, page_size=page_size)
        )

    def iter_changes(
        self, game: str, *, updated_after: datetime | str, page_size: int | None = None
    ) -> Iterator[CardChange]:
        """Iterate over every changed card of `changes`; removals are on each page's `removed`."""
        return paginate(self.changes, game, updated_after=updated_after, page_size=page_size)


class Sealed(_Resource):
    """Sealed products, prices and history."""

    def search(
        self,
        game: str,
        *,
        q: str | None = None,
        edition_id: int | None = None,
        product_type: str | None = None,
        language: Language | None = None,
        cursor: str | None = None,
        page_size: int | None = None,
    ) -> Response[PageSealedSummary]:
        """`GET /data/v1/sealed`: one page of sealed products (`page_size` 1-100, default 50)."""
        return self._client._request(
            _routes.sealed_search(
                game,
                q=q,
                edition_id=edition_id,
                product_type=product_type,
                language=language,
                cursor=cursor,
                page_size=page_size,
            )
        )

    def get(self, sealed_id: int) -> Response[SealedDetail]:
        """`GET /data/v1/sealed/{sealed_id}`: sealed product detail."""
        return self._client._request(_routes.sealed_get(sealed_id))

    def prices(self, sealed_id: int) -> Response[SealedPrices]:
        """`GET /data/v1/sealed/{sealed_id}/prices`."""
        return self._client._request(_routes.sealed_prices(sealed_id))

    def price_history(
        self,
        sealed_id: int,
        *,
        source: Source,
        from_: date | str | None = None,
        to: date | str | None = None,
    ) -> Response[SealedPriceHistory]:
        """`GET /data/v1/sealed/{sealed_id}/price-history`. `from_` maps to `from`."""
        return self._client._request(
            _routes.sealed_price_history(sealed_id, source=source, from_=from_, to=to)
        )

    def iter_search(
        self,
        game: str,
        *,
        q: str | None = None,
        edition_id: int | None = None,
        product_type: str | None = None,
        language: Language | None = None,
        page_size: int | None = None,
    ) -> Iterator[SealedSummary]:
        """Iterate over every result of `search`, page after page (one billed request per page)."""
        return paginate(
            self.search,
            game,
            q=q,
            edition_id=edition_id,
            product_type=product_type,
            language=language,
            page_size=page_size,
        )

    def changes(
        self,
        game: str,
        *,
        updated_after: datetime | str,
        cursor: str | None = None,
        page_size: int | None = None,
    ) -> Response[SealedChanges]:
        """`GET /data/v1/sealed/changes`: products priced anew since `updated_after` (1 credit each, Scale).

        Pass the `as_of` of your previous synchronisation as `updated_after`.
        """
        return self._client._request(
            _routes.sealed_changes(game, updated_after=updated_after, cursor=cursor, page_size=page_size)
        )

    def iter_changes(
        self, game: str, *, updated_after: datetime | str, page_size: int | None = None
    ) -> Iterator[SealedChange]:
        """Iterate over every changed product of `changes`; removals are on each page's `removed`."""
        return paginate(self.changes, game, updated_after=updated_after, page_size=page_size)


class Analysis(_Resource):
    """Identification and price analysis."""

    def identify(
        self, q: str, *, game: str | None = None, language: Language | None = None
    ) -> Response[IdentifyResponse]:
        """`GET /data/v1/analysis/identify`: up to 5 cards matching free text such as `"charizard 4/102"`."""
        return self._client._request(_routes.analysis_identify(q, game=game, language=language))

    def card_summary(
        self, card_id: int, *, include: str | Sequence[Include] | None = None
    ) -> Response[PriceSummary]:
        """`GET /data/v1/analysis/cards/{card_id}/summary`: ValoTCG price per variant, changes, quotes."""
        return self._client._request(_routes.analysis_card_summary(card_id, include=include))

    def sealed_summary(self, sealed_id: int) -> Response[PriceSummary]:
        """`GET /data/v1/analysis/sealed/{sealed_id}/summary`."""
        return self._client._request(_routes.analysis_sealed_summary(sealed_id))

    def compare(
        self, ids: Sequence[int | str], *, include: Sequence[Include] | None = None
    ) -> Response[CompareResponse]:
        """`POST /data/v1/analysis/compare`: summaries of up to 10 ids (`"sealed:1234"` for sealed)."""
        return self._client._request(_routes.analysis_compare(ids, include=include))

    def top_movers(
        self,
        game: str,
        *,
        period: Period | None = None,
        direction: Direction | None = None,
        edition_id: int | None = None,
        language: Language | None = None,
        limit: int | None = None,
        reliable: bool | None = None,
    ) -> Response[TopMovers]:
        """`GET /data/v1/analysis/top-movers`: largest price changes over 7, 30 or 90 days (`limit` 1-25)."""
        return self._client._request(
            _routes.analysis_top_movers(
                game,
                period=period,
                direction=direction,
                edition_id=edition_id,
                language=language,
                limit=limit,
                reliable=reliable,
            )
        )

    def top_priced(
        self,
        game: str,
        *,
        kind: Kind,
        language: Language | None = None,
        edition_id: int | None = None,
        product_type: str | None = None,
        limit: int | None = None,
    ) -> Response[TopPriced]:
        """`GET /data/v1/analysis/top-priced`: highest priced cards or sealed products (`limit` 1-25)."""
        return self._client._request(
            _routes.analysis_top_priced(
                game,
                kind=kind,
                language=language,
                edition_id=edition_id,
                product_type=product_type,
                limit=limit,
            )
        )

    def edition_overview(self, edition_id: int) -> Response[EditionOverview]:
        """`GET /data/v1/analysis/editions/{edition_id}/overview`."""
        return self._client._request(_routes.analysis_edition_overview(edition_id))


class AsyncGames(_AsyncResource):
    """Games and their rarities."""

    async def list(self) -> Response[GamesResponse]:
        """`GET /data/v1/games`: the 14 TCGs, their languages and source coverage. Free."""
        return await self._client._request(_routes.games_list())

    async def rarities(self, game: str) -> Response[GameRarities]:
        """`GET /data/v1/games/{game}/rarities`: canonical rarity codes of a game. Free."""
        return await self._client._request(_routes.games_rarities(game))


class AsyncEditions(_AsyncResource):
    """Editions (sets) of a game."""

    async def list(
        self,
        game: str,
        *,
        q: str | None = None,
        language: Language | None = None,
        cursor: str | None = None,
        page_size: int | None = None,
    ) -> Response[PageEditionSummary]:
        """`GET /data/v1/editions`: one page of editions (`page_size` 1-100, default 50)."""
        return await self._client._request(
            _routes.editions_list(game, q=q, language=language, cursor=cursor, page_size=page_size)
        )

    def iter_list(
        self,
        game: str,
        *,
        q: str | None = None,
        language: Language | None = None,
        page_size: int | None = None,
    ) -> AsyncIterator[EditionSummary]:
        """Iterate over every result of `list`, page after page (one billed request per page)."""
        return apaginate(self.list, game, q=q, language=language, page_size=page_size)


class AsyncCards(_AsyncResource):
    """Card catalogue, prices and history."""

    async def search(
        self,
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
    ) -> Response[PageCardSummary]:
        """`GET /data/v1/cards`: one page of cards (`page_size` 1-100, default 50).

        `cardmarket_product_id` and `tcgplayer_product_id` find the cards of a marketplace id (Growth+).
        """
        return await self._client._request(
            _routes.cards_search(
                game,
                q=q,
                edition_id=edition_id,
                language=language,
                rarity=rarity,
                cardmarket_product_id=cardmarket_product_id,
                tcgplayer_product_id=tcgplayer_product_id,
                cursor=cursor,
                page_size=page_size,
            )
        )

    async def get(self, card_id: int) -> Response[CardDetail]:
        """`GET /data/v1/cards/{card_id}`: card detail with marketplace ids."""
        return await self._client._request(_routes.cards_get(card_id))

    async def prices(
        self, card_id: int, *, include: str | Sequence[Include] | None = None
    ) -> Response[CardPrices]:
        """`GET /data/v1/cards/{card_id}/prices`. `include`: `graded`, `population` (+1 credit each)."""
        return await self._client._request(_routes.cards_prices(card_id, include=include))

    async def batch(
        self, ids: Sequence[int | str], *, include: Sequence[BatchInclude] | None = None
    ) -> Response[BatchResponse]:
        """`POST /data/v1/cards/batch`: prices of up to 100 ids; sealed ids are written `"sealed:1234"`.

        `include`: `graded`, `population`, `listings`, `valotcg_price` (+1 credit per item each).
        """
        return await self._client._request(_routes.cards_batch(ids, include=include))

    async def price_history(
        self,
        card_id: int,
        *,
        source: Source,
        variant: Variant | None = None,
        from_: date | str | None = None,
        to: date | str | None = None,
        market_language: Literal["fr"] | None = None,
        condition: Condition | None = None,
    ) -> Response[CardPriceHistory]:
        """`GET /data/v1/cards/{card_id}/price-history`. `from_` maps to the `from` query parameter."""
        return await self._client._request(
            _routes.cards_price_history(
                card_id,
                source=source,
                variant=variant,
                from_=from_,
                to=to,
                market_language=market_language,
                condition=condition,
            )
        )

    def iter_search(
        self,
        game: str,
        *,
        q: str | None = None,
        edition_id: int | None = None,
        language: Language | None = None,
        rarity: str | None = None,
        page_size: int | None = None,
    ) -> AsyncIterator[CardSummary]:
        """Iterate over every result of `search`, page after page (one billed request per page)."""
        return apaginate(
            self.search,
            game,
            q=q,
            edition_id=edition_id,
            language=language,
            rarity=rarity,
            page_size=page_size,
        )

    async def graded_history(
        self,
        card_id: int,
        *,
        grader: HistoryGrader,
        grade: float,
        label: Label | None = None,
        variant: Literal["default", "first_edition"] | None = None,
        from_: date | str | None = None,
        to: date | str | None = None,
    ) -> Response[GradedPriceHistory]:
        """`GET /data/v1/cards/{card_id}/graded-history`: daily sold prices of a grader and grade.

        3 credits, Starter plan and above. `from_` maps to `from`.
        """
        return await self._client._request(
            _routes.cards_graded_history(
                card_id, grader=grader, grade=grade, label=label, variant=variant, from_=from_, to=to
            )
        )

    async def listings(self, card_id: int) -> Response[CardListings]:
        """`GET /data/v1/cards/{card_id}/listings`: listing prices on eBay and Vinted (1 credit)."""
        return await self._client._request(_routes.cards_listings(card_id))

    async def sales(
        self,
        card_id: int,
        *,
        graded: bool | None = None,
        grader: Grader | None = None,
        grade: float | None = None,
        country: Country | None = None,
        days: int | None = None,
        cursor: str | None = None,
    ) -> Response[CardSales]:
        """`GET /data/v1/cards/{card_id}/sales`: a page of individual eBay sales (5 credits, Scale)."""
        return await self._client._request(
            _routes.cards_sales(
                card_id, graded=graded, grader=grader, grade=grade, country=country, days=days, cursor=cursor
            )
        )

    def iter_sales(
        self,
        card_id: int,
        *,
        graded: bool | None = None,
        grader: Grader | None = None,
        grade: float | None = None,
        country: Country | None = None,
        days: int | None = None,
    ) -> AsyncIterator[CardSale]:
        """Iterate over every sale of `sales`, page after page (5 credits per page)."""
        return apaginate(
            self.sales, card_id, graded=graded, grader=grader, grade=grade, country=country, days=days
        )

    async def resolve(
        self, items: Sequence[ResolveItem | dict[str, Any]], *, game: str | None = None
    ) -> Response[ResolveResponse]:
        """`POST /data/v1/cards/resolve`: up to 100 references to cards or sealed products (1 credit per 25).

        Each item carries `query` or the printed `name`, `number` and `set` (Starter plan and above), or
        `cardmarket_product_id` or `tcgplayer_product_id` (Growth plan and above), and optionally `type`
        (`card`, `sealed`, `any`), `game`, `language`, `variant` and `row_key`, echoed back.
        """
        return await self._client._request(_routes.cards_resolve(items, game=game))

    async def changes(
        self,
        game: str,
        *,
        updated_after: datetime | str,
        cursor: str | None = None,
        page_size: int | None = None,
    ) -> Response[CardChanges]:
        """`GET /data/v1/cards/changes`: cards priced anew since `updated_after` (1 credit per card, Scale).

        Pass the `as_of` of your previous synchronisation as `updated_after`.
        """
        return await self._client._request(
            _routes.cards_changes(game, updated_after=updated_after, cursor=cursor, page_size=page_size)
        )

    def iter_changes(
        self, game: str, *, updated_after: datetime | str, page_size: int | None = None
    ) -> AsyncIterator[CardChange]:
        """Iterate over every changed card of `changes`; removals are on each page's `removed`."""
        return apaginate(self.changes, game, updated_after=updated_after, page_size=page_size)


class AsyncSealed(_AsyncResource):
    """Sealed products, prices and history."""

    async def search(
        self,
        game: str,
        *,
        q: str | None = None,
        edition_id: int | None = None,
        product_type: str | None = None,
        language: Language | None = None,
        cursor: str | None = None,
        page_size: int | None = None,
    ) -> Response[PageSealedSummary]:
        """`GET /data/v1/sealed`: one page of sealed products (`page_size` 1-100, default 50)."""
        return await self._client._request(
            _routes.sealed_search(
                game,
                q=q,
                edition_id=edition_id,
                product_type=product_type,
                language=language,
                cursor=cursor,
                page_size=page_size,
            )
        )

    async def get(self, sealed_id: int) -> Response[SealedDetail]:
        """`GET /data/v1/sealed/{sealed_id}`: sealed product detail."""
        return await self._client._request(_routes.sealed_get(sealed_id))

    async def prices(self, sealed_id: int) -> Response[SealedPrices]:
        """`GET /data/v1/sealed/{sealed_id}/prices`."""
        return await self._client._request(_routes.sealed_prices(sealed_id))

    async def price_history(
        self,
        sealed_id: int,
        *,
        source: Source,
        from_: date | str | None = None,
        to: date | str | None = None,
    ) -> Response[SealedPriceHistory]:
        """`GET /data/v1/sealed/{sealed_id}/price-history`. `from_` maps to `from`."""
        return await self._client._request(
            _routes.sealed_price_history(sealed_id, source=source, from_=from_, to=to)
        )

    def iter_search(
        self,
        game: str,
        *,
        q: str | None = None,
        edition_id: int | None = None,
        product_type: str | None = None,
        language: Language | None = None,
        page_size: int | None = None,
    ) -> AsyncIterator[SealedSummary]:
        """Iterate over every result of `search`, page after page (one billed request per page)."""
        return apaginate(
            self.search,
            game,
            q=q,
            edition_id=edition_id,
            product_type=product_type,
            language=language,
            page_size=page_size,
        )

    async def changes(
        self,
        game: str,
        *,
        updated_after: datetime | str,
        cursor: str | None = None,
        page_size: int | None = None,
    ) -> Response[SealedChanges]:
        """`GET /data/v1/sealed/changes`: products priced anew since `updated_after` (1 credit each, Scale).

        Pass the `as_of` of your previous synchronisation as `updated_after`.
        """
        return await self._client._request(
            _routes.sealed_changes(game, updated_after=updated_after, cursor=cursor, page_size=page_size)
        )

    def iter_changes(
        self, game: str, *, updated_after: datetime | str, page_size: int | None = None
    ) -> AsyncIterator[SealedChange]:
        """Iterate over every changed product of `changes`; removals are on each page's `removed`."""
        return apaginate(self.changes, game, updated_after=updated_after, page_size=page_size)


class AsyncAnalysis(_AsyncResource):
    """Identification and price analysis."""

    async def identify(
        self, q: str, *, game: str | None = None, language: Language | None = None
    ) -> Response[IdentifyResponse]:
        """`GET /data/v1/analysis/identify`: up to 5 cards matching free text such as `"charizard 4/102"`."""
        return await self._client._request(_routes.analysis_identify(q, game=game, language=language))

    async def card_summary(
        self, card_id: int, *, include: str | Sequence[Include] | None = None
    ) -> Response[PriceSummary]:
        """`GET /data/v1/analysis/cards/{card_id}/summary`: ValoTCG price per variant, changes, quotes."""
        return await self._client._request(_routes.analysis_card_summary(card_id, include=include))

    async def sealed_summary(self, sealed_id: int) -> Response[PriceSummary]:
        """`GET /data/v1/analysis/sealed/{sealed_id}/summary`."""
        return await self._client._request(_routes.analysis_sealed_summary(sealed_id))

    async def compare(
        self, ids: Sequence[int | str], *, include: Sequence[Include] | None = None
    ) -> Response[CompareResponse]:
        """`POST /data/v1/analysis/compare`: summaries of up to 10 ids (`"sealed:1234"` for sealed)."""
        return await self._client._request(_routes.analysis_compare(ids, include=include))

    async def top_movers(
        self,
        game: str,
        *,
        period: Period | None = None,
        direction: Direction | None = None,
        edition_id: int | None = None,
        language: Language | None = None,
        limit: int | None = None,
        reliable: bool | None = None,
    ) -> Response[TopMovers]:
        """`GET /data/v1/analysis/top-movers`: largest price changes over 7, 30 or 90 days (`limit` 1-25)."""
        return await self._client._request(
            _routes.analysis_top_movers(
                game,
                period=period,
                direction=direction,
                edition_id=edition_id,
                language=language,
                limit=limit,
                reliable=reliable,
            )
        )

    async def top_priced(
        self,
        game: str,
        *,
        kind: Kind,
        language: Language | None = None,
        edition_id: int | None = None,
        product_type: str | None = None,
        limit: int | None = None,
    ) -> Response[TopPriced]:
        """`GET /data/v1/analysis/top-priced`: highest priced cards or sealed products (`limit` 1-25)."""
        return await self._client._request(
            _routes.analysis_top_priced(
                game,
                kind=kind,
                language=language,
                edition_id=edition_id,
                product_type=product_type,
                limit=limit,
            )
        )

    async def edition_overview(self, edition_id: int) -> Response[EditionOverview]:
        """`GET /data/v1/analysis/editions/{edition_id}/overview`."""
        return await self._client._request(_routes.analysis_edition_overview(edition_id))
