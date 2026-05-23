"""Tests for the deterministic product catalog."""

from __future__ import annotations

import pytest

from core import ADJECTIVES, NOUNS, Catalog, Product

CATALOG = Catalog(total_products=1000)


def test_product_by_id_returns_expected_shape():
    product = CATALOG.by_id(0)
    assert product is not None
    assert product == Product(
        id=0,
        name="Advanced Adapter #0",
        price=product["price"],
        description=product["description"],
        category="Advanced",
    )


def test_known_product_names():
    p0 = CATALOG.by_id(0)
    p1 = CATALOG.by_id(1)
    p999 = CATALOG.by_id(999)
    assert p0 is not None and p0["name"] == "Advanced Adapter #0"
    assert p1 is not None and p1["name"] == "Advanced Analyzer #1"
    assert p999 is not None and p999["name"] == "Efficient Hub #999"


def test_last_indexable_product_name():
    last = len(ADJECTIVES) * len(NOUNS) - 1
    product = CATALOG.by_id(last)
    assert product is not None
    assert product["name"] == f"Versatile Hub #{last}"


def test_product_by_id_out_of_range():
    assert CATALOG.by_id(-1) is None
    assert CATALOG.by_id(CATALOG.total_products) is None
    assert CATALOG.by_id(CATALOG.total_products + 5) is None


def test_by_id_is_reproducible():
    a = Catalog(total_products=500).by_id(42)
    b = Catalog(total_products=500).by_id(42)
    assert a == b


def test_by_category_filters_correctly():
    for product in CATALOG.by_category("Compact"):
        assert product["category"] == "Compact"


def test_by_category_unknown_returns_empty():
    assert list(CATALOG.by_category("__unknown__")) == []


def test_iteration_yields_total_products():
    catalog = Catalog(total_products=50)
    products = list(catalog)
    assert len(products) == 50
    assert {p["id"] for p in products} == set(range(50))


def test_next_in_category_skips_to_same_category():
    size_nouns = len(NOUNS)
    assert CATALOG.next_in_category("Advanced", 0) == 1
    assert CATALOG.next_in_category("Basic", size_nouns) == size_nouns + 1


def test_next_in_category_returns_none_at_end():
    last = CATALOG.total_products - 1
    assert CATALOG.next_in_category("Versatile", last) is None


def test_previous_in_category_returns_none_at_start():
    assert CATALOG.previous_in_category("Versatile", 0) is None


def test_previous_in_category_finds_earlier_index():
    assert CATALOG.previous_in_category("Advanced", 1) == 0
    assert CATALOG.previous_in_category("Basic", len(NOUNS) + 1) == len(NOUNS)


def test_previous_in_category_skips_other_categories():
    # 10 is in "Advanced" (10 < len(NOUNS)). "Compact" first appears at 2*len(NOUNS).
    assert CATALOG.previous_in_category("Compact", 10) is None


@pytest.mark.parametrize("category", ADJECTIVES)
def test_every_category_yields_at_least_one_product(category):
    products = list(CATALOG.by_category(category))
    assert products, f"category {category} produced no products"
    assert all(p["category"] == category for p in products)
