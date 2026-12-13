# Тесты UI Test Automation Playground

Сайт: http://www.uitestingplayground.com
Стек: Python, pytest, Playwright, Allure.

## Проверки

- Sample App: вход с верным паролем, с неверным паролем и без имени
- Client Side Delay: ожидание результата, который появляется с задержкой
- Click: настоящий клик мышью принимается, клик из JavaScript игнорируется

## Паттерны

- Page Object: локаторы и действия каждой страницы лежат в `pages/`
- Наследование от `BasePage`
- Параметризация в тесте входа

## Запуск

```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m playwright install chromium
pytest
```

Чтобы видеть браузер: `pytest --headed`.

## Отчёт

Нужен Allure Commandline: `allure serve allure-results`

![Отчёт Allure](docs/allure-report.png)