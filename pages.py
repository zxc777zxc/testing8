from dataclasses import dataclass
from typing import List, Dict, Optional

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC


class HomePage:
    NAVBAR = (By.ID, "navbarExample")
    FIRST_CARD = (By.CSS_SELECTOR, "#tbodyid .card.h-100")
    FIRST_CARD_TITLE = (By.CSS_SELECTOR, "#tbodyid .card.h-100 .card-title a")
    LAPTOPS = (By.LINK_TEXT, "Laptops")

    def __init__(self, driver, wait, base_url: str):
        self.driver = driver
        self.wait = wait
        self.base_url = base_url

    def open(self):
        self.driver.get(self.base_url)
        self.wait.until(EC.presence_of_element_located(self.NAVBAR))
        self.wait.until(EC.presence_of_element_located(self.FIRST_CARD))

    def filter_laptops(self):
        self.wait.until(EC.element_to_be_clickable(self.LAPTOPS)).click()
        self.wait.until(EC.presence_of_element_located(self.FIRST_CARD))

    def open_first_product(self) -> str:
        el = self.wait.until(EC.element_to_be_clickable(self.FIRST_CARD_TITLE))
        name = el.text.strip()
        el.click()
        return name


class ProductPage:
    ADD_TO_CART = (By.LINK_TEXT, "Add to cart")
    TITLE = (By.CSS_SELECTOR, ".name")

    def __init__(self, driver, wait):
        self.driver = driver
        self.wait = wait

    def add_to_cart_accept_alert(self):
        self.wait.until(EC.element_to_be_clickable(self.ADD_TO_CART)).click()
        alert = self.wait.until(EC.alert_is_present())
        alert.accept()


class CartPage:
    T_BODY = (By.ID, "tbodyid")
    ROWS = (By.CSS_SELECTOR, "#tbodyid > tr")
    TITLES = (By.CSS_SELECTOR, "#tbodyid > tr > td:nth-child(2)")
    PRICES = (By.CSS_SELECTOR, "#tbodyid > tr > td:nth-child(3)")
    TOTAL = (By.ID, "totalp")

    PLACE_ORDER = (By.CSS_SELECTOR, "button.btn.btn-success")
    ORDER_MODAL = (By.ID, "orderModal")
    ORDER_CLOSE = (By.XPATH, "//div[@id='orderModal']//button[contains(.,'Close')]")

    DELETE_LINKS = (By.LINK_TEXT, "Delete")  # их может быть несколько

    def __init__(self, driver, wait, base_url: str):
        self.driver = driver
        self.wait = wait
        self.base_url = base_url

    def open(self):
        self.driver.get(self.base_url + "cart.html")
        self.wait.until(EC.presence_of_element_located(self.T_BODY))

    def wait_for_items(self, min_count: int = 1, timeout: Optional[int] = None):
        if timeout is None:
            self.wait.until(lambda d: len(d.find_elements(*self.ROWS)) >= min_count)
        else:
            from selenium.webdriver.support.ui import WebDriverWait
            WebDriverWait(self.driver, timeout).until(
                lambda d: len(d.find_elements(*self.ROWS)) >= min_count
            )

    def titles(self) -> List[str]:
        return [e.text.strip() for e in self.driver.find_elements(*self.TITLES) if e.text.strip()]

    def prices(self) -> List[int]:
        out = []
        for e in self.driver.find_elements(*self.PRICES):
            t = e.text.strip()
            if t.isdigit():
                out.append(int(t))
        return out

    def place_order_open(self):
        self.wait.until(EC.element_to_be_clickable(self.PLACE_ORDER)).click()
        self.wait.until(EC.visibility_of_element_located(self.ORDER_MODAL))

    def close_order_modal_if_open(self):
        modals = self.driver.find_elements(*self.ORDER_MODAL)
        if not modals:
            return
        cls = modals[0].get_attribute("class") or ""
        if "show" in cls:
            self.driver.find_element(*self.ORDER_CLOSE).click()
            self.wait.until(lambda d: "show" not in d.find_element(*self.ORDER_MODAL).get_attribute("class"))

    def delete_all(self):
        self.close_order_modal_if_open()

        while True:
            links = self.driver.find_elements(*self.DELETE_LINKS)
            if not links:
                break

            link = links[0]
            try:
                self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", link)
                link.click()
            except Exception:
                # fallback: JS click
                self.driver.execute_script("arguments[0].click();", link)

            self.wait.until(lambda d: len(d.find_elements(*self.ROWS)) < len(links))
