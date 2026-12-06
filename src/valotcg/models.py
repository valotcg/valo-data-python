"""Pydantic models generated from openapi.json by scripts/regenerate.py. Do not edit by hand."""

from __future__ import annotations

from datetime import date as date_aliased
from typing import Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, RootModel


class BatchRequest(BaseModel):
    """
    Cards and sealed products to price in one call.
    """

    ids: list[int | str] = Field(
        ...,
        description="Up to 100 card ids, or sealed product ids prefixed with `sealed:` (e.g. `sealed:1234`).",
        max_length=100,
        min_length=1,
        title="Ids",
    )
    include: list[Literal["graded", "population", "listings", "valotcg_price"]] | None = Field(
        None,
        description="Extra blocks, +1 credit per item each: `graded` and `population` (cards, Starter+, free for a card without data), `listings` (cards, eBay and Vinted asking prices, every plan), `valotcg_price` (cards and sealed products, every plan: the ValoTCG price of each variant, as on the analysis summaries; free when every variant is `missing`).",
        title="Include",
    )


class CardSale(BaseModel):
    """
    One eBay sale of a card.
    """

    sold_on: date_aliased = Field(..., description="Day of the sale (UTC).", title="Sold On")
    amount: float = Field(..., description="Sold price in `currency`, shipping excluded.", title="Amount")
    currency: Literal["EUR", "USD"] | str = Field(
        ..., description="Currency the sale was collected in; never converted.", title="Currency"
    )
    amount_eur: float = Field(
        ...,
        description="`amount` in EUR: equal to `amount` for EUR sales, converted at `fx_rate`.",
        title="Amount Eur",
    )
    graded: bool = Field(
        ..., description="`true` for a graded (slabbed) copy, `false` for a raw card.", title="Graded"
    )
    grader: (
        Literal["psa", "pca", "ccc", "collect_aura", "bgs", "cgc", "sgs", "tag", "pure_grading", "other"]
        | str
        | None
    ) = Field(
        None,
        description="Grading company of a graded copy, when the sale names it; `other` for a company outside the list; `null` for a raw card.",
        title="Grader",
    )
    grade: int | float | None = Field(
        None,
        description="Numeric grade of a graded copy (1 to 10, half grades apart), when known.",
        title="Grade",
    )
    label: Literal["gold", "black"] | str | None = Field(
        None, description="CCC 10 only: `gold` or `black` label; `null` otherwise.", title="Label"
    )
    variant: Literal["default", "first_edition", "reverse", "pokeball", "masterball"] | str = Field(
        ...,
        description="Print sold: `default`, or the Pokémon `first_edition`, `reverse`, `pokeball` or `masterball` print of a card listing it in its `variants`.",
        title="Variant",
    )
    site: str = Field(
        ..., description="eBay site the sale was collected from, e.g. `ebay.fr`, `ebay.com`.", title="Site"
    )
    country: Literal["FR", "US", "ES", "DE", "IT", "GB"] | str | None = Field(
        None,
        description="Country of that eBay site (ISO 3166-1 alpha-2), not the buyer's or the seller's.",
        title="Country",
    )


class CardSales(BaseModel):
    """
    eBay sales of a card over a window, newest first.
    """

    card_id: int = Field(..., description="Card id.", title="Card Id")
    date_from: date_aliased = Field(
        ..., description="First day of the window (`days` before today, UTC).", title="Date From"
    )
    date_to: date_aliased = Field(..., description="Today (UTC).", title="Date To")
    items: list[CardSale] = Field(
        ...,
        description="Sales of the window, newest first, at most 50 per page. A page filtered by `graded`, `grader` or `grade` may hold fewer sales while `next_cursor` is set: keep paging until it is `null`.",
        title="Items",
    )
    next_cursor: str | None = Field(
        None, description="Opaque cursor for the next page; `null` on the last page.", title="Next Cursor"
    )
    fx_rate: float | None = Field(
        None,
        description="USD→EUR rate applied to the `USD` sales of the page; `null` without one.",
        title="Fx Rate",
    )
    fx_rate_date: date_aliased | None = Field(None, description="Day of `fx_rate`.", title="Fx Rate Date")
    collection: Literal["best_effort"] | str = Field(
        "best_effort",
        description="Sales are collected on a best effort basis: not every eBay sale is listed.",
        title="Collection",
    )


class CompareRequest(BaseModel):
    """
    Cards and sealed products to compare.
    """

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
    """
    Cheapest French-language Cardmarket offer of a card in one condition.
    """

    condition: Literal["NM", "EX", "GD", "LP", "PL", "PO"] | str = Field(
        ..., description="Cardmarket condition, from `NM` (near mint) to `PO` (poor).", title="Condition"
    )
    amount: float = Field(
        ..., description="Cheapest French-language offer in this condition, in EUR.", title="Amount"
    )


class DailyUsage(BaseModel):
    """
    Usage of one UTC day.
    """

    date: date_aliased = Field(..., description="UTC day.", title="Date")
    credits: int = Field(..., description="Credits billed that day (UTC).", title="Credits")
    requests: int = Field(..., description="Metered requests, errors included.", title="Requests")
    errors: int = Field(..., description="Responses with a status of 400 or more.", title="Errors")


class EditionRef(BaseModel):
    """
    The edition a card or sealed product belongs to.
    """

    id: int = Field(..., description="Edition id, usable as `edition_id` filter.", title="Id")
    name: str = Field(..., description="Edition name in its language.", title="Name")
    code: str | None = Field(None, description="Publisher set code, e.g. `SV06`, `OP-01`.", title="Code")
    release_date: date_aliased | None = Field(
        None, description="Release date, when known.", title="Release Date"
    )


class EditionSummary(BaseModel):
    """
    An edition (set or expansion) of a game in one language.
    """

    edition_id: int = Field(
        ...,
        description="Edition id, usable as `edition_id` filter on cards and sealed products.",
        title="Edition Id",
    )
    game: str = Field(..., description="Game slug.", title="Game")
    name: str = Field(..., description="Edition name in its language.", title="Name")
    code: str | None = Field(None, description="Publisher set code, e.g. `SV06`, `OP-01`.", title="Code")
    language: Literal["fr", "en", "ja", "zh", "de", "es", "it", "pt"] | str = Field(
        ..., description="Language of the cards of the edition.", title="Language"
    )
    series: str | None = Field(None, description="Series or block of the edition.", title="Series")
    release_date: date_aliased | None = Field(
        None, description="Release date, when known.", title="Release Date"
    )
    card_count: int = Field(
        ..., description="Cards of this edition available through the API.", title="Card Count"
    )
    logo_url: str | None = Field(
        None, description="Logo of the edition, when the catalogue has one.", title="Logo Url"
    )
    symbol_url: str | None = Field(
        None, description="Set symbol of the edition, when the catalogue has one.", title="Symbol Url"
    )


class ErrorDetail(BaseModel):
    """
    Why a request was refused or failed. The quota errors add fields of their own, among them `resets_at` and
    `credits_remaining`; the example of each code shows them all.
    """

    model_config = ConfigDict(
        extra="allow",
    )
    code: str = Field(
        ...,
        description="Stable snake_case error code, e.g. `card_not_found`, `quota_exceeded`. `x-extensible-enum` lists the codes of this API; a later version may add one, so handle an unknown code by its HTTP status.",
        title="Code",
    )
    message: str = Field(..., description="Human readable explanation.", title="Message")
    request_id: str = Field(
        ...,
        description="Identifier of the request, also returned in the `X-Request-Id` header.",
        title="Request Id",
    )
    docs_url: str = Field(..., description="Documentation of this error code.", title="Docs Url")
    resets_at: AwareDatetime | None = Field(
        None,
        description="`quota_exceeded`, `key_credit_cap_reached`, `daily_limit_reached` and `catalog_limit_reached` only: when the limit lifts (UTC). `null` for a trial, whose units never renew. Absent from every other error.",
        title="Resets At",
    )
    credits_remaining: int | None = Field(
        None,
        description="`quota_exceeded` only: units left to the organization in the current window, fewer than the refused request costs. Absent from every other error.",
        title="Credits Remaining",
    )


