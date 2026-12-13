import re

import allure
from playwright.sync_api import expect

from pages.click_page import ClickPage

CLICKED = re.compile("btn-success")


@allure.feature("Click")
def test_mouse_click_is_accepted(page):
    click_page = ClickPage(page).open()
    click_page.click_with_mouse()
    expect(click_page.button).to_have_class(CLICKED)


@allure.feature("Click")
def test_script_click_is_ignored(page):
    click_page = ClickPage(page).open()
    click_page.click_with_script()
    expect(click_page.button).not_to_have_class(CLICKED)