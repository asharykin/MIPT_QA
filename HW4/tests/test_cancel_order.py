import allure
import pytest

from pizza_api.constants import UNKNOWN_ORDER_ID
from pizza_api.schemas import ERROR_SCHEMA, ORDER_SCHEMA
from pizza_api.validation import assert_matches

pytestmark = [allure.epic("Pizza API"), allure.feature("Отмена заказа")]

REASON = "Customer changed mind"


@pytest.mark.parametrize("status", ["CREATED", "COOKING"])
@allure.title("Отмена из статуса {status}: 204, причина сохраняется")
def test_cancel_allowed(api, order_at, status):
    order_id = order_at(status)
    response = api.cancel(order_id, REASON)

    assert response.status_code == 204
    assert response.content == b""
    order = api.get(order_id).json()
    assert_matches(order, ORDER_SCHEMA)
    assert order["status"] == "CANCELLED"
    assert order["cancellationReason"] == REASON


@allure.title("Отмена доставленного заказа: 409, статус не меняется")
def test_cancel_delivered_order(api, order_at):
    order_id = order_at("DELIVERED")
    response = api.cancel(order_id, REASON)

    assert response.status_code == 409
    assert_matches(response.json(), ERROR_SCHEMA)
    assert api.get(order_id).json()["status"] == "DELIVERED"


@pytest.mark.parametrize(
    "sent, saved",
    [("  too late  ", "too late"), ("Клиент передумал", "Клиент передумал")],
    ids=["spaces-trimmed", "cyrillic"],
)
@allure.title("Причина отмены сохраняется: {saved}")
def test_reason_is_saved(api, new_order, sent, saved):
    assert api.cancel(new_order["id"], sent).status_code == 204
    assert api.get(new_order["id"]).json()["cancellationReason"] == saved


@allure.title("Повторная отмена с той же причиной: 204")
def test_cancel_twice_same_reason(api, new_order):
    assert api.cancel(new_order["id"], REASON).status_code == 204
    assert api.cancel(new_order["id"], REASON).status_code == 204


@allure.title("Повторная отмена с другой причиной: 409, причина не меняется")
def test_cancel_twice_other_reason(api, new_order):
    assert api.cancel(new_order["id"], REASON).status_code == 204
    response = api.cancel(new_order["id"], "Another reason")

    assert response.status_code == 409
    assert api.get(new_order["id"]).json()["cancellationReason"] == REASON


@pytest.mark.parametrize("reason", [None, "x" * 1001], ids=["missing", "too-long"])
@allure.title("Недопустимая причина: 400, заказ не отменяется")
def test_cancel_invalid_reason(api, new_order, reason):
    response = api.cancel(new_order["id"], reason)

    assert response.status_code == 400
    assert_matches(response.json(), ERROR_SCHEMA)
    assert api.get(new_order["id"]).json()["status"] == "CREATED"


@allure.title("Несуществующий заказ: 404")
def test_cancel_unknown_order(api):
    response = api.cancel(UNKNOWN_ORDER_ID, REASON)
    assert response.status_code == 404
    assert_matches(response.json(), ERROR_SCHEMA)