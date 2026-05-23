"""Renderer for ``GET /product/{id}``.

The function is a pure mapping from ``(product_id, settings)`` to FastHTML
elements. All state (catalog, mutation skeleton) is constructed locally so the
renderer is trivial to test in isolation.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from fasthtml.common import (
    H1,
    H2,
    A,
    Aside,
    Div,
    Form,
    Img,
    Input,
    Label,
    Li,
    Main,
    Nav,
    P,
    Section,
    Strong,
    Textarea,
    Title,
    Ul,
)

from chaotic_shop.components import breadcrumbs, site_header
from chaotic_shop.config import Settings
from core import ADJECTIVES, Catalog, Product
from core.skeleton import Section as PageSection
from core.skeleton import Skeleton


def product_page(product_id: int, settings: Settings) -> Any:
    catalog = Catalog(total_products=settings.number_of_products)
    product = catalog.by_id(product_id)
    if product is None:
        return _not_found(settings)

    skeleton = Skeleton(
        chaos_degree=settings.category_chaos,
        category=product["category"],
        product_chaos=settings.product_chaos,
        product_id=product_id,
    )
    return _found(product, skeleton, catalog, settings)


def _found(product: Product, skeleton: Skeleton, catalog: Catalog, settings: Settings) -> Any:
    category = product["category"]
    next_id = catalog.next_in_category(category, product["id"])
    previous_id = catalog.previous_in_category(category, product["id"])

    renderers = _section_renderers(product, skeleton, next_id, previous_id)
    content = [renderers[section]() for section in skeleton.sections if section in renderers]

    return (
        Title(product["name"]),
        Main(
            Div(site_header(settings), _class="container"),
            Div(
                Aside(_category_sidebar()),
                Section(
                    breadcrumbs(
                        [
                            ("Categories", "/"),
                            (category, f"/category/{category}"),
                            product["name"],
                        ]
                    ),
                    P(category),
                    *content,
                    _class="main-content centered container",
                ),
                _class="container content-wrapper",
            ),
        ),
    )


def _not_found(settings: Settings) -> Any:
    return (
        Title("Product not found"),
        Main(
            Div(site_header(settings), _class="container"),
            Div(
                H1("Product not found"),
                A("Back to products", href="/"),
                _class="container",
            ),
        ),
    )


def _category_sidebar() -> Any:
    return Nav(
        Ul(*(Li(A(c, href=f"/category/{c}")) for c in ADJECTIVES)),
        _class="sidebar",
    )


def _section_renderers(
    product: Product,
    skeleton: Skeleton,
    next_id: int | None,
    previous_id: int | None,
) -> dict[PageSection, Callable[[], Any]]:
    """Map each page section to a zero-arg callable that renders its DOM."""

    def render_description() -> Any:
        return P(
            product["description"],
            _class="product-description",
            id=skeleton.section_id(PageSection.DESCRIPTION),
        )

    def render_back_to_products() -> Any:
        return Div(
            A("Back to products", href="/", _class="navigation-button"),
            _class="back-to-products",
            id=skeleton.section_id(PageSection.BACK_TO_PRODUCTS),
        )

    def render_leave_review() -> Any:
        optional_fields: list[Any] = []
        if skeleton.last_name:
            optional_fields.append(
                Div(Label("Last Name:"), Input(type="text", name="last_name", required=True))
            )
        if skeleton.email:
            optional_fields.append(
                Div(Label("Email:"), Input(type="email", name="email", required=True))
            )
        return Div(
            H2("Leave a Review"),
            Form(
                Input(type="hidden", name="product_id", value=product["id"]),
                Div(Label("Name:"), Input(type="text", name="name", required=True)),
                *optional_fields,
                Div(Label("Review:"), Textarea(name="review", required=True)),
                Div(
                    Input(
                        type="submit",
                        value=skeleton.leave_review_text or "Submit",
                    )
                ),
                method="post",
                action="/submit_review",
            ),
            _class="leave-review container",
            id=skeleton.section_id(PageSection.LEAVE_REVIEW),
        )

    def render_checkout() -> Any:
        return Div(
            Form(
                Input(type="hidden", name="product_id", value=product["id"]),
                Div(Input(type="submit", value=skeleton.checkout_text or "Checkout")),
                method="post",
                action="/checkout",
            ),
            _class="container checkout",
            id=skeleton.section_id(PageSection.CHECKOUT),
        )

    def render_navigation() -> Any:
        prev_link = A("Previous", href=f"/product/{previous_id}") if previous_id is not None else ""
        next_link = A("Next", href=f"/product/{next_id}") if next_id is not None else ""
        return Nav(
            Ul(
                Li(prev_link, _class="navigation-left"),
                Li(next_link, _class="navigation-right"),
                _class="navigation-previous-next",
            ),
            _class="navigation",
            id=skeleton.section_id(PageSection.NAVIGATION),
        )

    def render_price() -> Any:
        return P(
            Strong(product["price"]),
            _class="product-price",
            id=skeleton.section_id(PageSection.PRICE),
        )

    def render_image() -> Any:
        return Img(
            src=f"https://picsum.photos/id/{product['id'] % 1000}/300/200",
            id=skeleton.section_id(PageSection.IMAGE),
            _class="product-image",
        )

    return {
        PageSection.DESCRIPTION: render_description,
        PageSection.BACK_TO_PRODUCTS: render_back_to_products,
        PageSection.LEAVE_REVIEW: render_leave_review,
        PageSection.CHECKOUT: render_checkout,
        PageSection.NAVIGATION: render_navigation,
        PageSection.PRICE: render_price,
        PageSection.IMAGE: render_image,
    }
