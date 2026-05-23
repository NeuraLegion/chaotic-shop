"""Deterministic, seeded product catalog.

Categories and product attributes are generated from a small dictionary of
words combined with the product id. Each lookup is independent and idempotent,
so the same inputs always produce the same outputs without sharing global RNG
state.
"""

from __future__ import annotations

import random
from collections.abc import Iterator
from dataclasses import dataclass
from typing import TypedDict

from .names import (
    ADJECTIVES,
    DESCRIPTIONS,
    NOUNS,
)
from .names import (
    CATEGORIES_DESCRIPTIONS as CATEGORIES_DESCRIPTIONS,
)

DEFAULT_NUMBER_OF_PRODUCTS = 1000

# Backwards-compatible aliases retained for ergonomics. ``Catalog`` is the
# preferred entry point.
__all__ = [
    "ADJECTIVES",
    "CATEGORIES_DESCRIPTIONS",
    "Catalog",
    "DEFAULT_NUMBER_OF_PRODUCTS",
    "DESCRIPTIONS",
    "NOUNS",
    "Product",
]


class Product(TypedDict):
    """Public shape of a generated product."""

    id: int
    name: str
    price: str
    description: str
    category: str


@dataclass(frozen=True, slots=True)
class Catalog:
    """A reproducible product catalog.

    The catalog is fully derived from ``total_products`` plus the static word
    lists in :mod:`core.names`. Construct one per request lifetime — it holds
    no mutable state.
    """

    total_products: int = DEFAULT_NUMBER_OF_PRODUCTS

    def category_of(self, product_id: int) -> str:
        return ADJECTIVES[product_id // len(NOUNS) % len(ADJECTIVES)]

    def name_of(self, product_id: int) -> str:
        category = self.category_of(product_id)
        noun = NOUNS[product_id % len(NOUNS)]
        return f"{category} {noun} #{product_id}"

    def price_of(self, product_id: int) -> str:
        rng = random.Random(product_id)
        return f"${rng.randint(10, 100)}"

    def description_of(self, product_id: int) -> str:
        rng = random.Random(product_id)
        return rng.choice(DESCRIPTIONS)

    def by_id(self, product_id: int) -> Product | None:
        if product_id < 0 or product_id >= self.total_products:
            return None
        return Product(
            id=product_id,
            name=self.name_of(product_id),
            price=self.price_of(product_id),
            description=self.description_of(product_id),
            category=self.category_of(product_id),
        )

    def __iter__(self) -> Iterator[Product]:
        for product_id in range(self.total_products):
            product = self.by_id(product_id)
            if product is not None:
                yield product

    def by_category(self, category: str) -> Iterator[Product]:
        if category not in ADJECTIVES:
            return
        index = ADJECTIVES.index(category)
        for product_id in range(self.total_products):
            if product_id // len(NOUNS) % len(ADJECTIVES) == index:
                product = self.by_id(product_id)
                if product is not None:
                    yield product

    def next_in_category(self, category: str, product_id: int) -> int | None:
        if category not in ADJECTIVES or product_id < 0:
            return None
        index = ADJECTIVES.index(category)
        for candidate in range(product_id + 1, self.total_products):
            if candidate // len(NOUNS) % len(ADJECTIVES) == index:
                return candidate
        return None

    def previous_in_category(self, category: str, product_id: int) -> int | None:
        if category not in ADJECTIVES or product_id <= 0:
            return None
        index = ADJECTIVES.index(category)
        for candidate in range(product_id - 1, -1, -1):
            if candidate // len(NOUNS) % len(ADJECTIVES) == index:
                return candidate
        return None
