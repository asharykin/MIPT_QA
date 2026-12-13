from decimal import Decimal

from faker import Faker

fake = Faker()

PRICES = {"SMALL": Decimal("8.00"), "MEDIUM": Decimal("10.00"), "LARGE": Decimal("12.00")}


def valid_order(postcode="20000", items=None):
    if items is None:
        items = [("MEDIUM", 1)]
    return {
        "address": {
            "city": fake.city(),
            "street": fake.street_name(),
            "house": str(fake.random_int(1, 200)),
            "apartment": str(fake.random_int(1, 300)),
            "postcode": postcode,
        },
        "items": [{"name": fake.word(), "size": size, "qty": qty} for size, qty in items],
    }


def total_price(order: dict) -> Decimal:
    return sum((PRICES[i["size"]] * i["qty"] for i in order["items"]), Decimal("0"))