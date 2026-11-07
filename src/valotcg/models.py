"""Pydantic models generated from openapi.json by scripts/regenerate.py. Do not edit by hand."""

from __future__ import annotations

from datetime import date as date_aliased
from typing import Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field


class BatchRequest(BaseModel):
    ids: list[int | str] = Field(
        ...,
        description="Up to 100 card ids, or sealed product ids prefixed with `sealed:` (e.g. `sealed:1234`).",
        max_length=100,
        min_length=1,
        title="Ids",
    )
    include: list[Literal["graded", "population"]] | None = Field(
        None, description="Extra blocks, billed per card.", title="Include"
    )


class CompareRequest(BaseModel):
    ids: list[int | str] = Field(
        ...,
        description="Up to 10 card ids, or sealed product ids prefixed with `sealed:` (e.g. `sealed:1234`).",
        max_length=10,
        min_length=1,
        title="Ids",
    )
    include: list[Literal["graded", "population"]] | None = Field(
        None, description="Extra card blocks, billed per card.", title="Include"
    )


class ConditionPrice(BaseModel):
    condition: Literal["NM", "EX", "GD", "LP", "PL", "PO"] | str = Field(..., title="Condition")
    amount: float = Field(
        ..., description="Cheapest French-language offer in this condition, in EUR.", title="Amount"
    )


class DailyUsage(BaseModel):
    date: date_aliased = Field(..., title="Date")
    credits: int = Field(..., description="Credits billed that day (UTC).", title="Credits")
    requests: int = Field(..., description="Metered requests, errors included.", title="Requests")
    errors: int = Field(..., description="Responses with a status of 400 or more.", title="Errors")


class EditionRef(BaseModel):
    id: int = Field(..., description="Edition id, usable as `edition_id` filter.", title="Id")
    name: str = Field(..., title="Name")
    code: str | None = Field(None, description="Publisher set code, e.g. `SV06`, `OP-01`.", title="Code")
    release_date: date_aliased | None = Field(None, title="Release Date")


class EditionSummary(BaseModel):
    edition_id: int = Field(
        ...,
        description="Edition id, usable as `edition_id` filter on cards and sealed products.",
        title="Edition Id",
    )
    game: str = Field(..., title="Game")
    name: str = Field(..., title="Name")
    code: str | None = Field(None, description="Publisher set code, e.g. `SV06`, `OP-01`.", title="Code")
    language: Literal["fr", "en", "ja", "zh", "de", "es", "it", "pt"] | str = Field(..., title="Language")
    series: str | None = Field(None, description="Series or block of the edition.", title="Series")
    release_date: date_aliased | None = Field(None, title="Release Date")
    card_count: int = Field(
        ..., description="Cards of this edition available through the API.", title="Card Count"
    )
    logo_url: str | None = Field(None, title="Logo Url")
    symbol_url: str | None = Field(None, title="Symbol Url")


class ErrorDetail(BaseModel):
    model_config = ConfigDict(
        extra="allow",
    )
    code: str = Field(
        ...,
        description="Stable snake_case error code, e.g. `card_not_found`, `quota_exceeded`.",
        title="Code",
    )
    message: str = Field(..., description="Human readable explanation.", title="Message")
    request_id: str = Field(
        ...,
        description="Identifier of the request, also returned in the `X-Request-Id` header.",
        title="Request Id",
    )
    docs_url: str = Field(..., description="Documentation of this error code.", title="Docs Url")


class ErrorResponse(BaseModel):
    error: ErrorDetail


class GradedQuote(BaseModel):
    grader: Literal["psa", "pca", "ccc", "collect_aura", "bgs", "cgc"] | str = Field(
        ..., description="Grading company of the sold copies; never mixed with another.", title="Grader"
    )
    grade: Literal[9, 10] | str = Field(
        ..., description="Exact numeric grade; CCC 10 excludes the Gold and Black labels.", title="Grade"
    )
    window_days: Literal[30, 90, 365] | str = Field(
        ...,
        description="Sales window: 30 days from 4 sales, else 90 days; 365 for the last known value.",
        title="Window Days",
    )
    amount: float | None = Field(
        ...,
        description="Sold price in EUR, weighted by volume and recency; `null` unless `status` is `available`.",
        title="Amount",
    )
    sales_count: int = Field(..., description="Sales behind the quote, in the window.", title="Sales Count")
    status: Literal["available", "stale", "insufficient_sample", "missing"] | str = Field(
        ...,
        description="`insufficient_sample`: fewer than 3 sales in the window. `stale`: no sale in the last 90 days.",
        title="Status",
    )