class ErrorResponse(BaseModel):
    """
    Envelope of every error answer.
    """

    error: ErrorDetail = Field(..., description="The error.")


class GradedHistoryPoint(BaseModel):
    """
    Median sold price of one day for one grading company and grade.
    """

    date: date_aliased = Field(..., description="UTC day of the sales.", title="Date")
    amount: float = Field(..., description="Median price of the day's sales, in EUR.", title="Amount")
    sales_count: int = Field(..., description="Sales of that day.", title="Sales Count")
    sales_by_source: dict[Literal["ebay", "gcc"] | str, int] = Field(
        ...,
        description="`sales_count` per source: `ebay` (eBay sold listings) and `gcc` (Graded Card Center sold auctions); a source without a sale is left out.",
        title="Sales By Source",
    )


class GradedPriceHistory(BaseModel):
    """
    Daily sold prices of a card graded by one company at one grade.
    """

    card_id: int = Field(..., description="Card id.", title="Card Id")
    grader: Literal["psa", "pca", "ccc", "collect_aura", "bgs", "cgc"] | str = Field(
        ..., description="Grading company of every sale; never mixed with another.", title="Grader"
    )
    grade: Literal[8, 9, 10] | str | float = Field(
        ..., description="Exact numeric grade; half grades apart.", title="Grade"
    )
    label: Literal["gold", "black"] | str | None = Field(
        ..., description="CCC 10 only: `gold` or `black`; `null` for the regular grade.", title="Label"
    )
    variant: Literal["default", "first_edition"] | str = Field(
        ..., description="Print of the sold copies, as on graded quotes.", title="Variant"
    )
    currency: Literal["EUR"] | str = Field("EUR", description="Always `EUR`.", title="Currency")
    collection: Literal["best_effort"] | str = Field(
        "best_effort", description="Sales are collected on a best effort basis.", title="Collection"
    )
    from_: date_aliased = Field(
        ...,
        alias="from",
        description="First day of the range (UTC), bounded by the history of the plan.",
        title="From",
    )
    to: date_aliased = Field(..., description="Last day of the range (UTC).", title="To")
    points: list[GradedHistoryPoint] = Field(
        ...,
        description="One point per UTC day with sales of exactly this grader, grade, label and print; days without a sale are left out, never interpolated.",
        title="Points",
    )


class GradedQuote(BaseModel):
    """
    Sold price of a card graded by one company at one grade.
    """

    grader: Literal["psa", "pca", "ccc", "collect_aura", "bgs", "cgc"] | str = Field(
        ..., description="Grading company of the sold copies; never mixed with another.", title="Grader"
    )
    grade: Literal[8, 9, 10] | str | float = Field(
        ...,
        description="Exact numeric grade, half grades apart (a 9.5 never counts as a 9 or a 10); CCC 10 excludes the Gold and Black labels.",
        title="Grade",
    )
    label: Literal["gold", "black"] | str | None = Field(
        None,
        description="CCC 10 only: `gold` (Gold Label) or `black` (Black Label), each priced apart from the regular CCC 10; `null` otherwise.",
        title="Label",
    )
    variant: Literal["default", "first_edition"] | str | None = Field(
        "default",
        description="Print of the sold copies: `first_edition` for the 1st Edition of a Pokémon card also printed unlimited (its `variants` list it), priced apart from `default`. A card printed only in 1st Edition is priced as `default`.",
        title="Variant",
    )
    window_days: Literal[30, 90, 365] | str = Field(
        ...,
        description="Sales window: 30 days from 4 sales, else 90 days; 365 for the last known value.",
        title="Window Days",
    )
    amount: float | None = Field(
        ...,
        description="Sold price in EUR, weighted by volume and recency; with `insufficient_sample`, an estimate from 1 or 2 sales; `null` when `stale`.",
        title="Amount",
    )
    sales_count: int = Field(..., description="Sales behind the quote, in the window.", title="Sales Count")
    sales_by_source: dict[Literal["ebay", "gcc"] | str, int] = Field(
        ...,
        description="`sales_count` per source: `ebay` (eBay sold listings) and `gcc` (Graded Card Center sold auctions). The quote pools both; a source without a sale is left out.",
        title="Sales By Source",
    )
    status: Literal["available", "stale", "insufficient_sample", "missing"] | str = Field(
        ...,
        description="`available` from 3 sales in the window. `insufficient_sample`: 1 or 2 sales, `amount` is an estimate. `stale`: no sale in the last 90 days, `amount` `null`.",
        title="Status",
    )


class HistoryPoint(BaseModel):
    """
    Price observed by the source on one day.
    """

    date: date_aliased = Field(..., description="Day of the observation (UTC).", title="Date")
    amount: float = Field(..., description="Price of the day, in `currency`.", title="Amount")
    currency: Literal["EUR", "USD"] | str = Field(
        ..., description="Native currency of the source: `EUR`, or `USD` for the US market.", title="Currency"
    )
    metric: Literal["trend", "low", "avg_30d", "market", "sold_median_raw"] | str = Field(
        ..., description="Metric of the point, as `metric` in `prices[]`.", title="Metric"
    )
    sales_count: int | None = Field(None, description="eBay only: sales that day.", title="Sales Count")
    condition: Literal["NM", "EX", "GD", "LP", "PL", "PO"] | str | None = Field(
        None,
        description="French Cardmarket listings only: condition of the offer kept that day (best available, NM first, unless the `condition` filter is set).",
        title="Condition",
    )


class ListingPrices(BaseModel):
    """
    Asking prices of the listings of a card on one marketplace; never mixed with sold prices.
    """

    source: Literal["ebay", "vinted"] | str = Field(
        ..., description="`ebay`: eBay listings. `vinted`: Vinted listings.", title="Source"
    )
    site: Literal["fr"] | str = Field(
        "fr",
        description="Country site the listings were read on: `fr` for ebay.fr and vinted.fr.",
        title="Site",
    )
    scope: Literal["active", "seen_30_days"] | str = Field(
        ...,
        description="`active` (eBay): listings open when the summary was rebuilt (`as_of`), auctions and fixed price. `seen_30_days` (Vinted): listings seen on the site over the 30 days before `as_of`; some may have sold or been withdrawn since.",
        title="Scope",
    )
    status: Literal["available", "stale", "missing"] | str = Field(
        ...,
        description="`available`: listings found. `stale`: summary older than 48 h, amounts `null`. `missing`: no listing found by the latest collection, or a game not collected yet; counts, amounts and `as_of` `null`.",
        title="Status",
    )
    reason: str | None = Field(
        None,
        description="Machine readable cause when not `available`: `no_observation` (`missing`), `observation_older_than_48h` (`stale`).",
        title="Reason",
    )
    listing_count: int | None = Field(
        None,
        description="Listings of this card behind the amounts; a lower bound, see `collection`.",
        title="Listing Count",
    )
    min_amount: float | None = Field(
        None,
        description="Lowest asking price, in EUR. eBay: item price without shipping, an auction at its current bid.",
        title="Min Amount",
    )
    median_amount: float | None = Field(
        None, description="Median asking price, in EUR.", title="Median Amount"
    )
    max_amount: float | None = Field(None, description="Highest asking price, in EUR.", title="Max Amount")
    currency: Literal["EUR"] | str = Field("EUR", description="Always `EUR`.", title="Currency")
    auction_count: int | None = Field(
        None,
        description="eBay only: listings of `listing_count` sold at auction; `null` for Vinted.",
        title="Auction Count",
    )
    fixed_price_count: int | None = Field(
        None,
        description="eBay only: listings of `listing_count` sold at a fixed price; `null` for Vinted.",
        title="Fixed Price Count",
    )
    last_seen_at: AwareDatetime | None = Field(
        None,
        description="Vinted only: latest time one of these listings was seen on the site.",
        title="Last Seen At",
    )
    collection: Literal["best_effort", "sampled"] | str = Field(
        ...,
        description="`best_effort` (eBay): listings found by eBay's search of the game, collected on a best effort basis. `sampled` (Vinted): the newest listings of each game are read at intervals, never every listing of the site: `listing_count` is a sample, not the supply.",
        title="Collection",
    )
    as_of: AwareDatetime | None = Field(
        None,
        description="When Valo.Data last rebuilt the summary of this source; `null` when `missing`.",
        title="As Of",
    )


