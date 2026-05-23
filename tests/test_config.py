"""Tests for Settings env parsing."""

from __future__ import annotations

import pytest

from chaotic_shop.config import Settings


def test_from_empty_env_uses_defaults():
    s = Settings.from_env({})
    assert s.category_chaos == 0
    assert s.product_chaos == 0
    assert s.number_of_products == 1000
    assert s.log_level == "INFO"


def test_from_env_parses_integers():
    s = Settings.from_env({"CATEGORY_CHAOS": "3", "PRODUCT_CHAOS": "5", "NUMBER_OF_PRODUCTS": "42"})
    assert (s.category_chaos, s.product_chaos, s.number_of_products) == (3, 5, 42)


def test_from_env_parses_floats():
    s = Settings.from_env({"REVIEW_DELAY_SECONDS": "0.5", "CHECKOUT_DELAY_SECONDS": "0"})
    assert s.review_delay_seconds == 0.5
    assert s.checkout_delay_seconds == 0.0


def test_log_level_is_normalized():
    assert Settings.from_env({"LOG_LEVEL": "debug"}).log_level == "DEBUG"


def test_invalid_int_raises_value_error():
    with pytest.raises(ValueError, match="CATEGORY_CHAOS"):
        Settings.from_env({"CATEGORY_CHAOS": "not-a-number"})


def test_settings_is_frozen():
    s = Settings.from_env({})
    with pytest.raises((AttributeError, TypeError)):
        s.category_chaos = 99  # ty: ignore[invalid-assignment]
