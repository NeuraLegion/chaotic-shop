"""Runtime configuration loaded from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Settings:
    """Application settings.

    Attributes:
        category_chaos: Per-category mutation count. Every product in a category
            receives the same mutations, so categories diverge from each other.
        product_chaos: Per-product mutation count layered on top of category
            chaos so products within a category drift.
        number_of_products: Size of the generated catalog.
        review_delay_seconds: Simulated latency for the POST /submit_review
            handler.
        checkout_delay_seconds: Simulated latency for the POST /checkout
            handler.
        log_level: Standard library logging level name.
    """

    category_chaos: int = 0
    product_chaos: int = 0
    number_of_products: int = 1000
    review_delay_seconds: float = 4.0
    checkout_delay_seconds: float = 4.0
    log_level: str = "INFO"

    @classmethod
    def from_env(cls, env: dict[str, str] | None = None) -> Settings:
        """Build settings from a mapping (defaults to ``os.environ``)."""
        env = env if env is not None else dict(os.environ)
        defaults = cls()
        return cls(
            category_chaos=_int(env, "CATEGORY_CHAOS", defaults.category_chaos),
            product_chaos=_int(env, "PRODUCT_CHAOS", defaults.product_chaos),
            number_of_products=_int(env, "NUMBER_OF_PRODUCTS", defaults.number_of_products),
            review_delay_seconds=_float(env, "REVIEW_DELAY_SECONDS", defaults.review_delay_seconds),
            checkout_delay_seconds=_float(
                env, "CHECKOUT_DELAY_SECONDS", defaults.checkout_delay_seconds
            ),
            log_level=env.get("LOG_LEVEL", defaults.log_level).upper(),
        )


def _int(env: dict[str, str], key: str, default: int) -> int:
    raw = env.get(key)
    if raw is None or raw == "":
        return default
    try:
        return int(raw)
    except ValueError as exc:
        raise ValueError(f"Environment variable {key}={raw!r} is not an integer") from exc


def _float(env: dict[str, str], key: str, default: float) -> float:
    raw = env.get(key)
    if raw is None or raw == "":
        return default
    try:
        return float(raw)
    except ValueError as exc:
        raise ValueError(f"Environment variable {key}={raw!r} is not a number") from exc
