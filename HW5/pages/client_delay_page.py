from pages.base_page import BasePage


class ClientDelayPage(BasePage):
    url = "/clientdelay"

    def __init__(self, page):
        super().__init__(page)
        self.start_button = page.locator("#ajaxButton")
        self.result = page.locator("#content .bg-success")

    def start_calculation(self):
        self.start_button.click()