class HistoryPoint(BaseModel):
    date: date_aliased = Field(..., title="Date")
    amount: float = Field(..., title="Amount")
    currency: Literal["EUR", "USD"] | str = Field(..., title="Currency")
    metric: Literal["trend", "low", "market", "sold_median_raw"] | str = Field(..., title="Metric")
    sales_count: int | None = Field(None, description="eBay only: sales that day.", title="Sales Count")
    condition: Literal["NM", "EX", "GD", "LP", "PL", "PO"] | str | None = Field(
        None,
        description="French Cardmarket listings only: condition of the offer kept that day (best available, NM first, unless the `condition` filter is set).",
        title="Condition",
    )


class OtherLanguage(BaseModel):
    card_id: int = Field(
        ...,
        description="Card id of this version; `POST /data/v1/cards/batch` returns its sheet and prices.",
        title="Card Id",
    )
    language: Literal["fr", "en", "ja", "zh", "de", "es", "it", "pt"] | str = Field(
        ..., description="Language of this version.", title="Language"
    )


class Overage(BaseModel):
    enabled: bool | None = Field(
        False, description="Paid overage is not available during the beta.", title="Enabled"
    )


class PageEditionSummary(BaseModel):
    items: list[EditionSummary] = Field(..., title="Items")
    next_cursor: str | None = Field(
        None, description="Opaque cursor for the next page; `null` on the last page.", title="Next Cursor"
    )


class PopulationReport(BaseModel):
    grader: Literal["psa", "pca", "ccc"] | str = Field(..., title="Grader")
    label: str | None = Field(
        None, description="Print specificity, e.g. `1st Edition`, `Holo`.", title="Label"
    )
    grades: dict[str, int] = Field(
        ..., description='Graded copies per grade, e.g. `{"10": 312, "9.5": 40}`.', title="Grades"
    )
    total: int = Field(..., title="Total")
    observed_at: AwareDatetime = Field(
        ..., description="When the grader report was read.", title="Observed At"
    )


class PriceChange(BaseModel):
    period_days: Literal[7, 30, 90] | str = Field(..., title="Period Days")
    change_pct: float | None = Field(
        ..., description="Price change over the period in %; `null` without enough data.", title="Change Pct"
    )
    source: Literal["cardmarket", "us_market", "ebay"] | str | None = Field(
        ...,
        description="Single source of the change: eBay when 4 sales at least in the period, else the US market, else Cardmarket (as the ValoTCG Trending).",
        title="Source",
    )


