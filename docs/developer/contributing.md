---
owner: Іван Кіореско
status: published
review_date: 2027-02-28
tags:
  - developer
  - governance
---

# Регламент супроводу та Definition of Done (docs-or-don't-merge)

Пов'язані документи: [[local-setup|Локальне середовище]], [[0003-adopt-openapi-first|ADR-0003 OpenAPI-first]].

## Чек-лист docs-or-don't-merge

Pull Request, що змінює публічну поведінку сервісу, не допускається до злиття в `main`, якщо не виконано всі пункти:

- Оновлено контракт `docs/api/openapi.yaml` (якщо змінено ендпоінти або схеми).
- Пройдено лінтинг контракту Spectral (`0 errors`).
- Пройдено перевірку стилю `markdownlint`.
- Жорстка збірка `mkdocs build --strict` завершується з `Exit Code 0`.
- Оновлено поле `review_date` у YAML front matter змінених документів.
