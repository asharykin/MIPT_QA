import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    base_url: str
    timeout: float


def load_settings() -> Settings:
    return Settings(
        base_url=os.getenv("PIZZA_BASE_URL", "http://localhost:8080"),
        timeout=float(os.getenv("PIZZA_TIMEOUT", "10")),
    )


settings = load_settings()