class PriceQuote(BaseModel):
    source: Literal["cardmarket", "us_market", "ebay"] | str = Field(..., title="Source")
    metric: Literal["trend", "low", "market", "sold_median_raw"] | str = Field(
        ...,
        description="`trend` and `low` (Cardmarket), `market` (US market, USD), `sold_median_raw` (eBay sold, ungraded).",
        title="Metric",
    )
    amount: float | None = Field(
        ..., description="Price in `currency`; `null` whenever `status` is not `available`.", title="Amount"
    )
    currency: Literal["EUR", "USD"] | str = Field(
        ..., description="Native currency of the source; never converted.", title="Currency"
    )
    variant: Literal["default", "foil"] | str = Field(..., title="Variant")
    card_language: Literal["fr", "en", "ja", "zh", "de", "es", "it", "pt"] | str = Field(
        ..., title="Card Language"
    )
    market_language: Literal["global", "fr", "en", "ja", "zh", "de", "es", "it", "pt"] | str = Field(
        ...,
        description="Language of the listings behind the price: `global` for Cardmarket prices across all languages, `fr` for French Cardmarket listings, `en` for the US market, the language of the card for eBay sales.",
        title="Market Language",
    )
    observed_at: date_aliased | None = Field(
        ..., description="Date the source observed this price (not the recompute date).", title="Observed At"
    )
    computed_at: AwareDatetime | None = Field(
        ..., description="When Valo.Data last recomputed the snapshot.", title="Computed At"
    )
    status: Literal["available", "stale", "insufficient_sample", "missing"] | str = Field(
        ...,
        description="`stale`: Cardmarket/US market observation older than 48 h (35 days for French Cardmarket listings, collected weekly at best). `insufficient_sample`: fewer than 3 eBay sales in the window. `missing`: no observation.",
        title="Status",
    )
    reason: str | None = Field(
        None, description="Machine readable cause when not `available`.", title="Reason"
    )
    window_days: int | None = Field(None, description="eBay only: sales window in days.", title="Window Days")
    sales_count: int | None = Field(None, description="eBay only: sales in the window.", title="Sales Count")
    collection: Literal["best_effort"] | str | None = Field(
        None, description="eBay only: sales are collected on a best effort basis.", title="Collection"
    )
    last_collected_at: date_aliased | None = Field(
        None, description="eBay only: latest sale day collected.", title="Last Collected At"
    )
    condition: Literal["NM", "EX", "GD", "LP", "PL", "PO"] | str | None = Field(
        None,
        description="French Cardmarket listings only: condition of the offer behind `amount`.",
        title="Condition",
    )
    conditions: list[ConditionPrice] | None = Field(
        None,
        description="French Cardmarket listings only: cheapest offer per condition in the same scrape, best condition first; `null` whenever `amount` is `null`.",
        title="Conditions",
    )


class RarityInfo(BaseModel):
    code: str = Field(
        ...,
        description="Canonical rarity code, the `rarity_code` of cards and a value of the `rarity` filter.",
        title="Code",
    )
    name_en: str = Field(..., description="English name of the rarity.", title="Name En")
    name_fr: str = Field(..., description="French name of the rarity.", title="Name Fr")
    rank: int = Field(..., description="Sort order within the game: lower is more common.", title="Rank")
    languages: list[Literal["fr", "en", "ja", "zh", "de", "es", "it", "pt"] | str] = Field(
        ...,
        description="Card languages carrying this code; empty when no card has it yet.",
        title="Languages",
    )
    card_count: int = Field(
        ..., description="Cards of the game carrying this code, all languages.", title="Card Count"
    )


class RecommendedPrice(BaseModel):
    amount: float | None = Field(
        ...,
        description="The price the ValoTCG app displays, in EUR; `null` when no source qualifies.",
        title="Amount",
    )
    currency: Literal["EUR"] | str = Field("EUR", title="Currency")
    source: Literal["ebay_30d", "ebay_3m", "cardmarket", "us_market"] | str | None = Field(
        ...,
        description="`ebay_30d` / `ebay_3m`: median of eBay sales (4 sales at least; 2 for sealed products), `cardmarket`: French offer, then trend, then low, `us_market`: US market price converted to EUR.",
        title="Source",
    )
    observed_at: date_aliased | None = Field(
        ..., description="Date the retained source observed this price.", title="Observed At"
    )
    window_days: int | None = Field(None, description="eBay only: sales window in days.", title="Window Days")
    sales_count: int | None = Field(None, description="eBay only: sales in the window.", title="Sales Count")
    confidence: Literal["high", "medium", "low"] | str | None = Field(
        None,
        description="Reliability level of this price in the ValoTCG app: sample size, freshness and agreement between sources.",
        title="Confidence",
    )
    fx_rate: float | None = Field(
        None, description="US market only: USD→EUR rate applied (ECB).", title="Fx Rate"
    )
    fx_rate_date: date_aliased | None = Field(
        None, description="US market only: day of that rate.", title="Fx Rate Date"
    )


