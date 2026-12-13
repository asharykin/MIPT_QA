import allure

from pizza_api.constants import NOT_A_UUID, UNKNOWN_ORDER_ID
from pizza_api.schemas import ERROR_SCHEMA, ORDER_SCHEMA, ORDER_SUMMARY_SCHEMA
from pizza_api.validation import assert_matches

pytestmark = [allure.epic("Pizza API"), allure.feature("Получение заказов")]


@allure.title("GET /orders: 200, записи по схеме, новый заказ есть в списке")
def test_list_orders(api, new_order):
    response = api.list_all()

    assert response.status_code == 200
    assert_matches(response.json(), {"type": "array", "items": ORDER_SUMMARY_SCHEMA})
    assert new_order["id"] in [entry["id"] for entry in response.json()]


@allure.title("GET /orders/{id}: 200 и полная структура заказа")
def test_get_order(api, new_order):
    response = api.get(new_order["id"])
    assert response.status_code == 200
    assert_matches(response.json(), ORDER_SCHEMA)


@allure.title("Несуществующий заказ: 404 и тело ошибки")
def test_get_unknown_order(api):
    response = api.get(UNKNOWN_ORDER_ID)
    assert response.status_code == 404
    assert_matches(response.json(), ERROR_SCHEMA)


@allure.title("Некорректный id: 400 и тело ошибки")
def test_get_invalid_id(api):
    response = api.get(NOT_A_UUID)
    assert response.status_code == 400
    assert_matches(response.json(), ERROR_SCHEMA)