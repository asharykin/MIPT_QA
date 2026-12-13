from decimal import Decimal

import allure
import pytest

from pizza_api.builders import total_price, valid_order
from pizza_api.schemas import ERROR_SCHEMA, ORDER_SCHEMA
from pizza_api.validation import assert_matches

pytestmark = [allure.epic("Pizza API"), allure.feature("Создание заказа")]


@allure.title("Валидный заказ: 201, Location, структура и содержимое ответа")
def test_create_valid_order(api):
    payload = valid_order()
    response = api.create(payload)

    assert response.status_code == 201
    order = response.json()
    assert_matches(order, ORDER_SCHEMA)
    assert response.headers["Location"].endswith("/orders/" + order["id"])
    assert order["status"] == "CREATED"
    assert order["address"] == payload["address"]
    assert order["items"] == payload["items"]
    assert order["cancellationReason"] is None


@allure.title("Созданный заказ доступен по id")
def test_created_order_is_retrievable(api, new_order):
    response = api.get(new_order["id"])
    assert response.status_code == 200
    assert response.json() == new_order


@pytest.mark.parametrize(
    "lines",
    [[("MEDIUM", 2)], [("SMALL", 1), ("MEDIUM", 1), ("LARGE", 1)]],
    ids=["medium-x2", "mixed"],
)
@allure.title("Итоговая сумма = цена размера * количество")
def test_total_price(api, lines):
    payload = valid_order(items=lines)
    response = api.create(payload)

    assert response.status_code == 201
    order = response.json()
    assert Decimal(str(order["totalAmount"])) == total_price(payload)
    assert order["currency"] == "EUR"


@pytest.mark.parametrize("postcode, zone", [("10001", "CENTER"), ("20000", "OUTSKIRTS")])
@allure.title("Индекс {postcode} -> зона {zone}")
def test_delivery_zone(api, postcode, zone):
    response = api.create(valid_order(postcode=postcode))
    assert response.status_code == 201
    assert response.json()["deliveryZone"] == zone


INVALID_ORDERS = {
    "no-address": lambda o: o.pop("address"),
    "empty-items": lambda o: o.update(items=[]),
    "city-blank": lambda o: o["address"].update(city="   "),
    "item-size-unknown": lambda o: o["items"][0].update(size="HUGE"),
    "item-qty-zero": lambda o: o["items"][0].update(qty=0),
    "item-qty-negative": lambda o: o["items"][0].update(qty=-1),
}


@pytest.mark.parametrize("break_order", INVALID_ORDERS.values(), ids=INVALID_ORDERS.keys())
@allure.title("Невалидный заказ: 400 и тело ошибки")
def test_create_invalid_order(api, break_order):
    payload = valid_order()
    break_order(payload)
    response = api.create(payload)

    assert response.status_code == 400
    assert_matches(response.json(), ERROR_SCHEMA)
    assert response.json()["path"] == "/orders"


@pytest.mark.xfail(reason="Дефект: нечитаемое тело запроса даёт 500 вместо 400", strict=False)
@allure.title("Оборванный JSON должен давать 400")
def test_create_malformed_body(api):
    assert api.create_raw('{"address": ').status_code == 400