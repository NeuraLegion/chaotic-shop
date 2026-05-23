"""Reusable layout fragments used by every page."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from fasthtml.common import A, Header, Li, Nav, Strong, Ul

from chaotic_shop.config import Settings

Crumb = tuple[str, str] | str


def site_header(settings: Settings) -> Any:
    """Top-of-page chaos status bar shared by every route."""
    return Header(
        Nav(
            Ul(Li(Strong("Chaotic Shop"))),
            Ul(
                Li(
                    Strong("Chaos: "),
                    f"category {settings.category_chaos}, "
                    f"product {settings.product_chaos}, "
                    f"products {settings.number_of_products}",
                    _class="chaos-levels",
                ),
            ),
            Ul(Li(A("Home", href="/")), Li(A("Categories", href="/"))),
        ),
    )


def breadcrumbs(crumbs: Sequence[Crumb]) -> Any:
    """Render an ARIA-labelled breadcrumb trail.

    Each crumb is either a ``(label, href)`` tuple (linked) or a bare string
    (the current page, not linked).
    """
    items = []
    for crumb in crumbs:
        if isinstance(crumb, tuple):
            label, href = crumb
            items.append(Li(A(label, href=href)))
        else:
            items.append(Li(crumb))
    return Nav(
        Ul(*items),
        # fasthtml's generated stub mis-types aria-label as Literal["true","false"].
        **{"aria-label": "breadcrumb"},  # ty: ignore[invalid-argument-type]
    )
