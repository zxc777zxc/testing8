import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages import HomePage, ProductPage, CartPage


# ---------------- SMOKE TESTS ----------------

@pytest.mark.smoke
def test_open_home(driver, wait, base_url):
    home = HomePage(driver, wait, base_url)
    home.open()
    assert "STORE" in driver.title.upper()


@pytest.mark.smoke
def test_navbar_items_visible(driver, wait, base_url):
    driver.get(base_url)
    wait.until(EC.presence_of_element_located((By.ID, "navbarExample")))
    assert driver.find_element(By.CLASS_NAME, "navbar-brand").is_displayed()
    navbar_items = ["Contact", "About us", "Cart", "Log in", "Sign up"]
    for item in navbar_items:
        assert wait.until(
            EC.presence_of_element_located((By.LINK_TEXT, item))
        )



@pytest.mark.smoke
def test_categories_visible(driver, wait, base_url):
    driver.get(base_url)
    categories = ["Phones", "Laptops", "Monitors"]
    for cat in categories:
        assert wait.until(EC.presence_of_element_located((By.LINK_TEXT, cat)))


@pytest.mark.smoke
def test_filter_laptops(driver, wait, base_url):
    home = HomePage(driver, wait, base_url)
    home.open()
    home.filter_laptops()
    cards = driver.find_elements(By.CSS_SELECTOR, "#tbodyid .card.h-100")
    assert len(cards) > 0


@pytest.mark.smoke
def test_open_product(driver, wait, base_url):
    home = HomePage(driver, wait, base_url)
    home.open()
    name = home.open_first_product()
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".name")))
    assert name.lower() in driver.find_element(By.CSS_SELECTOR, ".name").text.lower()


@pytest.mark.smoke
def test_add_to_cart_alert(driver, wait, base_url):
    home = HomePage(driver, wait, base_url)
    prod = ProductPage(driver, wait)

    home.open()
    home.open_first_product()
    prod.add_to_cart_accept_alert()
    assert True


# ---------------- REGRESSION TESTS ----------------

@pytest.mark.regression
def test_cart_contains_item(driver, wait, base_url):
    home = HomePage(driver, wait, base_url)
    prod = ProductPage(driver, wait)
    cart = CartPage(driver, wait, base_url)

    home.open()
    name = home.open_first_product()
    prod.add_to_cart_accept_alert()

    cart.open()
    cart.wait_for_items(min_count=1)
    assert name in cart.titles()


@pytest.mark.regression
def test_total_equals_price_one_item(driver, wait, base_url):
    home = HomePage(driver, wait, base_url)
    prod = ProductPage(driver, wait)
    cart = CartPage(driver, wait, base_url)

    home.open()
    home.open_first_product()
    prod.add_to_cart_accept_alert()

    cart.open()
    cart.wait_for_items(min_count=1)

    prices = cart.prices()
    total = driver.find_element(*CartPage.TOTAL).text.strip()

    assert len(prices) == 1
    assert total.isdigit()
    assert int(total) == prices[0]


# ---------------- NEGATIVE TESTS ----------------

@pytest.mark.negative
def test_contact_modal_open_close(driver, wait, base_url):
    driver.get(base_url)
    wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Contact"))).click()
    modal = wait.until(EC.visibility_of_element_located((By.ID, "exampleModal")))
    assert modal.is_displayed()
    modal.find_element(By.XPATH, ".//button[text()='Close']").click()


@pytest.mark.negative
def test_login_invalid_credentials(driver, wait, base_url):
    driver.get(base_url)
    wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Log in"))).click()

    wait.until(EC.visibility_of_element_located((By.ID, "logInModal")))
    driver.find_element(By.ID, "loginusername").send_keys("nonexistent_user_999")
    driver.find_element(By.ID, "loginpassword").send_keys("WrongPass!1")
    driver.find_element(By.XPATH, "//button[text()='Log in']").click()

    alert = wait.until(EC.alert_is_present())
    alert.accept()
