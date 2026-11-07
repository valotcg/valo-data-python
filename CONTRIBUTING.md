# Contributing

## Setup

```bash
uv sync
uv run ruff check
uv run ruff format --check
uv run pytest -v
```

`tests/test_live.py` calls the real API and runs only when `VALO_DATA_API_KEY` is set (about 2 credits).

## Regenerating the models

`src/valotcg/models.py` is generated from `openapi.json` with
[datamodel-code-generator](https://github.com/koxudaxi/datamodel-code-generator). Do not edit it by hand.

```bash
uv run python scripts/regenerate.py            # re-download openapi.json, then regenerate models.py
uv run python scripts/regenerate.py --offline  # regenerate from the pinned openapi.json
```

Commit both `openapi.json` and `src/valotcg/models.py`. When the API adds or changes a route, also update
`src/valotcg/_routes.py`, `src/valotcg/_resources.py`, `tests/test_routes.py` and the README table, then run
the test suite: `test_every_openapi_operation_is_covered` fails when an operation has no client method.

## Releasing

1. Set the version in `src/valotcg/_version.py` (aligned with the API version when the spec changes).
2. Add an entry to `CHANGELOG.md`.
3. Tag `vX.Y.Z` on `main` and push the tag: `.github/workflows/publish.yml` builds and publishes to PyPI
   through trusted publishing.
