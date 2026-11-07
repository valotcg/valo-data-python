# Changelog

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