class OtherLanguage(BaseModel):
    """
    The same card printed in another language.
    """

    card_id: int = Field(
        ...,
        description="Card id of this version; `POST /data/v1/cards/batch` returns its sheet and prices.",
        title="Card Id",
    )
    language: Literal["fr", "en", "ja", "zh", "de", "es", "it", "pt"] | str = Field(
        ..., description="Language of this version.", title="Language"
    )


class Overage(BaseModel):
    """
    Kept for existing clients: nothing is billed beyond the plan.
    """

    enabled: bool | None = Field(
        False,
        description="Always `false`: there is no paid overage. Once the credits run out, billable requests answer `429 quota_exceeded` until `resets_at` or an upgrade.",
        title="Enabled",
    )


class PageEditionSummary(BaseModel):
    """
    One page of results: follow `next_cursor` until it is `null`.
    """

    items: list[EditionSummary] = Field(..., description="Results of the page.", title="Items")
    next_cursor: str | None = Field(
        None, description="Opaque cursor for the next page; `null` on the last page.", title="Next Cursor"
    )


class PopulationReport(BaseModel):
    """
    Graded copies of a card counted by one grading company.
    """

    grader: Literal["psa", "pca", "ccc"] | str = Field(
        ..., description="Grading company of the report.", title="Grader"
    )
    label: str | None = Field(
        None, description="Print specificity, e.g. `1st Edition`, `Holo`.", title="Label"
    )
    variant: Literal["default", "first_edition", "reverse", "pokeball", "masterball"] | str | None = Field(
        "default",
        description="Print counted, as on prices: `default` for the card's own print (PCA and CCC always), `first_edition` for a PSA 1st Edition report, `reverse`, `pokeball` or `masterball` for the PSA population of that print of a Pokémon card, never added to the card's own population.",
        title="Variant",
    )
    grades: dict[str, int] = Field(
        ..., description='Graded copies per grade, e.g. `{"10": 312, "9.5": 40}`.', title="Grades"
    )
    total: int = Field(..., description="Graded copies, every grade.", title="Total")
    observed_at: AwareDatetime = Field(
        ..., description="When the grader report was read.", title="Observed At"
    )


class PriceBasis(BaseModel):
    """
    The observation a ValoTCG price comes from, by the keys of a `prices[]` row.
    """

    source: Literal["cardmarket", "us_market", "ebay"] | str = Field(
        ..., description="Source of the retained observation, as `source` in `prices[]`.", title="Source"
    )
    metric: Literal["trend", "low", "avg_30d", "avg_1d", "market", "sold_median_raw"] | str = Field(
        ...,
        description="Metric of the retained source, as in `prices[]`: `sold_median_raw` (eBay), `low` (French Cardmarket offer with `market_language` `fr`, else the lowest Cardmarket offer), `trend`, `avg_30d` or `avg_1d` (Cardmarket averages replacing an aberrant trend), `market` (US market).",
        title="Metric",
    )
    variant: Literal["default", "foil", "first_edition", "reverse", "pokeball", "masterball"] | str = Field(
        ..., description="Printing the observation belongs to, as `variant` in `prices[]`.", title="Variant"
    )
    market_language: Literal["global", "fr", "en", "ja", "zh", "de", "es", "it", "pt"] | str = Field(
        ...,
        description="Language of the listings behind the observation, as `market_language` in `prices[]`.",
        title="Market Language",
    )
    window_days: int | None = Field(
        None,
        description="eBay only: sales window of the median, 30, 90 or 365 days. `prices[]` lists the 30-day median of the main printing: a longer window is described here only.",
        title="Window Days",
    )
    sales_count: int | None = Field(None, description="eBay only: sales in the window.", title="Sales Count")


class PriceChange(BaseModel):
    """
    Price change of a card or sealed product over one period.
    """

    period_days: Literal[7, 30, 90] | str = Field(
        ..., description="Period in days: 7, 30 or 90.", title="Period Days"
    )
    change_pct: float | None = Field(
        ..., description="Price change over the period in %; `null` without enough data.", title="Change Pct"
    )
    source: Literal["cardmarket", "us_market", "ebay"] | str | None = Field(
        ...,
        description="Single source of the change: eBay when 4 sales at least in the period, else the US market, else Cardmarket (as the ValoTCG Trending).",
        title="Source",
    )


