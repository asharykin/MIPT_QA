import allure

from pizza_api.schemas import ERROR_SCHEMA
from pizza_api.validation import assert_matches

pytestmark = [allure.epic("Pizza API"), allure.feature("Удаление заказа")]

REASON = "Created by mistake"


@allure.title("Удаление заказа: 204, заказ пропадает из GET и из списка")
def test_remove_order(api, new_order):
    response = api.remove(new_order["id"], REASON)

    assert response.status_code == 204
    assert response.content == b""
    assert api.get(new_order["id"]).status_code == 404
    assert new_order["id"] not in [e["id"] for e in api.list_all().json()]


@allure.title("Повторное удаление: 404")
def test_remove_twice(api, new_order):
    assert api.remove(new_order["id"], REASON).status_code == 204
    response = api.remove(new_order["id"], REASON)

    assert response.status_code == 404
    assert_matches(response.json(), ERROR_SCHEMA)


@allure.title("Удаление доставленного заказа: 409, заказ остаётся")
def test_remove_delivered_order(api, order_at):
    order_id = order_at("DELIVERED")
    response = api.remove(order_id, REASON)

    assert response.status_code == 409
    assert_matches(response.json(), ERROR_SCHEMA)
    assert api.get(order_id).json()["status"] == "DELIVERED"