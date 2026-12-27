# Зрізи Mini Issue Tracker

## A. Створення й читання
- Код (app/): schemas.py, services.py, routes.py, database.py
- Тести (tests/): conftest.py, test_issues.py
- Читати: docs/api-contract.md — POST /issues, GET /issues, GET /issues/{id}
- Критерії: docs/requirements.md — US-01 AC-01-01/02, US-02 AC-02-01/02, US-07 AC-07-01/02
- Сценарії: T01, T02, T03, T13

## B. Зміни й стани
- Перевірити повторним GET увесь запис після відхиленого змішаного PATCH, а після забороненого переходу — фактичний статус.
- Код (app/): schemas.py, services.py, routes.py
- Тести (tests/): test_issues.py
- Читати: docs/api-contract.md — правила PATCH; переходи статусів
- Критерії: docs/requirements.md — US-03 AC-03-01/02, US-04 AC-04-01/02, US-05 AC-05-01/02
- Сценарії: T07, T08, T09, T10, T14

## C. Коментарі
- Код (app/): schemas.py, services.py, routes.py
- Тести (tests/): test_comments.py
- Читати: docs/api-contract.md — POST і GET /issues/{id}/comments
- Критерії: docs/requirements.md — US-06 AC-06-01/02
- Сценарії: T11, T12

## D. Фільтри
- Код (app/): schemas.py, services.py, routes.py
- Тести (tests/): test_issues.py
- Читати: docs/api-contract.md — GET /issues, параметри status і priority
- Критерії: docs/requirements.md — US-02 AC-02-01/02
- Сценарії: T04, T05, T06

## E. Рекомендація FR-08
- Контракт docs/api-contract.md §ЛР4, POST /issues/{id}/triage, docs/requirements.md US-08 AC-08-01–03.
- Дозволено app/triage.py, app/provider.py, app/routes.py, app/main.py, tests/test_triage.py. Тест правильного формату з хибними мітками змінює лише tests/test_triage.py.
- Перевірити потребу перегляду, незмінність запису й коментарів, обмеження викликів, fallback та картки. Не передавати еталони класифікатору.