class PriceQuote(BaseModel):
    """
    One current price of a card or sealed product: one source, one metric, one variant, with its date and status.
    """

    source: Literal["cardmarket", "us_market", "ebay", "gcc"] | str = Field(
        ...,
        description="Source of the price: `cardmarket`, `us_market` (in USD), `ebay` (sold listings) or `gcc` (Graded Card Center sold auctions, sealed products only).",
        title="Source",
    )
    metric: Literal["trend", "low", "avg_30d", "market", "sold_median_raw"] | str = Field(
        ...,
        description="`trend`, `low` and `avg_30d` (Cardmarket: trend, lowest offer, average sale price over 30 days), `market` (US market, USD), `sold_median_raw` (eBay sold listings, or GCC sold auctions for sealed products, ungraded).",
        title="Metric",
    )
    amount: float | None = Field(
        ...,
        description="Price in `currency`; `null` when `status` is `missing` or `stale`. With `insufficient_sample` it is the median of 1 or 2 sales: an estimate, not a reliable price.",
        title="Amount",
    )
    currency: Literal["EUR", "USD"] | str = Field(
        ...,
        description="Native currency of the source; `amount` is never converted (`amount_eur` gives USD prices in EUR).",
        title="Currency",
    )
    amount_eur: float | None = Field(
        None,
        description="`USD` prices only: `amount` converted to EUR at `fx_rate`, rounded to the cent, as the US market ValoTCG price (`valotcg_price`) of `/analysis/cards/{card_id}/summary`; `null` for EUR prices and whenever `amount` is `null`.",
        title="Amount Eur",
    )
    fx_rate: float | None = Field(
        None,
        description="`USD` prices only: USD→EUR rate applied to `amount_eur` (latest ECB reference rate); `null` otherwise.",
        title="Fx Rate",
    )
    fx_rate_date: date_aliased | None = Field(
        None, description="`USD` prices only: day of `fx_rate`; `null` otherwise.", title="Fx Rate Date"
    )
    variant: Literal["default", "foil", "first_edition", "reverse", "pokeball", "masterball"] | str = Field(
        ..., description="Printing the price belongs to; `default` on a sealed product.", title="Variant"
    )
    card_language: Literal["fr", "en", "ja", "zh", "de", "es", "it", "pt"] | str = Field(
        ...,
        description="Language of the priced card. On a sealed product it carries the language of the product, as `product_language`: kept under this name for existing clients.",
        title="Card Language",
    )
    product_language: Literal["fr", "en", "ja", "zh", "de", "es", "it", "pt"] | str = Field(
        ...,
        description="Language of the priced product, card or sealed product. Always equal to `card_language`: read this field on a sealed product, where `card_language` is a misnomer.",
        title="Product Language",
    )
    market_language: Literal["global", "fr", "en", "ja", "zh", "de", "es", "it", "pt"] | str = Field(
        ...,
        description="Language of the listings behind the price: `global` for Cardmarket prices across all languages, `fr` for French Cardmarket listings, `en` for the US market, the language of the product for eBay and GCC sales.",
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
        description="`stale`: Cardmarket/US market observation older than 48 h (35 days for French Cardmarket listings, collected weekly at best), `amount` `null`. `insufficient_sample`: 1 or 2 eBay or GCC sales in the window, `amount` is their median. `available` from 3 sales. `missing`: no observation or no sale, `amount` `null`.",
        title="Status",
    )
    reason: str | None = Field(
        None,
        description="Machine readable cause when not `available`, e.g. `no_observation`, `fewer_than_3_sales` (`insufficient_sample`), `not_split_by_source` (the source sells this variant under the card's own product: Cardmarket's trend and low for the Pokémon 1st Edition, Poké Ball and Master Ball patterns).",
        title="Reason",
    )
    window_days: int | None = Field(
        None,
        description="eBay and GCC only: sales window in days. 30, or 90 for a Pokémon reverse, Poké Ball or Master Ball print without any eBay sale over 30 days, a Pokémon 1st Edition with fewer than 3 eBay sales over 30 days and a GCC quote with fewer than 3 sales over 30 days.",
        title="Window Days",
    )
    sales_count: int | None = Field(
        None, description="eBay and GCC only: sales in the window.", title="Sales Count"
    )
    collection: Literal["best_effort"] | str | None = Field(
        None, description="eBay and GCC only: sales are collected on a best effort basis.", title="Collection"
    )
    last_collected_at: date_aliased | None = Field(
        None, description="eBay and GCC only: latest sale day collected.", title="Last Collected At"
    )
    flags: list[Literal["divergent"] | str] | None = Field(
        None,
        description="`divergent`: an eBay or US market price more than 5 times above or below the Cardmarket reference of the same variant, in EUR (its trend, or its 30-day average when the trend is aberrant). The amount is kept: check it before using it. Empty without a Cardmarket reference.",
        title="Flags",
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
    """
    One canonical rarity code of a game.
    """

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
    """
    Deprecated: the ValoTCG price under its former name. Read `valotcg_price`, which carries the same amount.
    """

    amount: float | None = Field(
        ...,
        description="The ValoTCG price, in EUR, picked by our algorithm among the quotes; `null` when no source qualifies.",
        title="Amount",
    )
    currency: Literal["EUR"] | str = Field("EUR", description="Always `EUR`.", title="Currency")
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


class Removal(BaseModel):
    """
    A card or sealed product removed from the catalogue.
    """

    id: int = Field(
        ..., description="Id of the removed card or sealed product; it no longer answers.", title="Id"
    )
    removed_at: AwareDatetime = Field(..., description="When it was removed.", title="Removed At")
    replaced_by: int | None = Field(
        None,
        description="Id of the item it was merged into; `null` for an item deleted outright.",
        title="Replaced By",
    )


class RowKey(RootModel[str]):
    root: str = Field(
        ...,
        description="Your own key for the line (SKU, row number), echoed back as is.",
        max_length=100,
        title="Row Key",
    )


class Query(RootModel[str]):
    root: str = Field(
        ...,
        description='Free text: name, number and edition in any order, e.g. "dracaufeu 199 151 fr" (Starter+).',
        max_length=120,
        min_length=2,
        title="Query",
    )


class Name(RootModel[str]):
    root: str = Field(
        ...,
        description="Printed fields mode (Starter+): the card or product name as printed, in any language. A match must agree with it: a candidate found without its name stays `ambiguous` (`name_mismatch`).",
        max_length=120,
        min_length=2,
        title="Name",
    )


class Number(RootModel[str]):
    root: str = Field(
        ...,
        description="Printed fields mode: collector number, e.g. `199/165`, `025` or `OP05-119`. Cards only.",
        max_length=30,
        min_length=1,
        title="Number",
    )


class Set(RootModel[str]):
    root: str = Field(
        ...,
        description="Printed fields mode: edition code or name, e.g. `MEW`, `OP05` or `151`. Restricts the candidates to the matching editions when one matches.",
        max_length=120,
        min_length=1,
        title="Set",
    )


class CardmarketProductId(RootModel[int]):
    root: int = Field(
        ..., description="Cardmarket idProduct (Growth+).", ge=1, le=2147483647, title="Cardmarket Product Id"
    )


class CardmarketLanguageId(RootModel[int]):
    root: int = Field(
        ...,
        description="Cardmarket idLanguage of the line, with `cardmarket_product_id`: 1 English, 2 French, 3 German, 4 Spanish, 5 Italian, 6 Chinese, 7 Japanese, 8 Portuguese. Same effect as `language`; other values answer `not_found` (`language_not_in_catalogue`).",
        ge=1,
        le=15,
        title="Cardmarket Language Id",
    )


class TcgplayerProductId(RootModel[int]):
    root: int = Field(
        ..., description="US market product id (Growth+).", ge=1, le=2147483647, title="US market product id"
    )


class ResolveItem(BaseModel):
    """
    One reference to resolve, in one of three modes: free text (`query`), printed fields (`name`, `number`, `set`)
    or a marketplace product id.
    """

    row_key: RowKey | None = Field(
        None, description="Your own key for the line (SKU, row number), echoed back as is.", title="Row Key"
    )
    type: Literal["card", "sealed", "any"] | str | None = Field(
        "card",
        description="What the reference is: `card` (default), `sealed`, or `any` when unknown (cards and sealed products compete, best score first).",
        title="Type",
    )
    query: Query | None = Field(
        None,
        description='Free text: name, number and edition in any order, e.g. "dracaufeu 199 151 fr" (Starter+).',
        title="Query",
    )
    name: Name | None = Field(
        None,
        description="Printed fields mode (Starter+): the card or product name as printed, in any language. A match must agree with it: a candidate found without its name stays `ambiguous` (`name_mismatch`).",
        title="Name",
    )
    number: Number | None = Field(
        None,
        description="Printed fields mode: collector number, e.g. `199/165`, `025` or `OP05-119`. Cards only.",
        title="Number",
    )
    set: Set | None = Field(
        None,
        description="Printed fields mode: edition code or name, e.g. `MEW`, `OP05` or `151`. Restricts the candidates to the matching editions when one matches.",
        title="Set",
    )
    cardmarket_product_id: CardmarketProductId | None = Field(
        None, description="Cardmarket idProduct (Growth+).", title="Cardmarket Product Id"
    )
    cardmarket_language_id: CardmarketLanguageId | None = Field(
        None,
        description="Cardmarket idLanguage of the line, with `cardmarket_product_id`: 1 English, 2 French, 3 German, 4 Spanish, 5 Italian, 6 Chinese, 7 Japanese, 8 Portuguese. Same effect as `language`; other values answer `not_found` (`language_not_in_catalogue`).",
        title="Cardmarket Language Id",
    )
    tcgplayer_product_id: TcgplayerProductId | None = Field(
        None, description="US market product id (Growth+).", title="US market product id"
    )
    game: str | None = Field(
        None, description="Game slug for this item; overrides the request's `game`.", title="Game"
    )
    language: Literal["fr", "en", "ja", "zh", "de", "es", "it", "pt"] | str | None = Field(
        None, description="Only items printed in this language.", title="Language"
    )
    variant: Literal["default", "foil", "first_edition", "reverse", "pokeball", "masterball"] | str | None = (
        Field(
            None,
            description="Printing held (`foil`, `reverse`, `first_edition`…), e.g. from Cardmarket's isFoil, isReverseHolo or isFirstEd. Echoed in the result's `variant` when the matched card lists it.",
            title="Variant",
        )
    )


class ResolveRequest(BaseModel):
    """
    References to resolve to cards and sealed products in one call.
    """

    items: list[ResolveItem] = Field(
        ...,
        description="1 to 100 items, 1 credit per started lot of 25.",
        max_length=100,
        min_length=1,
        title="Items",
    )
    game: str | None = Field(
        None, description="Game slug of every item; all games when omitted.", title="Game"
    )


class RetailPrice(BaseModel):
    """
    Launch retail price (MSRP) of a sealed product.
    """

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
    """
    Full sheet of a sealed product.
    """

    sealed_id: int = Field(
        ..., description="Stable Valo.Data sealed product id (`sealed:{id}` in batches).", title="Sealed Id"
    )
    game: str = Field(..., description="Game slug.", title="Game")
    name: str = Field(..., description="Product name in its language.", title="Name")
    product_type: str | None = Field(
        None, description="e.g. booster, display, etb, starter_deck.", title="Product Type"
    )
    language: Literal["fr", "en", "ja", "zh", "de", "es", "it", "pt"] | str = Field(
        ..., description="Language of the product.", title="Language"
    )
    edition: EditionRef | None = Field(
        None, description="Edition the product belongs to; `null` for a product outside any edition."
    )
    release_date: date_aliased | None = Field(
        None, description="Release date of the product, when known.", title="Release Date"
    )
    msrp: RetailPrice | None = Field(
        None, description="Launch retail price (MSRP) on the product's market; `null` when unknown."
    )
    image_url: str | None = Field(
        None, description="Image of the product; `null` when the catalogue has none.", title="Image Url"
    )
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
    """
    Daily price history of a sealed product for one source.
    """

    source: Literal["cardmarket", "us_market", "ebay"] | str = Field(
        ..., description="Source of every point.", title="Source"
    )
    variant: Literal["default", "foil", "first_edition", "reverse", "pokeball", "masterball"] | str = Field(
        ..., description="Printing of every point.", title="Variant"
    )
    market_language: Literal["global", "fr", "en", "ja", "zh", "de", "es", "it", "pt"] | str = Field(
        ...,
        description="Language of the listings behind the curve, as on current prices: `global` for Cardmarket across all languages, `fr` for French Cardmarket listings (cheapest offer, collected weekly at best), `en` for the US market, the language of the card or sealed product for eBay sales.",
        title="Market Language",
    )
    from_: date_aliased = Field(
        ...,
        alias="from",
        description="First day of the range (UTC), bounded by the history of the plan.",
        title="From",
    )
    to: date_aliased = Field(..., description="Last day of the range (UTC).", title="To")
    points: list[HistoryPoint] = Field(
        ..., description="One point per observed day; gaps are not interpolated.", title="Points"
    )
    sealed_id: int = Field(..., description="Sealed product id.", title="Sealed Id")


class SealedPrices(BaseModel):
    """
    Current prices of a sealed product, every source.
    """

    sealed_id: int = Field(..., description="Sealed product id.", title="Sealed Id")
    prices: list[PriceQuote] = Field(
        ...,
        description="One quote per source, metric and market language, missing ones included.",
        title="Prices",
    )


class SealedSummary(BaseModel):
    """
    A sealed product of the catalogue: one product in one language.
    """

    sealed_id: int = Field(
        ..., description="Stable Valo.Data sealed product id (`sealed:{id}` in batches).", title="Sealed Id"
    )
    game: str = Field(..., description="Game slug.", title="Game")
    name: str = Field(..., description="Product name in its language.", title="Name")
    product_type: str | None = Field(
        None, description="e.g. booster, display, etb, starter_deck.", title="Product Type"
    )
    language: Literal["fr", "en", "ja", "zh", "de", "es", "it", "pt"] | str = Field(
        ..., description="Language of the product.", title="Language"
    )
    edition: EditionRef | None = Field(
        None, description="Edition the product belongs to; `null` for a product outside any edition."
    )
    release_date: date_aliased | None = Field(
        None, description="Release date of the product, when known.", title="Release Date"
    )
    msrp: RetailPrice | None = Field(
        None, description="Launch retail price (MSRP) on the product's market; `null` when unknown."
    )
    image_url: str | None = Field(
        None, description="Image of the product; `null` when the catalogue has none.", title="Image Url"
    )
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
    """
    Units of the current window for one product (credits, scans or questions): included, used and remaining, with the last 30 days.
    """

    product: Literal["data", "vision", "ia"] | str = Field(
        ..., description="`data` (credits), `vision` (scans) or `ia` (questions).", title="Product"
    )
    plan_id: str = Field(
        ..., description="Plan of the organization for this product, e.g. `data_starter`.", title="Plan Id"
    )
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
    credits_included: int = Field(
        ..., description="Units included per window: credits, scans or questions.", title="Credits Included"
    )
    credits_used: int = Field(..., description="Units used in the current window.", title="Credits Used")
    credits_remaining: int = Field(
        ..., description="Units left in the current window.", title="Credits Remaining"
    )
    rate_limit_per_minute: int = Field(
        ...,
        description="Requests the organization may send per minute on this product.",
        title="Rate Limit Per Minute",
    )
    overage: Overage | None = Field(
        None, description='Always `{"enabled": false}`: nothing is billed beyond the plan.'
    )
    daily: list[DailyUsage] = Field(
        ..., description="Last 30 days (UTC), oldest first, days without traffic at 0.", title="Daily"
    )


class ValotcgPrice(BaseModel):
    """
    The ValoTCG price of one printing: the single price to display, picked by our algorithm among the quotes, in EUR, with its status, its confidence and the observation it comes from.
    """

    variant: Literal["default", "foil", "first_edition", "reverse", "pokeball", "masterball"] | str = Field(
        ...,
        description="Printing this price values: `default`, or a variant the product lists in `variants`.",
        title="Variant",
    )
    amount: float | None = Field(
        ...,
        description="The price to display for this variant, in EUR; `null` only when `status` is `missing`.",
        title="Amount",
    )
    currency: Literal["EUR"] | str = Field(
        "EUR", description="Always `EUR`: a US market price is converted at `fx_rate`.", title="Currency"
    )
    status: Literal["available", "stale", "missing"] | str = Field(
        ...,
        description="`available`. `stale`: the retained Cardmarket or US market observation is older than 48 h (35 days for a French Cardmarket offer); `amount` is that last observation. `missing`: no source qualifies, `amount` is `null`.",
        title="Status",
    )
    reason: str | None = Field(
        None,
        description="Machine readable cause when not `available`: `no_qualifying_source`, `observation_older_than_48h`, `observation_older_than_35d`.",
        title="Reason",
    )
    confidence: Literal["high", "medium", "low"] | str | None = Field(
        None,
        description="Confidence of this price in the ValoTCG app: sample size, freshness and agreement between sources; `null` when `missing`.",
        title="Confidence",
    )
    observed_at: date_aliased | None = Field(
        ..., description="Date the retained source observed this price.", title="Observed At"
    )
    based_on: PriceBasis | None = Field(
        ...,
        description="The quote this price is taken from, by the keys of a `prices[]` row; `null` when `missing`.",
    )
    fx_rate: float | None = Field(
        None, description="US market only: USD→EUR rate applied (ECB).", title="Fx Rate"
    )
    fx_rate_date: date_aliased | None = Field(
        None, description="US market only: day of that rate.", title="Fx Rate Date"
    )


class SchemasAnalysisSourceCoverage(BaseModel):
    """
    Cards of an edition priced by each source.
    """

    cardmarket: int = Field(
        ..., description="Cards with a Cardmarket price (French offer, trend or low).", title="Cardmarket"
    )
    us_market: int = Field(..., description="Cards with a US market price.", title="Us Market")
    ebay: int = Field(
        ..., description="Cards with enough eBay sales (4 in 30 or 90 days) for an eBay price.", title="Ebay"
    )


class SchemasGamesSourceCoverage(BaseModel):
    """
    How many references of a game one price source covers, and how fresh it is.
    """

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
    """
    Full sheet of a card.
    """

    card_id: int = Field(..., description="Stable Valo.Data card id.", title="Card Id")
    game: str = Field(
        ..., description="Game slug, e.g. `pokemon`, `onepiece`, `star_wars_unlimited`.", title="Game"
    )
    name: str = Field(..., description="Printed name in the card language.", title="Name")
    name_en: str | None = Field(
        None, description="English name when known; `name` on an English card.", title="Name En"
    )
    number: str = Field(
        ...,
        description="Collector number in the Valo.Data catalogue, e.g. `001/102`, `OP01-012`. Prints sharing one printed number carry a catalogue suffix that is not on the card: `_p1`, `_p2` (parallel) and `_r1` (reprint) for One Piece, `_PR` and `_SPR` (promo and Special Rare versions of a set card) for Dragon Ball Super. Read `printed_number` for the number to show or to match against a card in hand.",
        title="Number",
    )
    printed_number: str = Field(
        ...,
        description="Collector number as printed on the card: `number` without its catalogue suffix (`OP01-001_p1` → `OP01-001`, `BT7-001_PR` → `BT7-001`). Equal to `number` on every other card. Several prints of an edition can share it: tell them apart by `card_id`, `number` and `rarity`.",
        title="Printed Number",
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
    edition: EditionRef = Field(..., description="Edition the card belongs to.")
    image_url: str | None = Field(
        None, description="Image of the card; `null` when the catalogue has none.", title="Image Url"
    )
    variants: list[Literal["default", "foil", "first_edition", "reverse", "pokeball", "masterball"] | str] = (
        Field(
            ...,
            description="Price variants tracked for this card, each with its own quotes: `default` (main printing); `foil` for games pricing foils separately (Magic, Lorcana, Riftbound, Dragon Ball Super...); for Pokémon, `first_edition` (1st Edition of a card also printed unlimited), `reverse` (reverse holo), `pokeball` and `masterball` (reverse Poké Ball and Master Ball patterns) on cards printed in them. Only the variants the card exists in are listed; a card printed only in 1st Edition lists `default`, which is that print.",
            title="Variants",
        )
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
    illustrator: str | None = Field(
        None, description="Illustrator credited on the card, when known.", title="Illustrator"
    )
    card_type: str | None = Field(
        None, description="Card type as the game names it, when known.", title="Card Type"
    )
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


class CardListings(BaseModel):
    """
    Listing prices of a card, per marketplace.
    """

    card_id: int = Field(..., description="Card id.", title="Card Id")
    listings: list[ListingPrices] = Field(
        ...,
        description="Asking prices of the card's listings, `ebay` then `vinted`, each source always present (`status: missing` without a listing). Never sold prices: they enter neither `prices`, the ValoTCG price, price histories nor top movers.",
        title="Listings",
    )


class CardPriceHistory(BaseModel):
    """
    Daily price history of a card for one source and one variant.
    """

    source: Literal["cardmarket", "us_market", "ebay"] | str = Field(
        ..., description="Source of every point.", title="Source"
    )
    variant: Literal["default", "foil", "first_edition", "reverse", "pokeball", "masterball"] | str = Field(
        ..., description="Printing of every point.", title="Variant"
    )
    market_language: Literal["global", "fr", "en", "ja", "zh", "de", "es", "it", "pt"] | str = Field(
        ...,
        description="Language of the listings behind the curve, as on current prices: `global` for Cardmarket across all languages, `fr` for French Cardmarket listings (cheapest offer, collected weekly at best), `en` for the US market, the language of the card or sealed product for eBay sales.",
        title="Market Language",
    )
    from_: date_aliased = Field(
        ...,
        alias="from",
        description="First day of the range (UTC), bounded by the history of the plan.",
        title="From",
    )
    to: date_aliased = Field(..., description="Last day of the range (UTC).", title="To")
    points: list[HistoryPoint] = Field(
        ..., description="One point per observed day; gaps are not interpolated.", title="Points"
    )
    card_id: int = Field(..., description="Card id.", title="Card Id")


class CardSummary(BaseModel):
    """
    A card of the catalogue: one print in one language.
    """

    card_id: int = Field(..., description="Stable Valo.Data card id.", title="Card Id")
    game: str = Field(
        ..., description="Game slug, e.g. `pokemon`, `onepiece`, `star_wars_unlimited`.", title="Game"
    )
    name: str = Field(..., description="Printed name in the card language.", title="Name")
    name_en: str | None = Field(
        None, description="English name when known; `name` on an English card.", title="Name En"
    )
    number: str = Field(
        ...,
        description="Collector number in the Valo.Data catalogue, e.g. `001/102`, `OP01-012`. Prints sharing one printed number carry a catalogue suffix that is not on the card: `_p1`, `_p2` (parallel) and `_r1` (reprint) for One Piece, `_PR` and `_SPR` (promo and Special Rare versions of a set card) for Dragon Ball Super. Read `printed_number` for the number to show or to match against a card in hand.",
        title="Number",
    )
    printed_number: str = Field(
        ...,
        description="Collector number as printed on the card: `number` without its catalogue suffix (`OP01-001_p1` → `OP01-001`, `BT7-001_PR` → `BT7-001`). Equal to `number` on every other card. Several prints of an edition can share it: tell them apart by `card_id`, `number` and `rarity`.",
        title="Printed Number",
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
    edition: EditionRef = Field(..., description="Edition the card belongs to.")
    image_url: str | None = Field(
        None, description="Image of the card; `null` when the catalogue has none.", title="Image Url"
    )
    variants: list[Literal["default", "foil", "first_edition", "reverse", "pokeball", "masterball"] | str] = (
        Field(
            ...,
            description="Price variants tracked for this card, each with its own quotes: `default` (main printing); `foil` for games pricing foils separately (Magic, Lorcana, Riftbound, Dragon Ball Super...); for Pokémon, `first_edition` (1st Edition of a card also printed unlimited), `reverse` (reverse holo), `pokeball` and `masterball` (reverse Poké Ball and Master Ball patterns) on cards printed in them. Only the variants the card exists in are listed; a card printed only in 1st Edition lists `default`, which is that print.",
            title="Variants",
        )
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
    """
    A game of the catalogue, its card languages and its price coverage per source.
    """

    slug: str = Field(..., description="Game slug used by every `game` parameter.", title="Slug")
    name: str = Field(..., description="Display name of the game.", title="Name")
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
    """
    Rarity codes of a game.
    """

    game: str = Field(..., description="Game slug.", title="Game")
    rarities: list[RarityInfo] = Field(
        ..., description="Every rarity code of the game, by `rank` then `code`.", title="Rarities"
    )


class GamesResponse(BaseModel):
    """
    Games available through the API.
    """

    items: list[GameInfo] = Field(..., description="Games available through the API.", title="Items")


class GradedPrices(BaseModel):
    """
    Graded sold prices of a card, per company, grade and print.
    """

    currency: Literal["EUR"] | str = Field("EUR", description="Always `EUR`.", title="Currency")
    collection: Literal["best_effort"] | str = Field(
        "best_effort", description="Sales are collected on a best effort basis.", title="Collection"
    )
    quotes: list[GradedQuote] = Field(
        ...,
        description="One quote per company, grade, label and variant with sales; empty without any.",
        title="Quotes",
    )


class IdentifyCandidate(BaseModel):
    """
    A card that may be the one the text names, with its score.
    """

    card: CardSummary = Field(..., description="The candidate card.")
    score: float = Field(
        ...,
        description="0 to 1: number 0.4, name similarity 0.3, edition 0.15, language 0.1, variant 0.05.",
        title="Score",
    )
    matched_on: list[Literal["number", "name", "edition", "language", "variant"] | str] = Field(
        ..., description="Signals of the query the card matched.", title="Matched On"
    )


class IdentifyResponse(BaseModel):
    """
    Cards matching a free text, best first.
    """

    query: str = Field(..., description="The text as sent.", title="Query")
    candidates: list[IdentifyCandidate] = Field(
        ..., description="Up to 5 cards, best first; empty when nothing matches.", title="Candidates"
    )


class Mover(BaseModel):
    """
    A card with its ValoTCG price and its price change over the period.
    """

    card: CardSummary = Field(..., description="The card.")
    valotcg_price: ValotcgPrice = Field(
        ..., description="ValoTCG price of the main printing (`default` variant)."
    )
    recommended: RecommendedPrice = Field(
        ..., deprecated=True, description="Deprecated: use `valotcg_price`, same amount."
    )
    change_pct: float = Field(
        ..., description="Price change over the period in %, negative for a fall.", title="Change Pct"
    )
    change_source: Literal["cardmarket", "us_market", "ebay"] | str = Field(
        ..., description="Single source the change is measured on.", title="Change Source"
    )


class PageCardSummary(BaseModel):
    """
    One page of results: follow `next_cursor` until it is `null`.
    """

    items: list[CardSummary] = Field(..., description="Results of the page.", title="Items")
    next_cursor: str | None = Field(
        None, description="Opaque cursor for the next page; `null` on the last page.", title="Next Cursor"
    )


class PageSealedSummary(BaseModel):
    """
    One page of results: follow `next_cursor` until it is `null`.
    """

    items: list[SealedSummary] = Field(..., description="Results of the page.", title="Items")
    next_cursor: str | None = Field(
        None, description="Opaque cursor for the next page; `null` on the last page.", title="Next Cursor"
    )


class PriceSummary(BaseModel):
    """
    Everything to display for one card or sealed product: its sheet, its ValoTCG price per variant, its changes and every quote.
    """

    type: Literal["card", "sealed"] | str = Field(
        ..., description="`card` or `sealed`: which of `card` and `sealed` is filled.", title="Type"
    )
    card: CardSummary | None = Field(None, description="Sheet of the card; `null` for a sealed product.")
    sealed: SealedSummary | None = Field(None, description="Sheet of the sealed product; `null` for a card.")
    valotcg_price: ValotcgPrice = Field(
        ..., description="ValoTCG price of the main printing (`default` variant)."
    )
    valotcg_price_variants: list[ValotcgPrice] = Field(
        ...,
        description="ValoTCG price of every variant the product lists in `variants`, `default` first: the same selection applied to the observations of that printing.",
        title="Valotcg Price Variants",
    )
    recommended: RecommendedPrice = Field(
        ..., deprecated=True, description="Deprecated: use `valotcg_price`, same amount."
    )
    reliability: Literal["ok", "stale", "insufficient_sample"] | str = Field(
        ...,
        deprecated=True,
        description="Deprecated: use `valotcg_price.status`. `insufficient_sample`: no source qualifies for a recommended price. `stale`: the retained Cardmarket or US market observation is older than 48 h (35 days for French Cardmarket offers).",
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
    """
    A card with its ValoTCG price.
    """

    card: CardSummary = Field(..., description="The card.")
    valotcg_price: ValotcgPrice = Field(
        ..., description="ValoTCG price of the main printing (`default` variant)."
    )
    recommended: RecommendedPrice = Field(
        ..., deprecated=True, description="Deprecated: use `valotcg_price`, same amount."
    )


class PricedSealed(BaseModel):
    """
    A sealed product with its ValoTCG price.
    """

    sealed: SealedSummary = Field(..., description="The sealed product.")
    valotcg_price: ValotcgPrice = Field(..., description="ValoTCG price of the product.")
    recommended: RecommendedPrice = Field(
        ..., deprecated=True, description="Deprecated: use `valotcg_price`, same amount."
    )


class ResolveCandidate(BaseModel):
    """
    A card or sealed product that may be the one referenced, with its score.
    """

    type: Literal["card", "sealed"] | str | None = Field(
        "card", description="Which of `card` and `sealed` is filled.", title="Type"
    )
    card: CardSummary | None = Field(None, description="The candidate card; `null` for a sealed product.")
    sealed: SealedSummary | None = Field(None, description="The candidate sealed product; `null` for a card.")
    score: float = Field(
        ...,
        description="0 to 1. A marketplace id scores 1. Cards: number 0.4, name similarity 0.3, edition 0.15, language 0.1, variant 0.05. Sealed products: name similarity 0.6, edition 0.25, language 0.15.",
        title="Score",
    )
    matched_on: list[
        Literal[
            "number",
            "name",
            "edition",
            "language",
            "variant",
            "product_type",
            "cardmarket_product_id",
            "tcgplayer_product_id",
        ]
        | str
    ] = Field(
        ...,
        description="Signals the candidate matched; `product_type`: the product type the text names (ETB, display, case…), which restricts the sealed candidates.",
        title="Matched On",
    )


class ResolveResult(BaseModel):
    """
    Resolution of one item of the request.
    """

    index: int = Field(..., description="Position of the item in the request.", title="Index")
    row_key: str | None = Field(None, description="`row_key` of the item, as sent.", title="Row Key")
    status: Literal["matched", "ambiguous", "not_found", "error"] | str = Field(
        ...,
        description="`matched`: one card or sealed product, `card` or `sealed` is set. `ambiguous`: several fit, or the best one is not certain enough; pick one of `candidates` (see `reason`). `not_found`: nothing. `error`: the lookup timed out; it is not billed (a lot it empties is refunded), send the item again.",
        title="Status",
    )
    reason: (
        Literal[
            "close_candidates",
            "low_score",
            "name_mismatch",
            "shared_marketplace_id",
            "no_candidate",
            "language_not_in_catalogue",
        ]
        | str
        | None
    ) = Field(
        None,
        description="Why the item is not `matched`: `close_candidates` (the best leads the next by less than 0.1), `low_score` (best score under 0.55), `name_mismatch` (the best candidate does not carry the name sent), `shared_marketplace_id` (a Cardmarket product shared by several languages: send `language` or `cardmarket_language_id`), `no_candidate`, `language_not_in_catalogue` (the catalogue holds nothing of this game in that language). `null` when `matched` or `error`.",
        title="Reason",
    )
    type: Literal["card", "sealed"] | str | None = Field(
        None, description="Type of the match; `null` unless `matched`.", title="Type"
    )
    id: str | None = Field(
        None,
        description="The match as an id of `POST /data/v1/cards/batch`: the card id, or `sealed:{id}`; `null` unless `matched`.",
        title="Id",
    )
    card: CardSummary | None = Field(None, description="The matched card; `null` unless a card matched.")
    sealed: SealedSummary | None = Field(
        None, description="The matched sealed product; `null` unless a sealed product matched."
    )
    variant: Literal["default", "foil", "first_edition", "reverse", "pokeball", "masterball"] | str | None = (
        Field(
            None,
            description="Printing to price, as `variant` in `prices[]` and `valotcg_price_variants`: the item's `variant` when the matched card lists it in `variants`, `default` when none was sent; `null` when the card does not list the printing sent, or unless `matched`.",
            title="Variant",
        )
    )
    confidence: float | None = Field(
        None,
        description="Score of the best candidate, 0 to 1; `null` when nothing was found.",
        title="Confidence",
    )
    margin: float | None = Field(
        None,
        description="Lead of the best candidate over the second one (its score when alone); `null` when nothing was found. A match needs 0.1 at least.",
        title="Margin",
    )
    candidates: list[ResolveCandidate] = Field(
        ..., description="Up to 5 candidates, best first.", title="Candidates"
    )


class SealedChange(BaseModel):
    """
    A sealed product whose prices changed, with its current quotes.
    """

    sealed: SealedSummary = Field(..., description="Sheet of the sealed product.")
    prices: list[PriceQuote] = Field(
        ..., description="Current quotes, as `GET /data/v1/sealed/{sealed_id}/prices`.", title="Prices"
    )
    price_changed_at: AwareDatetime = Field(
        ..., description="When a price field of the product last changed.", title="Price Changed At"
    )


class SealedChanges(BaseModel):
    """
    Sealed products whose prices changed since a time, and the products removed meanwhile.
    """

    as_of: AwareDatetime = Field(
        ...,
        description="Send it back as `updated_after` on your next sync, once every page is read. It lags the request by 5 minutes so that a price being written is never skipped: a change may come twice, never zero times.",
        title="As Of",
    )
    items: list[SealedChange] = Field(
        ...,
        description="Sealed products whose prices changed, oldest change first; 1 credit each.",
        title="Items",
    )
    removed: list[Removal] = Field(
        ...,
        description="Sealed products deleted or merged since `updated_after`, on the first page only (free).",
        title="Removed",
    )
    next_cursor: str | None = Field(
        None,
        description="Opaque cursor for the next page (it keeps `as_of`); `null` on the last page.",
        title="Next Cursor",
    )


class TopMovers(BaseModel):
    """
    Largest price rises or falls of a game or an edition over a period.
    """

    game: str = Field(..., description="Game slug of the ranking.", title="Game")
    edition_id: int | None = Field(
        None, description="Edition filter as sent; `null` for the whole game.", title="Edition Id"
    )
    language: Literal["fr", "en", "ja", "zh", "de", "es", "it", "pt"] | str | None = Field(
        None, description="Language filter as sent; `null` for every language.", title="Language"
    )
    period_days: Literal[7, 30, 90] | str = Field(
        ..., description="Period of the change, in days.", title="Period Days"
    )
    direction: Literal["up", "down"] | str = Field(
        ..., description="`up` for rises, `down` for falls.", title="Direction"
    )
    reliable: bool | None = Field(
        False,
        description="`true`: only the moves the ValoTCG price backs (`reliable` parameter).",
        title="Reliable",
    )
    items: list[Mover] = Field(
        ...,
        description="Cards of 10 EUR and more, largest change first (Pokémon Base sets aside).",
        title="Items",
    )


class TopPriced(BaseModel):
    """
    Most valuable cards or sealed products of a game, an edition or a language.
    """

    game: str = Field(..., description="Game slug of the ranking.", title="Game")
    kind: Literal["card", "sealed"] | str = Field(
        ..., description="`card` or `sealed`: what `items` holds.", title="Kind"
    )
    language: Literal["fr", "en", "ja", "zh", "de", "es", "it", "pt"] | str | None = Field(
        None, description="Language filter as sent; `null` for every language.", title="Language"
    )
    edition_id: int | None = Field(
        None, description="Edition filter as sent; `null` for the whole game.", title="Edition Id"
    )
    product_type: str | None = Field(
        None, description="Sealed product type filter as sent; `null` for every type.", title="Product Type"
    )
    complete: bool = Field(
        ...,
        description="`true`: the ranking covers the whole selection. `false`: too many snapshots had a source above their ValoTCG price; the items are the most valuable of the part read.",
        title="Complete",
    )
    items: list[PricedCard | PricedSealed] = Field(
        ...,
        description="Cards (`kind=card`) or sealed products (`kind=sealed`) with a ValoTCG price, most valuable first (ties by id); prices of `low` confidence are left out (an aberrant marketplace offer would top the ranking); fewer than `limit` when fewer are priced.",
        title="Items",
    )


class BatchItem(BaseModel):
    """
    Answer for one id of a batch.
    """

    id: str = Field(..., description="The id as sent.", title="Id")
    type: Literal["card", "sealed"] | str | None = Field(
        ..., description="`null` when the id is not recognised.", title="Type"
    )
    status: Literal["ok", "not_found"] | str = Field(
        ..., description="`not_found`: the id matches nothing; every other field is `null`.", title="Status"
    )
    card: CardSummary | None = Field(
        None, description="Sheet of the card; `null` for a sealed product or an unknown id."
    )
    sealed: SealedSummary | None = Field(
        None, description="Sheet of the sealed product; `null` for a card or an unknown id."
    )
    prices: list[PriceQuote] | None = Field(
        None,
        description="Current quotes, as on the `/prices` routes; `null` for an unknown id.",
        title="Prices",
    )
    graded: GradedPrices | None = Field(None, description="Cards with `include=graded` only.")
    population: list[PopulationReport] | None = Field(
        None, description="Cards with `include=population` only.", title="Population"
    )
    listings: list[ListingPrices] | None = Field(
        None,
        description="Cards with `include=listings` only: as `GET /data/v1/cards/{card_id}/listings`.",
        title="Listings",
    )
    valotcg_price: ValotcgPrice | None = Field(
        None,
        description="With `include=valotcg_price` only: ValoTCG price of the main printing (`default` variant), as `valotcg_price` of `GET /data/v1/analysis/cards/{card_id}/summary` or `/analysis/sealed/{sealed_id}/summary`.",
    )
    valotcg_price_variants: list[ValotcgPrice] | None = Field(
        None,
        description="With `include=valotcg_price` only: ValoTCG price of every variant the product lists in `variants`, `default` first (a single entry for a sealed product), as on the analysis summaries.",
        title="Valotcg Price Variants",
    )


class BatchResponse(BaseModel):
    """
    One entry per id sent, in the order sent.
    """

    items: list[BatchItem] = Field(..., description="One entry per id, in the order sent.", title="Items")


class CardChange(BaseModel):
    """
    A card whose prices changed, with its current quotes.
    """

    card: CardSummary = Field(..., description="Sheet of the card.")
    prices: list[PriceQuote] = Field(
        ..., description="Current quotes, as `GET /data/v1/cards/{card_id}/prices`.", title="Prices"
    )
    price_changed_at: AwareDatetime = Field(
        ..., description="When a price field of the card last changed.", title="Price Changed At"
    )


class CardChanges(BaseModel):
    """
    Cards whose prices changed since a time, and the cards removed meanwhile.
    """

    as_of: AwareDatetime = Field(
        ...,
        description="Send it back as `updated_after` on your next sync, once every page is read. It lags the request by 5 minutes so that a price being written is never skipped: a change may come twice, never zero times.",
        title="As Of",
    )
    items: list[CardChange] = Field(
        ..., description="Cards whose prices changed, oldest change first; 1 credit each.", title="Items"
    )
    removed: list[Removal] = Field(
        ...,
        description="Cards deleted or merged since `updated_after`, on the first page only (free).",
        title="Removed",
    )
    next_cursor: str | None = Field(
        None,
        description="Opaque cursor for the next page (it keeps `as_of`); `null` on the last page.",
        title="Next Cursor",
    )


class CardPrices(BaseModel):
    """
    Current prices of a card, every source.
    """

    card_id: int = Field(..., description="Card id.", title="Card Id")
    prices: list[PriceQuote] = Field(
        ...,
        description="One quote per source, metric, variant and market language, missing ones included.",
        title="Prices",
    )
    graded: GradedPrices | None = Field(None, description="Present with `include=graded`.")
    population: list[PopulationReport] | None = Field(
        None, description="Present with `include=population`.", title="Population"
    )


class CompareItem(BaseModel):
    """
    Price summary of one compared id.
    """

    id: str = Field(..., description="The id as sent.", title="Id")
    status: Literal["ok", "not_found"] | str = Field(
        ...,
        description="`not_found`: no card or sealed product has this id; `summary` is `null`.",
        title="Status",
    )
    summary: PriceSummary | None = Field(
        None, description="Price summary of the product, as on the summary routes; `null` when `not_found`."
    )


class CompareResponse(BaseModel):
    """
    One entry per id sent, in the order sent.
    """

    items: list[CompareItem] = Field(..., description="One entry per id, in the order sent.", title="Items")


class EditionOverview(BaseModel):
    """
    An edition at a glance: price coverage, most valuable cards and sealed products.
    """

    edition: EditionSummary = Field(..., description="The edition.")
    cards_priced: int = Field(
        ..., description="Cards of the edition with a ValoTCG price.", title="Cards Priced"
    )
    coverage: SchemasAnalysisSourceCoverage = Field(
        ..., description="Cards of the edition priced by each source."
    )
    chase_cards: list[PricedCard] = Field(
        ..., description="Up to 10 most valuable cards, by ValoTCG price.", title="Chase Cards"
    )
    sealed: list[PricedSealed] = Field(
        ..., description="Up to 10 sealed products of the edition, most valuable first.", title="Sealed"
    )


class ResolveResponse(BaseModel):
    """
    One result per item sent, in the order sent.
    """

    items: list[ResolveResult] = Field(
        ..., description="One result per item, in the order sent.", title="Items"
    )