class RetailPrice(BaseModel):
    amount: float = Field(..., description="Launch retail price, in `currency`.", title="Amount")
    currency: Literal["EUR", "USD", "JPY"] | str = Field(
        ...,
        description="Currency of the product's own market (EUR for French, USD for English, JPY for Japanese), never converted.",
        title="Currency",
    )
    source: Literal["estimated", "verified"] | str = Field(
        ...,
        description="`estimated` from the product type, name and release period; `verified` checked product by product.",
        title="Source",
    )


class SealedDetail(BaseModel):
    sealed_id: int = Field(
        ..., description="Stable Valo.Data sealed product id (`sealed:{id}` in batches).", title="Sealed Id"
    )
    game: str = Field(..., title="Game")
    name: str = Field(..., title="Name")
    product_type: str | None = Field(
        None, description="e.g. booster, display, etb, starter_deck.", title="Product Type"
    )
    language: Literal["fr", "en", "ja", "zh", "de", "es", "it", "pt"] | str = Field(..., title="Language")
    edition: EditionRef | None = None
    release_date: date_aliased | None = Field(None, title="Release Date")
    msrp: RetailPrice | None = Field(
        None, description="Launch retail price (MSRP) on the product's market; `null` when unknown."
    )
    image_url: str | None = Field(None, title="Image Url")
    slug: str = Field(..., description="Slug of the product's page on valotcg.com.", title="Slug")
    cardmarket_product_id: int | None = Field(
        None,
        description="Cardmarket idProduct; `null` on Sandbox and Starter.",
        title="Cardmarket Product Id",
    )
    tcgplayer_product_id: int | None = Field(
        None, description="US market product id; `null` on Sandbox and Starter.", title="US market product id"
    )
    boosters: int | None = Field(None, description="Boosters contained, when known.", title="Boosters")
    cardmarket_url: str | None = Field(
        None, description="Cardmarket product page; `null` on Sandbox and Starter.", title="Cardmarket Url"
    )
    tcgplayer_url: str | None = Field(
        None, description="US market product page; `null` on Sandbox and Starter.", title="US market URL"
    )


class SealedPriceHistory(BaseModel):
    source: Literal["cardmarket", "us_market", "ebay"] | str = Field(..., title="Source")
    variant: Literal["default", "foil"] | str = Field(..., title="Variant")
    market_language: Literal["global", "fr", "en", "ja", "zh", "de", "es", "it", "pt"] | str = Field(
        ...,
        description="Language of the listings behind the curve, as on current prices: `global` for Cardmarket across all languages, `fr` for French Cardmarket listings (cheapest offer, collected weekly at best), `en` for the US market, the language of the card or sealed product for eBay sales.",
        title="Market Language",
    )
    from_: date_aliased = Field(..., alias="from", title="From")
    to: date_aliased = Field(..., title="To")
    points: list[HistoryPoint] = Field(
        ..., description="One point per observed day; gaps are not interpolated.", title="Points"
    )
    sealed_id: int = Field(..., title="Sealed Id")


class SealedPrices(BaseModel):
    sealed_id: int = Field(..., title="Sealed Id")
    prices: list[PriceQuote] = Field(..., title="Prices")


class SealedSummary(BaseModel):
    sealed_id: int = Field(
        ..., description="Stable Valo.Data sealed product id (`sealed:{id}` in batches).", title="Sealed Id"
    )
    game: str = Field(..., title="Game")
    name: str = Field(..., title="Name")
    product_type: str | None = Field(
        None, description="e.g. booster, display, etb, starter_deck.", title="Product Type"
    )
    language: Literal["fr", "en", "ja", "zh", "de", "es", "it", "pt"] | str = Field(..., title="Language")
    edition: EditionRef | None = None
    release_date: date_aliased | None = Field(None, title="Release Date")
    msrp: RetailPrice | None = Field(
        None, description="Launch retail price (MSRP) on the product's market; `null` when unknown."
    )
    image_url: str | None = Field(None, title="Image Url")
    slug: str = Field(..., description="Slug of the product's page on valotcg.com.", title="Slug")
    cardmarket_product_id: int | None = Field(
        None,
        description="Cardmarket idProduct; `null` on Sandbox and Starter.",
        title="Cardmarket Product Id",
    )
    tcgplayer_product_id: int | None = Field(
        None, description="US market product id; `null` on Sandbox and Starter.", title="US market product id"
    )


