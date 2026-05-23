"""HTTP route handlers.

Routes are registered against the FastHTML app defined in
:mod:`chaotic_shop.__init__`. Each handler is a thin adapter that builds a
:class:`core.Catalog` from the current :class:`Settings` and renders FastHTML
elements; no business logic lives here.
"""

from __future__ import annotations

import logging
import time
from typing import Any

from fasthtml.common import (
    H1,
    A,
    Article,
    Aside,
    Div,
    Header,
    Img,
    Li,
    Main,
    Nav,
    P,
    Section,
    Title,
    Titled,
    Ul,
)

import chaotic_shop
from chaotic_shop.components import breadcrumbs, site_header
from chaotic_shop.config import Settings
from chaotic_shop.product_page import product_page
from core import ADJECTIVES, CATEGORIES_DESCRIPTIONS, Catalog

app = chaotic_shop.app
rt = chaotic_shop.rt
logger = logging.getLogger(__name__)


def _settings() -> Settings:
    return chaotic_shop.settings


@app.get("/")
def home() -> Any:
    settings = _settings()
    grid = Div(
        *(
            Article(
                Header(category),
                A(
                    Img(
                        src=f"https://picsum.photos/id/{i}/300/200",
                        _class="center-image",
                    ),
                    href=f"/category/{category}",
                ),
                P(CATEGORIES_DESCRIPTIONS[i]),
                P(A(f"View {category}", href=f"/category/{category}")),
            )
            for i, category in enumerate(ADJECTIVES)
        ),
        _class="grid limited-grid",
    )
    return (
        Title("Chaotic Shop"),
        Main(site_header(settings), Main(grid), _class="container"),
    )


@app.get("/category/{category}")
def category_page(category: str) -> Any:
    settings = _settings()
    catalog = Catalog(total_products=settings.number_of_products)
    products = list(catalog.by_category(category))

    sidebar = Nav(
        Ul(*(Li(A(c, href=f"/category/{c}")) for c in ADJECTIVES)),
        _class="sidebar",
    )
    product_grid = Div(
        *(
            Article(
                Header(product["name"]),
                A(
                    Img(
                        src=f"https://picsum.photos/id/{product['id'] % 1000}/300/200",
                        _class="center-image",
                    ),
                    href=f"/product/{product['id']}",
                ),
                P(product["description"]),
                P(product["price"]),
                A("View", href=f"/product/{product['id']}"),
            )
            for product in products
        ),
        _id="products",
        _class="grid limited-grid",
    )
    return (
        Title(f"Products in {category}"),
        Main(
            site_header(settings),
            Main(
                Aside(sidebar),
                Section(
                    breadcrumbs(
                        [
                            ("Categories", "/"),
                            (category, f"/category/{category}"),
                            f"Products in {category}",
                        ]
                    ),
                    P(f"Explore our wide range of {category} products."),
                    product_grid,
                    _class="container",
                    _id="content",
                    role="document",
                ),
                _class="content-wrapper",
            ),
            _class="container",
        ),
    )


@app.get("/product/{product_id}")
def product(product_id: int) -> Any:
    return product_page(product_id, _settings())


@rt("/submit_review", methods=["POST", "GET"])
def submit_review(
    product_id: int,
    name: str = "",
    review: str = "",
    last_name: str = "",
    email: str = "",
) -> Any:
    settings = _settings()
    logger.info(
        "review submitted",
        extra={
            "product_id": product_id,
            "name": name,
            "has_last_name": bool(last_name),
            "has_email": bool(email),
            "review_length": len(review),
        },
    )
    time.sleep(settings.review_delay_seconds)
    return Titled(
        "Review Submitted",
        Main(
            Div(site_header(settings), _class="container"),
            Div(
                H1("Thank you for your review!"),
                P(f"Review for product {product_id} from {name}: {review}"),
                A("Back to products", href="/"),
                _class="container",
            ),
        ),
    )


@rt("/checkout", methods=["POST"])
def checkout(product_id: int) -> Any:
    settings = _settings()
    logger.info("checkout submitted", extra={"product_id": product_id})
    time.sleep(settings.checkout_delay_seconds)
    return Titled(
        "Checkout Complete",
        Main(
            Div(site_header(settings), _class="container"),
            Div(
                H1("Checkout Complete"),
                P(f"Your checkout for product {product_id} is complete."),
                A("Back to products", href="/"),
                _class="container",
            ),
        ),
    )
