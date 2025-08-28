from selenium.webdriver.common.by import By
from pages.base_page import BasePage

class LoginPage(BasePage):
    # Using SauceDemo demo app locators
    USERNAME_INPUT = (By.ID, "user-name")
    PASSWORD_INPUT = (By.ID, "password")
    LOGIN_BUTTON = (By.ID, "login-button")

    def enter_username(self, username):
        self.wait_for_visible(self.USERNAME_INPUT).send_keys(username)

    def enter_password(self, password):
        self.wait_for_visible(self.PASSWORD_INPUT).send_keys(password)

    def click_login(self):
        self.wait_for_visible(self.LOGIN_BUTTON).click()

    def login(self, username, password):
        self.enter_username(username)
        self.enter_password(password)
        self.click_login()