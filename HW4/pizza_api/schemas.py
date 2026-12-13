UUID_PATTERN = r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$"
STATUSES = ["CREATED", "PAID", "COOKING", "OUT_FOR_DELIVERY", "DELIVERED", "CANCELLED"]
ZONES = ["CENTER", "OUTSKIRTS"]

ADDRESS_SCHEMA = {
    "type": "object",
    "required": ["city", "street", "house", "apartment", "postcode"],
    "properties": {
        "city": {"type": "string", "minLength": 1},
        "street": {"type": "string", "minLength": 1},
        "house": {"type": "string", "minLength": 1},
        "apartment": {"type": ["string", "null"]},
        "postcode": {"type": "string", "minLength": 1},
    },
    "additionalProperties": False,
}

ITEM_SCHEMA = {
    "type": "object",
    "required": ["name", "size", "qty"],
    "properties": {
        "name": {"type": "string", "minLength": 1},
        "size": {"enum": ["SMALL", "MEDIUM", "LARGE"]},
        "qty": {"type": "integer", "minimum": 1},
    },
    "additionalProperties": False,
}

ORDER_SCHEMA = {
    "type": "object",
    "required": ["id", "address", "items", "status", "totalAmount",
                 "currency", "deliveryZone", "cancellationReason"],
    "properties": {
        "id": {"type": "string", "pattern": UUID_PATTERN},
        "address": ADDRESS_SCHEMA,
        "items": {"type": "array", "minItems": 1, "items": ITEM_SCHEMA},
        "status": {"enum": STATUSES},
        "totalAmount": {"type": "number", "minimum": 0},
        "currency": {"const": "EUR"},
        "deliveryZone": {"enum": ZONES},
        "cancellationReason": {"type": ["string", "null"]},
    },
    "additionalProperties": False,
}

ORDER_SUMMARY_SCHEMA = {
    "type": "object",
    "required": ["id", "status", "totalAmount", "currency", "deliveryZone"],
    "properties": {
        "id": {"type": "string", "pattern": UUID_PATTERN},
        "status": {"enum": STATUSES},
        "totalAmount": {"type": "number", "minimum": 0},
        "currency": {"const": "EUR"},
        "deliveryZone": {"enum": ZONES},
    },
    "additionalProperties": False,
}

ERROR_SCHEMA = {
    "type": "object",
    "required": ["timestamp", "status", "error", "message", "path"],
    "properties": {
        "timestamp": {"type": "string"},
        "status": {"type": "integer"},
        "error": {"type": "string"},
        "message": {"type": ["string", "null"]},
        "path": {"type": "string"},
    },
    "additionalProperties": False,
}