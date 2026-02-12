import os
import logging
import pytest
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeoutError

from selenium import webdriver
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.edge.service import Service as EdgeService
from selenium.webdriver.support.ui import WebDriverWait


BASE_URL = "https://www.demoblaze.com/"


def make_logger() -> logging.Logger:
    Path("reports").mkdir(exist_ok=True)
    log_file = os.getenv("LOG_FILE", "reports/execution.log")

    logger = logging.getLogger("demoblaze")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    fh = logging.FileHandler(log_file, encoding="utf-8")
    fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    fh.setFormatter(fmt)
    logger.addHandler(fh)

    logger.info(f"LOG FILE: {Path(log_file).resolve()}")
    return logger


def pytest_addoption(parser):
    parser.addoption("--browser", action="store", default="edge", choices=["edge", "firefox"])
    parser.addoption("--headless", action="store_true", default=False)
    parser.addoption("--timeout", action="store", default="15")
    parser.addoption("--driver-start-timeout", action="store", default="25")


@pytest.fixture(scope="session")
def logger():
    return make_logger()


def _create_edge_driver(headless: bool):
    options = EdgeOptions()
    options.add_argument("--start-maximized")
    if headless:
        options.add_argument("--headless=new")

    local = Path("edgedriver_win64") / "msedgedriver.exe"
    if local.exists():
        service = EdgeService(executable_path=str(local))
        return webdriver.Edge(service=service, options=options)

    return webdriver.Edge(options=options)  # Selenium Manager


def _create_firefox_driver(headless: bool, logger: logging.Logger):
    options = FirefoxOptions()

    os.environ.pop("MOZ_HEADLESS", None)
    if headless:
        options.add_argument("-headless")

    options.add_argument("--width=1400")
    options.add_argument("--height=900")

    local = Path("geckodriver_win64") / "geckodriver.exe"
    if local.exists():
        try:
            service = FirefoxService(executable_path=str(local))
            return webdriver.Firefox(service=service, options=options)
        except OSError as e:
            # WinError 216 = битая/неподходящая версия exe
            if getattr(e, "winerror", None) == 216:
                logger.warning(
                    "Local geckodriver.exe is incompatible with this Windows (WinError 216). "
                    "Falling back to Selenium Manager."
                )
            else:
                raise

    return webdriver.Firefox(options=options)


def _create_driver_with_timeout(browser: str, headless: bool, start_timeout_sec: int, logger: logging.Logger):
    with ThreadPoolExecutor(max_workers=1) as ex:
        if browser == "edge":
            fut = ex.submit(_create_edge_driver, headless)
        else:
            fut = ex.submit(_create_firefox_driver, headless, logger)

        try:
            return fut.result(timeout=start_timeout_sec)
        except FuturesTimeoutError:
            raise RuntimeError(
                f"{browser.upper()} driver start TIMEOUT after {start_timeout_sec}s.\n"
                f"Для Firefox часто причина: Selenium Manager завис на скачивании драйвера.\n"
                f"Решение: скачай geckodriver (win64) и положи в geckodriver_win64/geckodriver.exe."
            )


@pytest.fixture
def driver(request, logger):
    browser = request.config.getoption("--browser")
    headless = request.config.getoption("--headless")
    start_timeout = int(request.config.getoption("--driver-start-timeout"))

    logger.info(f"START DRIVER | browser={browser} | headless={headless}")
    drv = _create_driver_with_timeout(browser, headless, start_timeout, logger)

    drv.set_page_load_timeout(35)
    drv.implicitly_wait(0)

    try:
        if browser == "firefox" and not headless:
            drv.maximize_window()
    except Exception:
        pass

    yield drv

    logger.info("QUIT DRIVER")
    try:
        drv.quit()
    except Exception:
        pass


@pytest.fixture
def wait(driver, request):
    timeout = int(request.config.getoption("--timeout"))
    return WebDriverWait(driver, timeout)


@pytest.fixture
def base_url():
    return BASE_URL


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, "rep_" + rep.when, rep)


@pytest.fixture(autouse=True)
def log_test_result(request, logger):
    yield
    if hasattr(request.node, "rep_call"):
        rep = request.node.rep_call
        logger.info(f"TEST RESULT | {request.node.name} | {rep.outcome.upper()}")
