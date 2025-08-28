import allure
import pytest

@allure.feature("Login Feature")
@allure.story("Valid Login")
def test_valid_login(driver, wait, screenshot):
    from pages.login_page import LoginPage
    login_page = LoginPage(driver)
    login_page.open("https://www.saucedemo.com/")
    wait()
    screenshot(driver, "opened_login")
    with allure.step("Login with valid credentials"):
        login_page.login("standard_user", "secret_sauce")
        wait()
        screenshot(driver, "after_login_click")
    with allure.step("Verify login success"):
        assert "inventory" in driver.current_url
        wait()
        screenshot(driver, "on_inventory")


@allure.story("Invalid Login - Wrong Password")
def test_invalid_password(driver, wait, screenshot):
    from pages.login_page import LoginPage
    login_page = LoginPage(driver)
    login_page.open("https://www.saucedemo.com/")
    wait()
    screenshot(driver, "opened_login")
    with allure.step("Login with wrong password"):
        login_page.login("standard_user", "wrongpass")
        wait()
        screenshot(driver, "after_login_click")
    with allure.step("Verify error message shown"):
        # Replace with real locator/assertion once app is known
        assert "Epic sadface" in driver.page_source
        wait()
        screenshot(driver, "error_message")


if __name__ == "__main__":
    import sys
    import pytest as _pytest
    sys.exit(_pytest.main([__file__, "-vv", "-s"]))


@allure.story("Invalid Login - Empty Credentials")
def test_empty_credentials(driver, wait, screenshot):
    from pages.login_page import LoginPage
    login_page = LoginPage(driver)
    login_page.open("https://www.saucedemo.com/")
    wait()
    screenshot(driver, "opened_login")
    with allure.step("Click login with empty fields"):
        login_page.click_login()
        wait()
        screenshot(driver, "after_empty_login")
    with allure.step("Verify validation message"):
        assert "Epic sadface" in driver.page_source
        wait()
        screenshot(driver, "error_message")
