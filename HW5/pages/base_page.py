class BasePage:
    url = ""

    def __init__(self, page):
        self.page = page

    def open(self):
        self.page.goto(self.url)
        return self