# Changelog

## 1.8.0 (2026-12-06)

Aligned with Valo.Data API 1.8.0. The package version now follows the API version.

- New methods: `cards.graded_history` (daily graded sold prices), `cards.listings` (eBay and Vinted listing
  prices), `cards.sales` and `cards.iter_sales` (individual eBay sales), `cards.resolve` (names and marketplace
  ids to cards), `cards.changes`, `cards.iter_changes`, `sealed.changes` and `sealed.iter_changes` (prices changed
  since a time).
- `cards.search` accepts `cardmarket_product_id` and `tcgplayer_product_id`; `cards.batch` accepts the `listings`
  include; `cards.price_history` accepts the variants `first_edition`, `reverse`, `pokeball` and `masterball`.
- Models regenerated from API 1.8.0: `valotcg_price` and `valotcg_price_variants` (the ValoTCG price of each
  variant, with `status`, `confidence` and `based_on`), `flags` (`divergent`), the `avg_30d` metric,
  `amount_eur`, `fx_rate` and `fx_rate_date` on USD quotes, `printed_number`, `product_language`.
- `recommended` is deprecated (still served): read `valotcg_price`.
- New request literal types: `BatchInclude`, `Grader`, `HistoryGrader`, `Label`, `Country`.

## 1.0.1 (2026-11-07)

Initial release, aligned with Valo.Data API 1.0.1.

- `ValoData` (sync) and `AsyncValoData` (async) clients on httpx.
- The 20 operations of the OpenAPI document, grouped as `games`, `editions`, `cards`, `sealed`,
  `analysis` and `usage()`.
- Pydantic v2 models generated from `openapi.json` by `scripts/regenerate.py`.
- `Response[T]` with `.data` and `.meta` (credits used, credits remaining, request id, rate limit headers).
- Typed errors: `AuthenticationError`, `PermissionDeniedError`, `NotFoundError`, `ValidationError`,
  `RateLimitError`, `ServerError`, `APIConnectionError`.
- Automatic retry on `429 rate_limited` after `Retry-After` (`max_retries`, default 2).
- Cursor pagination: `cards.iter_search`, `sealed.iter_search`, `editions.iter_list`, `paginate`, `apaginate`.
