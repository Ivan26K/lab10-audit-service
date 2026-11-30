---
owner: Іван Кіореско
status: published
review_date: 2027-02-28
tags:
  - api
  - developer
---

# Довідник програмних модулів (Docstrings)

Пов'язані документи: [[reference|Swagger UI]], [[sdd|SDD]].

## Модуль `src/api/orders.py`

- `create_order(order: OrderCreate)` — приймає JSON-запит на створення замовлення, валідує через Pydantic та публікує подію в RabbitMQ.
- `get_order(order_id: int)` — повертає поточний статус замовлення за його ідентифікатором.
- `cancel_order(order_id: int)` — переводить замовлення у статус `cancelled`.