class UsageResponse(BaseModel):
    product: Literal["data", "vision", "ia"] | str = Field(
        ..., description="`data` (credits), `vision` (scans) or `ia` (questions).", title="Product"
    )
    plan_id: str = Field(..., title="Plan Id")
    status: str = Field(..., description="Subscription status.", title="Status")
    period_start: date_aliased = Field(
        ...,
        description="Start of the current monthly credit window (trial: its start).",
        title="Period Start",
    )
    period_end: date_aliased | None = Field(
        ...,
        description="End (exclusive) of the current monthly credit window; `null` for the trial.",
        title="Period End",
    )
    resets_at: AwareDatetime | None = Field(
        ..., description="When the credits renew; `null` for the trial (never).", title="Resets At"
    )
    credits_included: int = Field(..., title="Credits Included")
    credits_used: int = Field(..., title="Credits Used")
    credits_remaining: int = Field(..., title="Credits Remaining")
    rate_limit_per_minute: int = Field(..., title="Rate Limit Per Minute")
    overage: Overage | None = None
    daily: list[DailyUsage] = Field(
        ..., description="Last 30 days (UTC), oldest first, days without traffic at 0.", title="Daily"
    )


class SchemasAnalysisSourceCoverage(BaseModel):
    cardmarket: int = Field(
        ..., description="Cards with a Cardmarket price (French offer, trend or low).", title="Cardmarket"
    )
    us_market: int = Field(..., description="Cards with a US market price.", title="Us Market")
    ebay: int = Field(
        ..., description="Cards with enough eBay sales (4 in 30 or 90 days) for an eBay price.", title="Ebay"
    )


class SchemasGamesSourceCoverage(BaseModel):
    status: Literal["available", "stale", "missing"] | str = Field(
        ...,
        description="`available`: values observed within 2 days (Cardmarket, US market), 7 days (eBay, Graded Card Center completed sales) or 8 days (PSA/PCA/CCC population reads). `stale`: values exist but are older. `missing`: no value.",
        title="Status",
    )
    refs_total: int = Field(
        ..., description="Cards (or sealed products for `sealed_*` sources) of the game.", title="Refs Total"
    )
    refs_with_value: int = Field(
        ..., description="References carrying a value for this source.", title="Refs With Value"
    )
    latest_observed_at: AwareDatetime | None = Field(
        None, description="Most recent observation day.", title="Latest Observed At"
    )


class CardDetail(BaseModel):
    card_id: int = Field(..., description="Stable Valo.Data card id.", title="Card Id")
    game: str = Field(
        ..., description="Game slug, e.g. `pokemon`, `onepiece`, `star_wars_unlimited`.", title="Game"
    )
    name: str = Field(..., description="Printed name in the card language.", title="Name")
    name_en: str | None = Field(
        None, description="English name when known; `name` on an English card.", title="Name En"
    )
    number: str = Field(
        ..., description="Collector number as printed, e.g. `001/102`, `OP01-012`.", title="Number"
    )
    rarity: str | None = Field(
        None,
        description="Rarity label as printed on the card or as given by the source, in the card language, e.g. `Illustration spéciale rare`, `SuperRare`.",
        title="Rarity",
    )
    rarity_code: str | None = Field(
        None,
        description="Canonical rarity code, shared by every language of one rarity system, e.g. `special_illustration_rare`. Japanese and Chinese Pokémon prints follow their own system (`sar`, `ur`). `null` when the rarity is unknown. Codes of a game: `GET /data/v1/games/{game}/rarities`.",
        title="Rarity Code",
    )
    language: Literal["fr", "en", "ja", "zh", "de", "es", "it", "pt"] | str = Field(
        ..., description="Language of the printed card.", title="Language"
    )
    edition: EditionRef
    image_url: str | None = Field(None, title="Image Url")
    variants: list[Literal["default", "foil"] | str] = Field(
        ...,
        description="Price variants tracked for this card: `default` (main printing) and, for games pricing foils separately, `foil`.",
        title="Variants",
    )
    cardmarket_product_id: int | None = Field(
        None,
        description="Cardmarket idProduct; `null` on Sandbox and Starter.",
        title="Cardmarket Product Id",
    )
    tcgplayer_product_id: int | None = Field(
        None, description="US market product id; `null` on Sandbox and Starter.", title="US market product id"
    )
    series: str | None = Field(None, description="Series or block of the edition.", title="Series")
    illustrator: str | None = Field(None, title="Illustrator")
    card_type: str | None = Field(None, title="Card Type")
    cardmarket_url: str | None = Field(
        None, description="Cardmarket product page; `null` on Sandbox and Starter.", title="Cardmarket Url"
    )
    tcgplayer_url: str | None = Field(
        None, description="US market product page; `null` on Sandbox and Starter.", title="US market URL"
    )
    other_languages: list[OtherLanguage] | None = Field(
        None,
        description="The same card in other languages, sorted by language then id. One language can appear several times when the same artwork was printed in several sets: compare `edition` and `number` through the batch route. `[]` when no other version is known; `null` on Sandbox and Starter.",
        title="Other Languages",
    )


