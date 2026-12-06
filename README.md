# valotcg: Python client for Valo.Data

Official Python client for [Valo.Data](https://valotcg.com/developers), the ValoTCG trading card price API:
catalogue, prices, price history and analysis for 14 TCGs (Pokémon, One Piece, Yu-Gi-Oh!, Magic, Lorcana and more),
with Cardmarket, US market and eBay sources.

- Sync (`ValoData`) and async (`AsyncValoData`) clients on [httpx](https://www.python-httpx.org/)
- Typed pydantic v2 models generated from the [OpenAPI document](https://api.valotcg.com/data/v1/openapi.json)
- Credits and request id on every response, typed errors, automatic retry on transient rate limits
- Cursor pagination helpers

Python 3.10 or later.

## Install

```bash
pip install valotcg
# or
uv add valotcg
```

## API key

Create a free Sandbox key at [valotcg.com/developers/account](https://valotcg.com/developers/account):
500 credits and 250 distinct cards per month, 100 billed requests per day, no credit card.
Plans and credit costs: [valotcg.com/developers/pricing](https://valotcg.com/developers/pricing).

The client reads the key from `api_key=` or from the `VALO_DATA_API_KEY` environment variable and sends it as
`Authorization: Bearer <key>`.

```bash
export VALO_DATA_API_KEY=vd_test_...
```

## Identify a card, then get its price summary

```python
from valotcg import ValoData

with ValoData() as client:
    found = client.analysis.identify("charizard 4/102", game="pokemon")
    card = found.data.candidates[0].card
    summary = client.analysis.card_summary(card.card_id)
    price = summary.data.valotcg_price  # the price the ValoTCG app displays, in EUR
    if price.status == "missing":  # amount is None: no source qualifies, never estimate it
        print(card.name, card.printed_number, "no price yet")
    else:  # "stale": amount is the last observation, older than 48 h
        print(card.name, card.printed_number, price.amount, "EUR", price.status, price.based_on.source)
    for variant in summary.data.valotcg_price_variants:  # one per printing: first_edition, reverse...
        print(variant.variant, variant.amount, variant.status)
    print("credits used:", summary.meta.credits_used, "remaining:", summary.meta.credits_remaining)
```

`recommended` is deprecated since API 1.8.0 and still served unchanged: read `valotcg_price` instead (same amount,
with `status`, `confidence` and `based_on`, the `prices[]` row it comes from).

## Batch prices

Up to 100 ids per call; sealed products are written `"sealed:<id>"`.

```python
batch = client.cards.batch([1234, 5678, "sealed:42"])
for item in batch.data.items:
    if item.status == "ok":
        for quote in item.prices or []:
            if "divergent" in (
                quote.flags or []
            ):  # more than 5x from the Cardmarket reference: check it first
                continue
            # amount stays in the source currency; a USD quote also carries amount_eur
            print(item.id, quote.source, quote.metric, quote.amount, quote.currency, quote.amount_eur)
```

## Resolve, sales and synchronisation

```python
from datetime import datetime, timezone

# Names, printed fields or marketplace ids to cards and sealed products, up to 100 items (1 credit per 25)
resolved = client.cards.resolve(
    [{"query": "dracaufeu ex 199 151", "language": "fr"}, {"cardmarket_product_id": 733794}]
)
for result in resolved.data.items:
    print(result.index, result.status, result.card.card_id if result.card else None)

# Individual eBay sales (Scale plan), amounts in EUR in amount_eur
for sale in client.cards.iter_sales(28246, graded=False, days=30):
    print(sale.sold_on, sale.amount, sale.currency, sale.amount_eur)

# Prices changed since the previous run (Scale plan): keep `as_of` for the next one
page = client.cards.changes("pokemon", updated_after=datetime(2026, 12, 1, tzinfo=timezone.utc))
print(len(page.data.items), "changed,", len(page.data.removed), "removed, next run from", page.data.as_of)
```

## Pagination

Search endpoints return one page and a `next_cursor`. The iterators fetch the next pages lazily
(each page is a billed request, stop iterating to stop fetching):

```python
for card in client.cards.iter_search("pokemon", q="pikachu", language="fr"):
    print(card.card_id, card.name)

# Any paginated method, sync or async:
from valotcg import apaginate, paginate

for edition in paginate(client.editions.list, "onepiece"):
    print(edition.name)
```

Available iterators: `cards.iter_search`, `cards.iter_sales`, `cards.iter_changes`, `sealed.iter_search`,
`sealed.iter_changes`, `editions.iter_list`. The `iter_changes` iterators yield the changed items; removals are on
each page's `removed`, read them with `changes`.

## Async

```python
import asyncio
from valotcg import AsyncValoData


async def main() -> None:
    async with AsyncValoData() as client:
        movers = await client.analysis.top_movers("pokemon", period=7, direction="up")
        for mover in movers.data.items:
            print(mover)
        async for card in client.cards.iter_search("lorcana", q="elsa"):
            print(card.name)


asyncio.run(main())
```

## Responses

Every method returns a `Response[T]`:

- `response.data`: the typed model (`valotcg.models`)
- `response.meta`: `credits_used`, `credits_remaining`, `request_id` (headers `X-Credits-Used`,
  `X-Credits-Remaining`, `X-Request-Id`), plus `rate_limit_limit`, `rate_limit_remaining`,
  `rate_limit_reset`, `status_code` and raw `headers`
- shortcuts: `response.credits_used`, `response.credits_remaining`, `response.request_id`, and attribute
  access falls through to `.data` (`response.candidates` is `response.data.candidates`)

Free routes (`games.list`, `games.rarities`, `usage`) may return no credit headers; the fields are then `None`.

## Routes

| Method | HTTP route |
|---|---|
| `client.games.list()` | `GET /data/v1/games` |
| `client.games.rarities(game)` | `GET /data/v1/games/{game}/rarities` |
| `client.editions.list(game, q=, language=, cursor=, page_size=)` | `GET /data/v1/editions` |
| `client.cards.search(game, q=, edition_id=, language=, rarity=, cardmarket_product_id=, tcgplayer_product_id=, cursor=, page_size=)` | `GET /data/v1/cards` |
| `client.cards.get(card_id)` | `GET /data/v1/cards/{card_id}` |
| `client.cards.prices(card_id, include=)` | `GET /data/v1/cards/{card_id}/prices` |
| `client.cards.batch(ids, include=)` | `POST /data/v1/cards/batch` |
| `client.cards.price_history(card_id, source=, variant=, from_=, to=, market_language=, condition=)` | `GET /data/v1/cards/{card_id}/price-history` |
| `client.cards.graded_history(card_id, grader=, grade=, label=, variant=, from_=, to=)` | `GET /data/v1/cards/{card_id}/graded-history` |
| `client.cards.listings(card_id)` | `GET /data/v1/cards/{card_id}/listings` |
| `client.cards.sales(card_id, graded=, grader=, grade=, country=, days=, cursor=)` | `GET /data/v1/cards/{card_id}/sales` |
| `client.cards.resolve(items, game=)` | `POST /data/v1/cards/resolve` |
| `client.cards.changes(game, updated_after=, cursor=, page_size=)` | `GET /data/v1/cards/changes` |
| `client.sealed.search(game, q=, edition_id=, product_type=, language=, cursor=, page_size=)` | `GET /data/v1/sealed` |
| `client.sealed.get(sealed_id)` | `GET /data/v1/sealed/{sealed_id}` |
| `client.sealed.prices(sealed_id)` | `GET /data/v1/sealed/{sealed_id}/prices` |
| `client.sealed.price_history(sealed_id, source=, from_=, to=)` | `GET /data/v1/sealed/{sealed_id}/price-history` |
| `client.sealed.changes(game, updated_after=, cursor=, page_size=)` | `GET /data/v1/sealed/changes` |
| `client.analysis.identify(q, game=, language=)` | `GET /data/v1/analysis/identify` |
| `client.analysis.card_summary(card_id, include=)` | `GET /data/v1/analysis/cards/{card_id}/summary` |
| `client.analysis.sealed_summary(sealed_id)` | `GET /data/v1/analysis/sealed/{sealed_id}/summary` |
| `client.analysis.compare(ids, include=)` | `POST /data/v1/analysis/compare` |
| `client.analysis.top_movers(game, period=, direction=, edition_id=, language=, limit=, reliable=)` | `GET /data/v1/analysis/top-movers` |
| `client.analysis.top_priced(game, kind=, language=, edition_id=, product_type=, limit=)` | `GET /data/v1/analysis/top-priced` |
| `client.analysis.edition_overview(edition_id)` | `GET /data/v1/analysis/editions/{edition_id}/overview` |
| `client.usage(product=)` | `GET /developer/v1/usage` |

`from_` maps to the `from` query parameter. `include` accepts a list (`["graded", "population"]`) or a
comma separated string; `cards.batch` also accepts `"listings"` and `"valotcg_price"` (the ValoTCG price
of each variant on every item). Price sources are `cardmarket`, `us_market` and `ebay`.

## Errors

Error bodies `{"error": {"code", "message", "request_id", "docs_url"}}` raise typed exceptions, all subclasses
of `valotcg.ValoDataError` with `status_code`, `code`, `message`, `request_id` and `docs_url`:

| Exception | Status | Example codes |
|---|---|---|
| `AuthenticationError` | 401 | `invalid_api_key`, `api_key_expired` |
| `PermissionDeniedError` | 403 | `insufficient_scope`, `plan_feature_unavailable`, `ip_not_allowed` |
| `NotFoundError` | 404 | `card_not_found`, `sealed_not_found`, `edition_not_found` |
| `ValidationError` | 400, 422 | `invalid_request`, `invalid_cursor`, `range_exceeds_plan` |
| `RateLimitError` | 429 | `rate_limited`, `quota_exceeded`, `daily_limit_reached`, `catalog_limit_reached` |
| `ServerError` | 5xx | `quota_unavailable` |
| `APIConnectionError` | none | network failure or timeout |

`RateLimitError` also carries `retry_after` (seconds, from `Retry-After`) and `resets_at` (when a credit limit
resets). `valotcg.ValidationError` is distinct from `pydantic.ValidationError`.

```python
from valotcg import NotFoundError, RateLimitError

try:
    client.cards.get(999999999)
except NotFoundError as exc:
    print(exc.code, exc.request_id)
except RateLimitError as exc:
    print(exc.code, exc.resets_at)
```

### Retries

A `429` with code `rate_limited` (or `concurrency_limited`) is retried after `Retry-After` seconds
(capped at 60), up to `max_retries` times (default 2). Credit limits (`quota_exceeded`,
`daily_limit_reached`, `catalog_limit_reached`, `key_credit_cap_reached`) are never retried.
Disable retries with `ValoData(max_retries=0)`.

## Configuration

```python
ValoData(
    api_key=None,  # default: VALO_DATA_API_KEY
    base_url=None,  # default: VALO_DATA_BASE_URL or https://api.valotcg.com
    timeout=30.0,  # seconds, or an httpx.Timeout
    max_retries=2,
    http_client=None,  # your own httpx.Client (AsyncValoData: httpx.AsyncClient)
)
```

## API pages by game

Each game has its own page with a real request and response, the price coverage per source and the credit cost:

- [Pokémon TCG API](https://valotcg.com/developers/api/pokemon)
- [One Piece Card Game API](https://valotcg.com/developers/api/one-piece)
- [Disney Lorcana API](https://valotcg.com/developers/api/lorcana)
- [Yu-Gi-Oh! API](https://valotcg.com/developers/api/yu-gi-oh)
- [Magic: The Gathering (MTG) API](https://valotcg.com/developers/api/magic)
- [Dragon Ball Super Masters API](https://valotcg.com/developers/api/dragon-ball-super)
- [Dragon Ball Super Fusion World API](https://valotcg.com/developers/api/dragon-ball-fusion-world)
- [Union Arena API](https://valotcg.com/developers/api/union-arena)
- [Riftbound API](https://valotcg.com/developers/api/riftbound)
- [Cyberpunk TCG API](https://valotcg.com/developers/api/cyberpunk)
- [Naruto Mythos TCG API](https://valotcg.com/developers/api/naruto-mythos)
- [Flesh and Blood API](https://valotcg.com/developers/api/flesh-and-blood)
- [Gundam Card Game API](https://valotcg.com/developers/api/gundam)
- [Star Wars: Unlimited API](https://valotcg.com/developers/api/star-wars-unlimited)

## Links

- Documentation: [valotcg.com/developers/docs](https://valotcg.com/developers/docs)
- MCP server for AI agents: [valotcg.com/developers/mcp](https://valotcg.com/developers/mcp)
- Guide, price a card collection from a CSV: [valotcg.com/developers/guides/price-a-card-collection-from-csv](https://valotcg.com/developers/guides/price-a-card-collection-from-csv)
- Guide, build a Discord price bot: [valotcg.com/developers/guides/build-a-discord-price-bot](https://valotcg.com/developers/guides/build-a-discord-price-bot)
- OpenAPI: [api.valotcg.com/data/v1/openapi.json](https://api.valotcg.com/data/v1/openapi.json)
  (snapshot pinned in [`openapi.json`](openapi.json))
- Postman: [postman.com/valotcg/valotcg](https://www.postman.com/valotcg/valotcg)
- MCP server: [github.com/valotcg/valo-ia-mcp](https://github.com/valotcg/valo-ia-mcp)
- RapidAPI: [rapidapi.com/Stephd91/api/valo-data-trading-card-prices](https://rapidapi.com/Stephd91/api/valo-data-trading-card-prices)
- Plans: [valotcg.com/developers/pricing](https://valotcg.com/developers/pricing)

## Attribution

The terms of use require an attribution wherever the data is shown:
"Data: [ValoTCG](https://valotcg.com)".

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md), including how to regenerate the models from the OpenAPI document.

## License

MIT, see [LICENSE](LICENSE).
