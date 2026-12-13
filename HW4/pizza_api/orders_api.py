import httpx

from pizza_api.http_client import ApiClient


class OrdersApi:

    def __init__(self, client: ApiClient):
        self._client = client

    def create(self, payload: dict) -> httpx.Response:
        return self._client.request("POST", "/orders", json=payload)

    def create_raw(self, raw_body: str) -> httpx.Response:
        return self._client.request(
            "POST", "/orders", content=raw_body,
            headers={"Content-Type": "application/json"},
        )

    def get(self, order_id: str) -> httpx.Response:
        return self._client.request("GET", f"/orders/{order_id}")

    def list_all(self) -> httpx.Response:
        return self._client.request("GET", "/orders")

    def set_status(self, order_id: str, status) -> httpx.Response:
        return self._client.request(
            "PATCH", f"/orders/{order_id}/status", json={"status": status}
        )

    def cancel(self, order_id: str, reason: str | None = None) -> httpx.Response:
        params = None if reason is None else {"reason": reason}
        return self._client.request("DELETE", f"/orders/{order_id}", params=params)

    def remove(self, order_id: str, reason: str | None = None) -> httpx.Response:
        params = None if reason is None else {"reason": reason}
        return self._client.request("DELETE", f"/orders/{order_id}/remove", params=params)
    def set_status_raw(self, order_id: str, raw_body: str) -> httpx.Response:
        return self._client.request(
            "PATCH", f"/orders/{order_id}/status", content=raw_body,
            headers={"Content-Type": "application/json"},
        )