class CardPriceHistory(BaseModel):
    source: Literal["cardmarket", "us_market", "ebay"] | str = Field(..., title="Source")
    variant: Literal["default", "foil"] | str = Field(..., title="Variant")
    market_language: Literal["global", "fr", "en", "ja", "zh", "de", "es", "it", "pt"] | str = Field(
        ...,
        description="Language of the listings behind the curve, as on current prices: `global` for Cardmarket across all languages, `fr` for French Cardmarket listings (cheapest offer, collected weekly at best), `en` for the US market, the language of the card or sealed product for eBay sales.",
        title="Market Language",
    )
    from_: date_aliased = Field(..., alias="from", title="From")
    to: date_aliased = Field(..., title="To")
    points: list[HistoryPoint] = Field(
        ..., description="One point per observed day; gaps are not interpolated.", title="Points"
    )
    card_id: int = Field(..., title="Card Id")


class CardSummary(BaseModel):
    card_id: int = Field(..., description="Stable Valo.Data card id.", title="Card Id")
    game: str = Field(
        ..., description="Game slug, e.g. `pokemon`, `onepiece`, `star_wars_unlimited`.", title="Game"
    )
    name: str = Field(..., description="Printed name in the card language.", title="Name")
    name_en: str | None = Field(
        None, description="English name when known; `name` on an English card.", title="Name En"
    )
    number: str = Field(
        ..., description="Collector number as printed, e.g. `001/102`, `OP01-012`.", title="Number"
    )
    rarity: str | None = Field(
        None,
        description="Rarity label as printed on the card or as given by the source, in the card language, e.g. `Illustration spéciale rare`, `SuperRare`.",
        title="Rarity",
    )
    rarity_code: str | None = Field(
        None,
        description="Canonical rarity code, shared by every language of one rarity system, e.g. `special_illustration_rare`. Japanese and Chinese Pokémon prints follow their own system (`sar`, `ur`). `null` when the rarity is unknown. Codes of a game: `GET /data/v1/games/{game}/rarities`.",
        title="Rarity Code",
    )
    language: Literal["fr", "en", "ja", "zh", "de", "es", "it", "pt"] | str = Field(
        ..., description="Language of the printed card.", title="Language"
    )
    edition: EditionRef
    image_url: str | None = Field(None, title="Image Url")
    variants: list[Literal["default", "foil"] | str] = Field(
        ...,
        description="Price variants tracked for this card: `default` (main printing) and, for games pricing foils separately, `foil`.",
        title="Variants",
    )
    cardmarket_product_id: int | None = Field(
        None,
        description="Cardmarket idProduct; `null` on Sandbox and Starter.",
        title="Cardmarket Product Id",
    )
    tcgplayer_product_id: int | None = Field(
        None, description="US market product id; `null` on Sandbox and Starter.", title="US market product id"
    )


