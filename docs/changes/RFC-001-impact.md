---
owner: Іван Кіореско
status: published
review_date: 2027-03-05
tags:
  - change-management
  - impact-analysis
---

# Impact Analysis — RFC-001 (`PATCH /orders/{order_id}/status`)

Заявка: [RFC-001](RFC-001.md).

## Матриця впливу за сімома рівнями

| # | Рівень | Вплив | Конкретні артефакти |
|---|---|---|---|
| 1 | **Вимоги** | Новий сценарій UC-4 «Оператор оновлює статус доставки». UC-2 «Перегляд замовлення» тепер повертає реальний статус замість константи `in_transit` | `README.md` → «Supported Operations»; `docs/index.md` |
| 2 | **Архітектура** | Компонент REST API отримує доменну машину станів, Notification Publisher отримує нову подію. Потрібен **новий ADR-0004** «Машина станів замовлення в домені, а не в БД» | `docs/architecture/sdd.md` §1–2, новий `docs/architecture/adr/0004-order-state-machine.md` |
| 3 | **Код** (радіус ураження) | 4 змінених + 2 нових файли | `src/api/orders.py` (новий handler), `src/core/models.py` (`OrderStatus` enum, `StatusUpdate`), `src/core/notifications.py` (подія `order.status_changed`), `src/main.py` (без змін логіки, перевірка підключення роутера); нові: `migrations/versions/0002_status_constraint.py`, `tests/test_status_transitions.py` |
| 4 | **API** | **Additive**: новий `PATCH /orders/{order_id}/status`, нові схеми `StatusUpdate`, відповідь `409`. Breaking changes немає, тож міграційний гайд не потрібен. Версія контракту `1.1.0 → 1.2.0` | `docs/api/openapi.yaml`, Spectral lint |
| 5 | **Дані** | Міграція `0002`: `ALTER TABLE orders ADD COLUMN status_updated_at timestamptz NULL; ADD CONSTRAINT orders_status_chk CHECK (status IN ('created','picked_up','in_transit','delivered','cancelled'))`. **Зворотна** (`downgrade` видаляє колонку та обмеження). Ризик: наявні рядки з нестандартним статусом зламають CHECK, тож перед міграцією потрібен `SELECT DISTINCT status` на staging | `migrations/versions/0002_status_constraint.py` |
| 6 | **Тести** | Мінімальний регресійний набір: усі тести `/orders` (create, get, delete), нові тести переходів (5 дозволених, 4 заборонені → 409), тест міграції up/down на staging, контрактний тест за `openapi.yaml` | `tests/test_orders.py`, `tests/test_status_transitions.py`, CI `ci.yml` (`pytest`) |
| 7 | **Документація та експлуатація** | Оновити за DoD ([contributing](../developer/contributing.md)): `openapi.yaml`, SDD (модель даних), `CHANGELOG.md` (розділ Added + Migrations), ADR-0004. Runbook RB-001 §5 «Відкат» отримує посилання на `alembic downgrade`. Новий алерт: `OrderStatus409Spike` (частка 409 > 10 % за 15 хв означає, що клієнти не розуміють машину станів) | Див. [Release Checklist](release-checklist.md) |

## Risk Exposure

**Risk Exposure = Ймовірність × Наслідки** (шкала 1–5 кожна, максимум 25).

| Ризик | Ймовірність (P) | Наслідки (I) | RE = P × I |
|---|---|---|---|
| R1: CHECK-міграція падає на наявних даних | 2 (на staging перевірено `DISTINCT status`) | 3 (реліз зупиняється, але відкат зворотний) | **6** |
| R2: регресія `GET /orders/{id}` (змінився формат статусу) | 2 | 3 (порушення SLI-1) | **6** |
| R3: збільшення латентності через додатковий запис у БД | 1 | 2 | **2** |
| **Підсумок (максимальний RE)** | | | **6 — середній** (поріг: ≤ 4 низький, 5–12 середній, ≥ 15 високий) |

Середній ризик вимагає рішення CCB і плану відкату. План відкату описано в [RFC-001 §6](RFC-001.md#6-план-відкату).
