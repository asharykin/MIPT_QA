import allure
import pytest

from pizza_api.constants import INVALID_TRANSITIONS, NOT_A_UUID, STATUS_FLOW, UNKNOWN_ORDER_ID
from pizza_api.schemas import ERROR_SCHEMA, ORDER_SCHEMA
from pizza_api.validation import assert_matches

pytestmark = [allure.epic("Pizza API"), allure.feature("Смена статуса")]


@allure.title("Заказ проходит все статусы от CREATED до DELIVERED")
def test_full_order_flow(api, new_order):
    for status in STATUS_FLOW[1:]:
        response = api.set_status(new_order["id"], status)

        assert response.status_code == 200
        assert_matches(response.json(), ORDER_SCHEMA)
        assert response.json()["status"] == status
    assert api.get(new_order["id"]).json()["status"] == "DELIVERED"


@pytest.mark.parametrize(
    "src, dst", INVALID_TRANSITIONS, ids=[f"{a}->{b}" for a, b in INVALID_TRANSITIONS]
)
@allure.title("Недопустимый переход {src} -> {dst}: 409, статус не меняется")
def test_invalid_transition(api, order_at, src, dst):
    order_id = order_at(src)
    response = api.set_status(order_id, dst)

    assert response.status_code == 409
    assert_matches(response.json(), ERROR_SCHEMA)
    assert api.get(order_id).json()["status"] == src


@pytest.mark.parametrize("value", ["SHIPPED", "   "], ids=["unknown", "blank"])
@allure.title("Недопустимое значение статуса: 400, статус не меняется")
def test_bad_status_value(api, new_order, value):
    response = api.set_status(new_order["id"], value)

    assert response.status_code == 400
    assert_matches(response.json(), ERROR_SCHEMA)
    assert api.get(new_order["id"]).json()["status"] == "CREATED"


@allure.title("Несуществующий заказ: 404")
def test_change_status_unknown_order(api):
    response = api.set_status(UNKNOWN_ORDER_ID, "PAID")
    assert response.status_code == 404
    assert_matches(response.json(), ERROR_SCHEMA)


@allure.title("Некорректный id заказа: 400")
def test_change_status_invalid_id(api):
    response = api.set_status(NOT_A_UUID, "PAID")
    assert response.status_code == 400
    assert_matches(response.json(), ERROR_SCHEMA)


@pytest.mark.xfail(reason="Дефект: status=null даёт 500 (NPE в ChangeOrderStatusCommand)", strict=False)
@allure.title("status = null должен давать 400")
def test_null_status(api, new_order):
    assert api.set_status(new_order["id"], None).status_code == 400