class GameInfo(BaseModel):
    slug: str = Field(..., description="Game slug used by every `game` parameter.", title="Slug")
    name: str = Field(..., title="Name")
    languages: list[Literal["fr", "en", "ja", "zh", "de", "es", "it", "pt"] | str] = Field(
        ..., description="Card languages available for this game.", title="Languages"
    )
    coverage: dict[str, SchemasGamesSourceCoverage] = Field(
        ...,
        description="Per source coverage: cardmarket, us_market, ebay_raw, ebay_graded, gcc (Graded Card Center completed sales, last 90 days), psa_population, pca_population, ccc_population, sealed_cardmarket, sealed_us_market (US market price), sealed_ebay, sealed_gcc (Graded Card Center completed sales, last 90 days), any_price (cards with a current Cardmarket, US market or 30-day eBay price).",
        title="Coverage",
    )
    editions: int = Field(
        ..., description="Editions of the game in the catalogue, every language.", title="Editions"
    )
    vision: Literal["available", "unavailable"] | str = Field(
        ...,
        description="Valo.Vision status: `available` once at least one language of the game is open to `POST /vision/v1/scans`. Recognition opens per game/language pair after its qualification; the other pairs answer 403 `vision_not_available`.",
        title="Vision",
    )
    vision_languages: list[Literal["fr", "en", "ja", "zh", "de", "es", "it", "pt"] | str] = Field(
        ...,
        description='Languages open to Valo.Vision for this game (public codes, e.g. `["fr"]`); empty when `vision` is `unavailable`. Any other language of the game answers 403 `vision_not_available` on `POST /vision/v1/scans`.',
        title="Vision Languages",
    )


class GameRarities(BaseModel):
    game: str = Field(..., description="Game slug.", title="Game")
    rarities: list[RarityInfo] = Field(
        ..., description="Every rarity code of the game, by `rank` then `code`.", title="Rarities"
    )


class GamesResponse(BaseModel):
    items: list[GameInfo] = Field(..., title="Items")


class GradedPrices(BaseModel):
    currency: Literal["EUR"] | str = Field("EUR", title="Currency")
    collection: Literal["best_effort"] | str = Field("best_effort", title="Collection")
    quotes: list[GradedQuote] = Field(
        ..., description="One quote per company and grade with sales; empty without any.", title="Quotes"
    )


class IdentifyCandidate(BaseModel):
    card: CardSummary
    score: float = Field(
        ...,
        description="0 to 1: number 0.4, name similarity 0.3, edition 0.15, language 0.1, variant 0.05.",
        title="Score",
    )
    matched_on: list[Literal["number", "name", "edition", "language", "variant"] | str] = Field(
        ..., description="Signals of the query the card matched.", title="Matched On"
    )


class IdentifyResponse(BaseModel):
    query: str = Field(..., title="Query")
    candidates: list[IdentifyCandidate] = Field(
        ..., description="Up to 5 cards, best first; empty when nothing matches.", title="Candidates"
    )


class Mover(BaseModel):
    card: CardSummary
    recommended: RecommendedPrice
    change_pct: float = Field(..., title="Change Pct")
    change_source: Literal["cardmarket", "us_market", "ebay"] | str = Field(..., title="Change Source")


class PageCardSummary(BaseModel):
    items: list[CardSummary] = Field(..., title="Items")
    next_cursor: str | None = Field(
        None, description="Opaque cursor for the next page; `null` on the last page.", title="Next Cursor"
    )


class PageSealedSummary(BaseModel):
    items: list[SealedSummary] = Field(..., title="Items")
    next_cursor: str | None = Field(
        None, description="Opaque cursor for the next page; `null` on the last page.", title="Next Cursor"
    )


class PriceSummary(BaseModel):
    type: Literal["card", "sealed"] | str = Field(..., title="Type")
    card: CardSummary | None = None
    sealed: SealedSummary | None = None
    recommended: RecommendedPrice
    reliability: Literal["ok", "stale", "insufficient_sample"] | str = Field(
        ...,
        description="`insufficient_sample`: no source qualifies for a recommended price. `stale`: the retained Cardmarket or US market observation is older than 48 h (35 days for French Cardmarket offers).",
        title="Reliability",
    )
    changes: list[PriceChange] = Field(..., description="Changes over 7, 30 and 90 days.", title="Changes")
    prices: list[PriceQuote] = Field(
        ..., description="Every source in its native currency, as on /prices.", title="Prices"
    )
    graded: GradedPrices | None = Field(None, description="Cards, with `include=graded`.")
    population: list[PopulationReport] | None = Field(
        None, description="Cards, with `include=population`.", title="Population"
    )


