"""Resource groups. Each method maps to one OpenAPI operation; see `_routes.py` for the parameters."""

from __future__ import annotations

from collections.abc import AsyncIterator, Iterator, Sequence
from datetime import date
from typing import TYPE_CHECKING, Literal

from . import _routes
from ._pagination import apaginate, paginate
from ._response import Response
from .models import (
    BatchResponse,
    CardDetail,
    CardPriceHistory,
    CardPrices,
    CardSummary,
    CompareResponse,
    EditionOverview,
    EditionSummary,
    GameRarities,
    GamesResponse,
    IdentifyResponse,
    PageCardSummary,
    PageEditionSummary,
    PageSealedSummary,
    PriceSummary,
    SealedDetail,
    SealedPriceHistory,
    SealedPrices,
    SealedSummary,
    TopMovers,
    TopPriced,
)
from .types import Condition, Direction, Include, Kind, Language, Period, Source, Variant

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
        cursor: str | None = None,
        page_size: int | None = None,
    ) -> Response[PageCardSummary]:
        """`GET /data/v1/cards`: one page of cards (`page_size` 1-100, default 50)."""
        return self._client._request(
            _routes.cards_search(
                game,
                q=q,
                edition_id=edition_id,
                language=language,
                rarity=rarity,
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
        self, ids: Sequence[int | str], *, include: Sequence[Include] | None = None
    ) -> Response[BatchResponse]:
        """`POST /data/v1/cards/batch`: prices of up to 100 ids; sealed ids are written `"sealed:1234"`."""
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
        """`GET /data/v1/analysis/cards/{card_id}/summary`: recommended price, changes and coverage."""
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
        cursor: str | None = None,
        page_size: int | None = None,
    ) -> Response[PageCardSummary]:
        """`GET /data/v1/cards`: one page of cards (`page_size` 1-100, default 50)."""
        return await self._client._request(
            _routes.cards_search(
                game,
                q=q,
                edition_id=edition_id,
                language=language,
                rarity=rarity,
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
        self, ids: Sequence[int | str], *, include: Sequence[Include] | None = None
    ) -> Response[BatchResponse]:
        """`POST /data/v1/cards/batch`: prices of up to 100 ids; sealed ids are written `"sealed:1234"`."""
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
        """`GET /data/v1/analysis/cards/{card_id}/summary`: recommended price, changes and coverage."""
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
