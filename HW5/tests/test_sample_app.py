import allure
import pytest
from playwright.sync_api import expect

from pages.sample_app_page import SampleAppPage

ERROR = "Invalid username/password"


@allure.feature("Sample App")
@pytest.mark.parametrize(
    "username, password, message",
    [
        ("student", "pwd", "Welcome, student!"),
        ("student", "wrong", ERROR),
        ("", "pwd", ERROR),
    ],
    ids=["valid", "wrong-password", "empty-username"],
)
def test_login(page, username, password, message):
    sample_app = SampleAppPage(page).open()
    sample_app.login(username, password)
    expect(sample_app.status).to_have_text(message)