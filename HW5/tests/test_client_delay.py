import allure
from playwright.sync_api import expect

from pages.client_delay_page import ClientDelayPage

DELAY_TIMEOUT = 20_000


@allure.feature("Client Side Delay")
def test_result_appears_after_delay(page):
    delay_page = ClientDelayPage(page).open()
    expect(delay_page.result).to_have_count(0)

    delay_page.start_calculation()

    expect(delay_page.result).to_have_text(
        "Data calculated on the client side.", timeout=DELAY_TIMEOUT
    )