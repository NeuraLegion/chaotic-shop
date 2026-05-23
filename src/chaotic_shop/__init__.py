"""Chaotic Shop — a deterministic, reproducibly-chaotic mock storefront.

This module is intentionally tiny: it instantiates the FastHTML application,
loads runtime :class:`Settings` from the environment, and triggers route
registration as a side effect of importing :mod:`chaotic_shop.routes`. The
``app`` symbol must live here so that ``uvicorn``'s reloader can resolve the
target ``chaotic_shop:app``.
"""

from __future__ import annotations

import logging

from fasthtml.common import Link, fast_app, serve

from chaotic_shop.config import Settings

__all__ = ["Settings", "app", "main", "rt", "settings"]

settings: Settings = Settings.from_env()

app, rt = fast_app(
    hdrs=(Link(rel="stylesheet", href="/assets/styles.css", type="text/css"),),
    pico=True,
    static_path="public",
)

# Route registration as an import side-effect — handlers decorate ``app``/``rt``
# defined above. Import order matters; keep this last.
from chaotic_shop import routes  # noqa: E402, F401


def main() -> None:
    logging.basicConfig(
        level=settings.log_level,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    logging.getLogger(__name__).info(
        "starting chaotic shop",
        extra={
            "category_chaos": settings.category_chaos,
            "product_chaos": settings.product_chaos,
            "number_of_products": settings.number_of_products,
        },
    )
    serve()


if __name__ == "__main__":
    main()
