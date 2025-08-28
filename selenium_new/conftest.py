import os
import pathlib
import time
import pytest
from selenium import webdriver
try:
    import allure  # type: ignore
except Exception:
    allure = None

def pytest_addoption(parser):
    parser.addoption("--headed", action="store_true", help="Run browser in headed mode")
    parser.addoption("--slow", action="store_true", help="Pause between steps to observe UI")
    parser.addoption("--pause-secs", action="store", default="2", help="Seconds to pause when --slow is used")


@pytest.fixture(scope="session")
def headed(request):
    return request.config.getoption("--headed")


@pytest.fixture(scope="session")
def pause_config(request):
    is_slow = request.config.getoption("--slow")
    try:
        pause_secs = float(request.config.getoption("--pause-secs") or 2)
    except Exception:
        pause_secs = 2.0
    return {"enabled": bool(is_slow), "secs": pause_secs}


@pytest.fixture()
def wait(pause_config):
    def _wait(seconds: float | None = None):
        if not pause_config["enabled"]:
            return
        time.sleep(seconds if seconds is not None else pause_config["secs"])
    return _wait


@pytest.fixture()
def screenshot(request, tmp_path_factory):
    """Capture and attach a screenshot to Allure, also save to report/screenshots."""
    def _capture(driver, name: str = "screenshot"):
        timestamp = str(int(time.time() * 1000))
        safe_name = f"{request.node.name}_{name}_{timestamp}".replace("/", "_").replace("\\", "_")
        img_bytes = None
        try:
            img_bytes = driver.get_screenshot_as_png()
        except Exception:
            pass
        # Attach to Allure
        if allure is not None and img_bytes is not None:
            try:
                allure.attach(img_bytes, name=safe_name, attachment_type=allure.attachment_type.PNG)
            except Exception:
                pass
        # Save to disk for reference
        try:
            screenshots_dir = pathlib.Path("report") / "screenshots"
            screenshots_dir.mkdir(parents=True, exist_ok=True)
            if img_bytes is not None:
                (screenshots_dir / f"{safe_name}.png").write_bytes(img_bytes)
        except Exception:
            pass
    return _capture


@pytest.fixture(scope="function")
def driver(headed, request, tmp_path_factory):
    options = webdriver.ChromeOptions()
    options.page_load_strategy = "eager"
    # Always run headed as requested by user
    options.add_argument("--window-size=1920,1080")

    driver = webdriver.Chrome(options=options)
    driver.set_page_load_timeout(25)
    driver.implicitly_wait(10)

    yield driver

    # Capture screenshot on failure
    try:
        failed = hasattr(request.node, "rep_call") and request.node.rep_call.failed
    except Exception:
        failed = False
    if failed:
        screenshots_dir = pathlib.Path("report") / "screenshots"
        screenshots_dir.mkdir(parents=True, exist_ok=True)
        file_safe_name = request.node.name.replace("/", "_").replace("\\", "_")
        screenshot_path = screenshots_dir / f"{file_safe_name}.png"
        try:
            driver.save_screenshot(str(screenshot_path))
            if allure is not None:
                try:
                    allure.attach(
                        driver.get_screenshot_as_png(),
                        name=file_safe_name,
                        attachment_type=allure.attachment_type.PNG,
                    )
                except Exception:
                    pass
        except Exception:
            pass

    driver.quit()


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, "rep_" + rep.when, rep)