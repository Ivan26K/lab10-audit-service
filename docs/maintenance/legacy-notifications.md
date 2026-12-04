---
owner: Іван Кіореско
status: published
review_date: 2027-03-05
component: src/core/notifications.py
tags:
  - legacy
  - reverse-engineering
---

# Legacy-компонент `src/core/notifications.py` (Notification Publisher)

**Чому саме він.** Під час аудиту ЛР10 це був єдиний модуль без жодного документа: його немає в `code-reference.md`, у нього немає ADR про реалізацію (ADR-0002 описує лише вибір RabbitMQ), docstring і тести відсутні. SDD показує його як окремий контейнер «Notification Publisher», який публікує події по AMQP. Код цього не підтверджує.

Рівні довіри: **verified** означає, що перевірено інструментально (читанням коду, `git log`, запуском); **assumed** означає гіпотезу, яку треба перевірити.

## 1. Граф залежностей

```mermaid
flowchart LR
    subgraph callers["Хто викликає"]
        O["src/api/orders.py<br/>create_order / cancel_order"]
        S["scripts/simulate_incident.py"]
    end
    N["src/core/notifications.py<br/>send_order_notification()"]
    subgraph callees["Кого викликає"]
        P["builtins.print → stdout"]
        MQ["RabbitMQ (AMQP)"]
    end
    O -. "assumed: за SDD; у коді виклику НЕМАЄ" .-> N
    S -- verified --> N
    N -- verified --> P
    N -. "assumed за SDD/ADR-0002; у коді НЕ викликається" .-> MQ
```

## 2. Твердження про компонент

| # | Твердження | Довіра | Доказ |
|---|---|---|---|
| L1 | Публічна функція одна: `send_order_notification(order_id: int, message: str) -> bool` | verified | Читання коду, 3 рядки |
| L2 | Функція **завжди** повертає `True` незалежно від стану брокера | verified | Код: `return True` без умов; запуск `scripts/simulate_incident.py`: 37/37 `True` при недоступному брокері |
| L3 | Функція не підключається до RabbitMQ; «подія» лише друкується в stdout | verified | Немає імпорту `pika`/`aio_pika`; змінна `RABBITMQ_URL` з `docker-compose.yml` не читається (`grep RABBITMQ_URL src/` → 0 збігів) |
| L4 | `orders.py` не викликає модуль, тож при створенні замовлення подія не генерується взагалі | verified | `grep -rn notifications src/api` → 0 збігів |
| L5 | OpenAPI-контракт обіцяє «публікує подію в RabbitMQ» для `POST /orders/` | verified | `docs/api/openapi.yaml`, `description` операції `createOrder` |
| L6 | Модуль задумувався як тимчасова заглушка до інтеграції з брокером | assumed | Коміт `abae08f` (2026-10-28) має тип `feat`, а не `chore/stub`. Потрібно підтвердити в автора |
| L7 | Формат події: рядок `"[RabbitMQ Event] Order #<id>: <message>"`, схеми (JSON, routing key) немає | verified | Код |
| L8 | Споживачі подій (сервіс сповіщень клієнтів) очікують JSON з полями `order_id`, `event`, `ts` | assumed | Не задокументовано ніде; гіпотеза з ADR-0002 «асинхронні сповіщення» |

## 3. Формат даних / конфігурації

| Параметр | Джерело | Використовується? |
|---|---|---|
| `RABBITMQ_URL=amqp://guest:guest@rabbitmq:5672/` | `deploy/docker-compose.yml` | ❌ ні (verified) |
| Exchange / routing key | — | не визначено |
| Вхід | `order_id: int`, `message: str` (довільний текст) | verified |
| Вихід | `bool`, завжди `True` | verified |

## 4. Реєстр технічного боргу та ризиків

| ID | Тип боргу | Опис | Наслідки | Оцінка (P × I) |
|---|---|---|---|---|
| TD-1 | **Code debt** | Хибний контракт повернення: `True` без перевірки доставки | Тиха втрата подій, порушення SLI-3 ([INC-001](incident-INC-001.md)) | 5 × 4 = **20** |
| TD-2 | **Architecture debt** | SDD показує окремий контейнер і AMQP-зв'язок, яких не існує. Немає outbox-патерну, тож подія і запис у БД не атомарні | Хибна картина системи, втрата подій при збоях | 4 × 4 = **16** |
| TD-3 | **Test debt** | Нуль тестів для модуля, CI `pytest` не має тест-файлів | Регресії непомітні | 5 × 3 = **15** |
| TD-4 | **Documentation debt** | Немає docstring, схеми події, запису в code-reference; OpenAPI обіцяє поведінку, якої немає | Хибні очікування споживачів | 4 × 3 = **12** |
| TD-5 | **Code debt** | Немає метрик (`notification_publish_*`), на які спирається `slo.yaml` | SLI-3 неможливо виміряти фактично | 4 × 3 = **12** |
