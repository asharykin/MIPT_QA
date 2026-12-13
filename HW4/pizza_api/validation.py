import allure
from jsonschema import Draft202012Validator


def assert_matches(instance, schema) -> None:
    with allure.step("Проверка структуры ответа по JSON-схеме"):
        errors = sorted(
            Draft202012Validator(schema).iter_errors(instance),
            key=lambda e: [str(p) for p in e.path],
        )
        details = "; ".join(
            f"{'/'.join(str(p) for p in e.path) or '<root>'}: {e.message}" for e in errors
        )
        assert not errors, details