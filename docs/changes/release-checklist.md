---
owner: Іван Кіореско
status: published
review_date: 2027-03-05
tags:
  - release
  - change-management
---

# Release Checklist (go / no-go) — реліз v1.2.0 (RFC-001)

Реліз дозволено (**GO**) лише тоді, коли **всі** пункти позначено ✅. Будь-який ❌ означає **NO-GO**.

| # | Критерій | Як перевірити | Статус |
|---|---|---|---|
| 1 | Тести зелені | GitHub Actions `CI Pipeline` (pytest) і `Documentation CI/CD` — success на коміті релізу | ⬜ |
| 2 | Міграції перевірені на staging | `alembic upgrade head` → `alembic downgrade -1` → `upgrade head` на копії даних без помилок | ⬜ |
| 3 | Документація оновлена (DoD ЛР11) | `openapi.yaml` 1.2.0, Spectral 0 errors, `mkdocs build --strict` exit 0, SDD + ADR-0004, `review_date` оновлено | ⬜ |
| 4 | CHANGELOG оновлено | Розділ `## [1.2.0]` з Added / Migrations і посиланням на RFC-001 | ⬜ |
| 5 | Моніторинг і алерти | Алерт `OrderStatus409Spike` додано до каталогу [RB-001](../runbooks/RB-001.md#каталог-алертів-моніторингу), дашборд показує нові метрики | ⬜ |
| 6 | Runbook відкату під руками | [RB-001 §5](../runbooks/RB-001.md#5-процедура-відкату) + `alembic downgrade` з RFC-001 §6, відкат відрепетирувано на staging | ⬜ |
| 7 | Error Budget дозволяє реліз | Умова CCB: CAPA-1 закрито, SLI-1/SLI-2 у зеленому режимі | ⬜ |
| 8 | Комунікація підготовлена | Повідомлення операторам (що нового, вікно, контакт чергового) надіслано за 24 год | ⬜ |
| 9 | Черговий на зв'язку | On-call SRE підтвердив присутність у вікні 10:00–11:00 UTC | ⬜ |

## Ланцюг простежуваності релізу

```mermaid
flowchart LR
    R["Вимога UC-4<br/>оновлення статусу"] --> RFC["RFC-001<br/>Approved CCB-2026-12"]
    RFC --> C["Коміти<br/>feat(api): ... Refs: RFC-001"]
    C --> T["Тести<br/>test_status_transitions.py"]
    T --> CL["CHANGELOG<br/>[1.2.0]"]
    CL --> TAG["Git tag<br/>v1.2.0"]
    TAG --> A["Артефакт<br/>ghcr.io/ivan26k/order-api:1.2.0"]
```

| Ланка | Ідентифікатор | Де зафіксовано |
|---|---|---|
| Вимога | UC-4 «Оновлення статусу доставки» | README, RFC-001 §2 |
| RFC | RFC-001 | `docs/changes/RFC-001.md`, issue трекера |
| Коміти | footer `Refs: RFC-001` у кожному коміті | `git log --grep "RFC-001"` |
| Тести | `tests/test_status_transitions.py` | CI run для коміту релізу |
| CHANGELOG | `## [1.2.0] - 2026-12-15` | `CHANGELOG.md` |
| Тег Git | `v1.2.0` (annotated, повідомлення містить RFC-001) | `git show v1.2.0` |
| Артефакт | Docker-образ `order-api:1.2.0`, label `org.opencontainers.image.revision=<sha>` | Container registry |
