"""HTTP-level smoke tests for the FastHTML application.

The app is exercised in-process through Starlette's :class:`TestClient` —
no real server is needed.
"""

from __future__ import annotations

import os
from collections.abc import Iterator

import pytest
from starlette.testclient import TestClient

# Settings is read from the env at import time, so make sure the long
# review/checkout delays don't slow these tests down.
os.environ.setdefault("REVIEW_DELAY_SECONDS", "0")
os.environ.setdefault("CHECKOUT_DELAY_SECONDS", "0")
os.environ.setdefault("CATEGORY_CHAOS", "3")
os.environ.setdefault("PRODUCT_CHAOS", "2")


@pytest.fixture(scope="module")
def client() -> Iterator[TestClient]:
    import chaotic_shop

    with TestClient(chaotic_shop.app) as c:
        yield c


def test_home_renders(client: TestClient):
    response = client.get("/")
    assert response.status_code == 200
    assert "Chaotic Shop" in response.text


def test_category_page_renders(client: TestClient):
    response = client.get("/category/Advanced")
    assert response.status_code == 200
    assert "Advanced" in response.text


def test_product_page_renders(client: TestClient):
    response = client.get("/product/5")
    assert response.status_code == 200
    assert "#5" in response.text


def test_product_page_handles_missing_product(client: TestClient):
    response = client.get("/product/999999")
    assert response.status_code == 200
    assert "Product not found" in response.text


def test_submit_review(client: TestClient):
    response = client.post(
        "/submit_review",
        data={"product_id": "5", "name": "Anatol", "review": "Great"},
    )
    assert response.status_code == 200
    assert "Thank you" in response.text


def test_checkout(client: TestClient):
    response = client.post("/checkout", data={"product_id": "5"})
    assert response.status_code == 200
    assert "Checkout Complete" in response.text
