# HTTP / JSON · v1

Контракт полів, матриця, D1–D5 та [PATCH](requirements.md) є нормативними. id у path — додатне ціле у діапазоні SQLite. Необов’язкові параметри запиту працюють за точним регістром. Масиви впорядковані за D2. Якщо в таблиці немає body або query, вони не потрібні.

Операція | Вхід | Вихід | Помилки
---|---|---|---
GET /health | — | 200 {"status":"ok"} | —
GET /users | — | 200 User[] | —
POST /issues | title, опційно description, priority, assignee_id | 201 Issue | 422
GET /issues | query status?, priority? | 200 Issue[] | 422
GET /issues/{id} | id | 200 Issue | 404,422
PATCH /issues/{id} | id, зміни за PATCH | 200 Issue | 404,409,422
PATCH /issues/{id}/status | id, status | 200 Issue | 404,409,422
POST /issues/{id}/comments | id, author_id, text | 201 Comment | 404,422
GET /issues/{id}/comments | id | 200 Comment[] | 404,422

404 — відсутня заявка, 409 — конфлікт зі станом, 422 — валідація чи відсутній користувач. detail — текст або список повідомлень валідації.

## Приклади однієї сесії

Час умовний. I, P, C нижче позначають повні тіла відповідей.

```json
{"id":1,"title":"Save button","description":"","status":"OPEN","priority":"medium","assignee_id":null,"created_at":"2026-12-26T10:00:00+00:00"}
```

- GET /users → 200 [{"id":1,"name":"Agent A"},{"id":2,"name":"Agent B"}]. GET /health — як у таблиці.
- POST /issues {"title":"Save button"} → 201 I (JSON вище). {"title":"x"} → 422 з detail про довжину.
- GET /issues?status=OPEN&priority=medium → 200 [I]. GET /issues/1 → 200 I.
- PATCH /issues/1 {"priority":"high"} → 200 P (I з priority high).
- PATCH /issues/1/status {"status":"CLOSED"} → 200 C (P зі status CLOSED). Наступний {"status":"OPEN"} → 409 {"detail":"Invalid transition"}.
- POST /issues/1/comments {"author_id":1,"text":"OK"} → 201 {"id":1,"issue_id":1,"author_id":1,"text":"OK","created_at":"2026-12-26T10:01:00+00:00"}. GET /issues/1/comments → 200, масив із цим об’єктом. Для author_id 999 → 422 {"detail":"Unknown user"}.

## ЛР4

POST /issues/{id}/triage | id, без тіла | 200 результат | 404 невідомий id, 422 невалідний id

Приклад для вимкненого провайдера та опису «Кнопка зміщена на один піксель. Усі дії працюють.»

```json
{"issue_id":1,"suggestion":{"category":"frontend","priority":"low","summary":"Кнопка зміщена на один піксель. Усі дії працюють."},"source":"rule_based","fallback_used":true,"error_code":"disabled","needs_review":true,"retrieved_card_ids":[],"latency_ms":0.2}
```

За успіху двійника source=mock, fallback_used=false, error_code=null. Інакше rule_based і причина disabled, timeout, unavailable або invalid_output. Час вимірюється на кожен запит. retrieved_card_ids містить лише реально передані картки. Ізоляція за AC-08-01–03.
