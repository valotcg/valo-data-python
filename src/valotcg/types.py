"""Literal types for request parameters, taken from the OpenAPI document."""

from __future__ import annotations

from typing import Literal

Language = Literal["fr", "en", "ja", "zh", "de", "es", "it", "pt"]
"""Card or product language."""

Source = Literal["cardmarket", "us_market", "ebay"]
"""Price source of a history series."""

Variant = Literal["default", "foil"]
Condition = Literal["NM", "EX", "GD", "LP", "PL", "PO"]
Include = Literal["graded", "population"]
"""Extra blocks billed per card (Starter plan and above)."""

Period = Literal[7, 30, 90]
Direction = Literal["up", "down"]
Kind = Literal["card", "sealed"]
Product = Literal["data", "vision", "ia"]

__all__ = ["Condition", "Direction", "Include", "Kind", "Language", "Period", "Product", "Source", "Variant"]
