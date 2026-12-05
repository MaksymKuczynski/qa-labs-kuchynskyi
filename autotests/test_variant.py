import os
import re
from playwright.sync_api import Page, expect

USER = os.getenv("SAUCE_USER", "standard_user")
PASSWORD = "secret_sauce"


def login_as_variant_user(page: Page, user: str = USER, password: str = PASSWORD) -> None:
    page.goto("/")
    page.get_by_test_id("username").fill(user)
    page.get_by_test_id("password").fill(password)
    page.get_by_test_id("login-button").click()
    expect(page).to_have_url(re.compile(r"/inventory\.html"))


def test_sort_by_name_z_to_a(page: Page) -> None:
    # Arrange
    login_as_variant_user(page)

    # Act
    page.get_by_test_id("product-sort-container").select_option("za")
    names = page.locator(".inventory_item_name").all_text_contents()

    # Assert
    expected = sorted(names, reverse=True)
    assert names == expected, f"Товари не відсортовані Z-A. Отримано: {names}, очікувалось: {expected}"


def test_product_details_price_matches_catalog(page: Page) -> None:
    # Arrange
    login_as_variant_user(page)
    first_item = page.locator(".inventory_item").first
    item_name = first_item.locator(".inventory_item_name").inner_text()
    catalog_price = first_item.locator(".inventory_item_price").inner_text()

    # Act
    first_item.locator(".inventory_item_name").click()
    details_price = page.locator(".inventory_details_price").inner_text()

    # Assert
    assert details_price == catalog_price, (
        f"Ціна товару '{item_name}' не збігається: у каталозі {catalog_price}, на сторінці товару {details_price}"
    )