class PricedCard(BaseModel):
    card: CardSummary
    recommended: RecommendedPrice


class PricedSealed(BaseModel):
    sealed: SealedSummary
    recommended: RecommendedPrice


class TopMovers(BaseModel):
    game: str = Field(..., title="Game")
    edition_id: int | None = Field(None, title="Edition Id")
    language: Literal["fr", "en", "ja", "zh", "de", "es", "it", "pt"] | str | None = Field(
        None, title="Language"
    )
    period_days: Literal[7, 30, 90] | str = Field(..., title="Period Days")
    direction: Literal["up", "down"] | str = Field(..., title="Direction")
    reliable: bool | None = Field(
        False,
        description="`true`: only the moves the recommended price backs (`reliable` parameter).",
        title="Reliable",
    )
    items: list[Mover] = Field(
        ...,
        description="Cards of 10 EUR and more, largest change first (Pokémon Base sets aside).",
        title="Items",
    )


class TopPriced(BaseModel):
    game: str = Field(..., title="Game")
    kind: Literal["card", "sealed"] | str = Field(..., title="Kind")
    language: Literal["fr", "en", "ja", "zh", "de", "es", "it", "pt"] | str | None = Field(
        None, title="Language"
    )
    edition_id: int | None = Field(None, title="Edition Id")
    product_type: str | None = Field(None, title="Product Type")
    complete: bool = Field(
        ...,
        description="`true`: the ranking covers the whole selection. `false`: too many snapshots had a source above their recommended price; the items are the most valuable of the part read.",
        title="Complete",
    )
    items: list[PricedCard | PricedSealed] = Field(
        ...,
        description="Cards (`kind=card`) or sealed products (`kind=sealed`) with a recommended price, most valuable first (ties by id); prices of `low` confidence are left out (an aberrant marketplace offer would top the ranking); fewer than `limit` when fewer are priced.",
        title="Items",
    )


class BatchItem(BaseModel):
    id: str = Field(..., description="The id as sent.", title="Id")
    type: Literal["card", "sealed"] | str | None = Field(
        ..., description="`null` when the id is not recognised.", title="Type"
    )
    status: Literal["ok", "not_found"] | str = Field(..., title="Status")
    card: CardSummary | None = None
    sealed: SealedSummary | None = None
    prices: list[PriceQuote] | None = Field(None, title="Prices")
    graded: GradedPrices | None = None
    population: list[PopulationReport] | None = Field(None, title="Population")


class BatchResponse(BaseModel):
    items: list[BatchItem] = Field(..., title="Items")


class CardPrices(BaseModel):
    card_id: int = Field(..., title="Card Id")
    prices: list[PriceQuote] = Field(..., title="Prices")
    graded: GradedPrices | None = Field(None, description="Present with `include=graded`.")
    population: list[PopulationReport] | None = Field(
        None, description="Present with `include=population`.", title="Population"
    )


class CompareItem(BaseModel):
    id: str = Field(..., description="The id as sent.", title="Id")
    status: Literal["ok", "not_found"] | str = Field(..., title="Status")
    summary: PriceSummary | None = None


class CompareResponse(BaseModel):
    items: list[CompareItem] = Field(..., title="Items")


class EditionOverview(BaseModel):
    edition: EditionSummary
    cards_priced: int = Field(
        ..., description="Cards of the edition with a recommended price.", title="Cards Priced"
    )
    coverage: SchemasAnalysisSourceCoverage
    chase_cards: list[PricedCard] = Field(
        ..., description="Up to 10 most valuable cards, by recommended price.", title="Chase Cards"
    )
    sealed: list[PricedSealed] = Field(
        ..., description="Up to 10 sealed products of the edition, most valuable first.", title="Sealed"
    )
