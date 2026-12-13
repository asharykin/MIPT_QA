import httpx
import pytest

from pizza_api.builders import valid_order
from pizza_api.constants import STATUS_FLOW
from pizza_api.http_client import ApiClient
from pizza_api.orders_api import OrdersApi
from pizza_api.settings import settings


def pytest_report_header(config):
    return f"API base url: {settings.base_url}"


@pytest.fixture(scope="session")
def api():
    client = ApiClient(settings.base_url, settings.timeout)
    orders = OrdersApi(client)
    try:
        response = orders.list_all()
    except httpx.HTTPError as error:
        pytest.exit(f"{settings.base_url} недоступен: {error}", returncode=2)
    if response.status_code != 200 or "json" not in response.headers.get("content-type", ""):
        pytest.exit(
            f"{settings.base_url} отвечает не как Pizza API (код {response.status_code}). "
            "Проверьте PIZZA_BASE_URL.",
            returncode=2,
        )
    yield orders
    client.close()


@pytest.fixture
def new_order(api):
    response = api.create(valid_order())
    assert response.status_code == 201
    return response.json()


@pytest.fixture
def order_at(api):
    def make(status):
        order_id = api.create(valid_order()).json()["id"]
        if status == "CANCELLED":
            assert api.cancel(order_id, "setup").status_code == 204
        else:
            for step in STATUS_FLOW[1:STATUS_FLOW.index(status) + 1]:
                assert api.set_status(order_id, step).status_code == 200
        return order_id

    return make