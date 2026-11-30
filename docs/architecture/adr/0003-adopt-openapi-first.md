---
owner: Іван Кіореско
status: published
review_date: 2027-05-20
tags:
  - architecture
  - api
  - adr
---

# ADR-0003: Контрактне документування за підходом API-first (OpenAPI 3.0)

- **Статус:** Accepted
- **Контекст:** Ручний опис маршрутів у Markdown спричиняв розсинхронізацію з реальним кодом API.
- **Рішення:** Прийнято `docs/api/openapi.yaml` як єдине джерело істини (SSOT) із валідацією у CI.
- **Зв'язки:** [[sdd|SDD]], [[reference|Swagger UI]], [[0002-use-rabbitmq|ADR-0002]].
