import allure
import httpx


class ApiClient:

    def __init__(self, base_url: str, timeout: float):
        self._http = httpx.Client(base_url=base_url, timeout=timeout)

    def request(self, method: str, path: str, **kwargs) -> httpx.Response:
        with allure.step(f"{method} {path}"):
            response = self._http.request(method, path, **kwargs)
            self._attach(response)
            return response

    def close(self) -> None:
        self._http.close()

    @staticmethod
    def _attach(response: httpx.Response) -> None:
        req = response.request
        req_body = req.content.decode("utf-8") if req.content else ""
        allure.attach(
            f"{req.method} {req.url}\n\n{req_body}",
            name="request",
            attachment_type=allure.attachment_type.TEXT,
        )
        allure.attach(
            f"{response.status_code} {response.reason_phrase}\n\n{response.text}",
            name="response",
            attachment_type=allure.attachment_type.TEXT,
        )