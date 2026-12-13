# Pizza API tests

Автотесты REST API учебного приложения [TestProject](https://github.com/NZRV-88/TestProject) (заказ пиццы).
Стек: Python 3.12, pytest, httpx, jsonschema, Faker, Allure.

## Что проверяется

- `POST /orders`: создание заказа, расчёт суммы, зона доставки по индексу, невалидные данные (400)
- `GET /orders`, `GET /orders/{id}`: список и один заказ, 404 для неизвестного id, 400 для некорректного id
- `PATCH /orders/{id}/status`: полный путь заказа по статусам, недопустимые переходы (409), некорректные значения (400)
- `DELETE /orders/{id}?reason=`: отмена заказа, сохранение причины, повторная отмена, ограничения по статусу и причине
- `DELETE /orders/{id}/remove?reason=`: полное удаление заказа

В каждом тесте проверяются статус-код, структура ответа (JSON-схема) и бизнес-данные. Итого 40 тестов: 38 проходят, 2 помечены `xfail` как известные дефекты приложения.

## Структура

```
pizza_api/
  settings.py     адрес приложения и таймаут (переменные PIZZA_BASE_URL, PIZZA_TIMEOUT)
  http_client.py  обёртка над httpx, каждый запрос попадает в Allure как шаг с вложениями
  orders_api.py   методы по эндпоинтам /orders
  builders.py     генерация тестовых данных (Faker) и расчёт ожидаемой цены
  schemas.py      JSON-схемы заказа, краткой записи списка и ошибки
  validation.py   проверка ответа по схеме
  constants.py    путь заказа по статусам, недопустимые переходы, служебные значения
tests/
  conftest.py     фикстуры: клиент, новый заказ, заказ в нужном статусе
  test_*.py       тесты по эндпоинтам
docs/             скриншоты Allure-отчёта
```

## Запуск приложения

Нужен Docker.

```
git clone https://github.com/NZRV-88/TestProject.git
cd TestProject
docker compose up --build
```

Приложение будет на http://localhost:8080, Swagger: http://localhost:8080/swagger-ui/index.html

## Запуск тестов

В другом терминале, в папке этого проекта (Windows PowerShell):

```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
pytest
```

Если приложение работает по другому адресу, задайте `PIZZA_BASE_URL`, например `$env:PIZZA_BASE_URL="http://localhost:9090"`.

## Allure-отчёт

Нужен установленный Allure Commandline.

```
allure serve allure-results
```

![Allure report](docs/allure-report.png)

## Известные дефекты приложения (xfail)

- `POST /orders` с нечитаемым телом (например, оборванный JSON) возвращает 500 вместо 400.
- `PATCH /orders/{id}/status` с `{"status": null}` возвращает 500 (в `ChangeOrderStatusCommand` стоит `requireNonNull`) вместо 400.