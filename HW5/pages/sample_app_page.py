from pages.base_page import BasePage


class SampleAppPage(BasePage):
    url = "/sampleapp"

    def __init__(self, page):
        super().__init__(page)
        self.username = page.locator("input[name='UserName']")
        self.password = page.locator("input[name='Password']")
        self.login_button = page.locator("#login")
        self.status = page.locator("#loginstatus")

    def login(self, username, password):
        self.username.fill(username)
        self.password.fill(password)
        self.login_button.click()