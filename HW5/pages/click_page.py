from pages.base_page import BasePage


class ClickPage(BasePage):
    url = "/click"

    def __init__(self, page):
        super().__init__(page)
        self.button = page.locator("#badButton")

    def click_with_mouse(self):
        self.button.click()

    def click_with_script(self):
        self.button.evaluate("button => button.click()")