import os
import re
from playwright.sync_api import Page, expect

USER = os.getenv("SAUCE_USER", "standard_user")
PASSWORD = "secret_sauce"

def login(page: Page, user: str = USER, password: str = PASSWORD) -> None:
    page.goto("/")
    page.get_by_test_id("username").fill(user)
    page.get_by_test_id("password").fill(password)
    page.get_by_test_id("login-button").click()

def test_login_opens_catalog(page: Page):
    login(page)
    expect(page).to_have_url(re.compile(r"/inventory\.html"))
    expect(page.locator(".inventory_item")).to_have_count(6)

def test_wrong_password_shows_error(page: Page):
    login(page, password="wrong_password")
    expect(page.get_by_test_id("error")).to_contain_text("do not match")

def test_add_to_cart_updates_badge(page: Page):
    login(page)
    page.get_by_test_id("add-to-cart-sauce-labs-backpack").click()
    expect(page.locator(".shopping_cart_badge")).to_have_text("1")

def test_checkout_completes(page: Page):
    login(page)
    page.get_by_test_id("add-to-cart-sauce-labs-backpack").click()
    page.locator(".shopping_cart_link").click()
    page.get_by_test_id("checkout").click()
    page.get_by_test_id("firstName").fill("Olena")
    page.get_by_test_id("lastName").fill("Koval")
    page.get_by_test_id("postalCode").fill("01001")
    page.get_by_test_id("continue").click()
    page.get_by_test_id("finish").click()
    expect(page.locator(".complete-header")).to_have_text("Thank you for your order!")

def test_sort_by_price_low_to_high(page: Page):
    login(page)
    page.get_by_test_id("product-sort-container").select_option("lohi")
    prices = page.locator(".inventory_item_price").all_text_contents()
    values = [float(p.replace("$", "")) for p in prices]
    assert values == sorted(values), f"Ціни не відсортовані: {values}"