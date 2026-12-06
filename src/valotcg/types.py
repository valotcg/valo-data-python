"""Literal types for request parameters, taken from the OpenAPI document."""

from __future__ import annotations

from typing import Literal

Language = Literal["fr", "en", "ja", "zh", "de", "es", "it", "pt"]
"""Card or product language."""

Source = Literal["cardmarket", "us_market", "ebay"]
"""Price source of a history series."""

Variant = Literal["default", "foil", "first_edition", "reverse", "pokeball", "masterball"]
"""Printing of a price: `default`, `foil`, or a Pokémon variant the card lists in `variants`."""

Condition = Literal["NM", "EX", "GD", "LP", "PL", "PO"]
Include = Literal["graded", "population"]
"""Extra blocks billed per card (Starter plan and above)."""

BatchInclude = Literal["graded", "population", "listings", "valotcg_price"]
"""Extra blocks of `cards.batch`, billed per card."""

Grader = Literal["psa", "pca", "ccc", "collect_aura", "bgs", "cgc", "sgs", "tag", "pure_grading", "other"]
"""Grading company of an eBay sale."""

HistoryGrader = Literal["psa", "pca", "ccc", "collect_aura", "bgs", "cgc"]
"""Grading company of a graded price history."""

Label = Literal["gold", "black"]
"""CCC label of a graded copy."""

Country = Literal["FR", "US", "ES", "DE", "IT", "GB"]
"""eBay site country of a sale."""

Period = Literal[7, 30, 90]
Direction = Literal["up", "down"]
Kind = Literal["card", "sealed"]
Product = Literal["data", "vision", "ia"]

__all__ = [
    "BatchInclude",
    "Condition",
    "Country",
    "Direction",
    "Grader",
    "HistoryGrader",
    "Include",
    "Kind",
    "Label",
    "Language",
    "Period",
    "Product",
    "Source",
    "Variant",
]
