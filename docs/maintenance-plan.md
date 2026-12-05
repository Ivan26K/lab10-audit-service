---
owner: Іван Кіореско
status: published
review_date: 2027-03-05
tags:
  - maintenance
  - swebok
---

# SWEBOK Maintenance Plan — Logistic Order Service

Завершальний модуль «Інженерної книги аудиту». Пов'язані документи: [RB-001](runbooks/RB-001.md), [slo.yaml](slo.yaml), [Error Budget Policy](operations/error-budget.md), [ISD](architecture/isd.md), [RFC-001](changes/RFC-001.md), [INC-001](maintenance/incident-INC-001.md), [CAPA](maintenance/capa-INC-001.md).

## 1. Регламент підтримки (L1 / L2 / L3)

| Лінія | Хто | Що робить | Критерій передачі на наступну лінію |
|---|---|---|---|
| **L1** | On-call SRE (черговий тижня) | Приймає алерти та звернення, класифікує SEV, виконує runbook-и (RB-001), застосовує документовані обходи з Known Issues | Runbook не відновив сервіс за 15 хв; немає runbook для симптому; підозра на втрату або пошкодження даних |
| **L2** | Розробник сервісу (власник репозиторію) | Діагностика за кодом і логами, hotfix, термінові RFC, оновлення runbook-ів | Потрібна зміна архітектури або схеми даних; відновлення з бекапу; за 30 хв (= RTO) не відновлено |
| **L3** | Архітектор / DBA | Restore БД, архітектурні рішення (ADR), Emergency CAB | — (фінальна лінія; ескалує Product Owner для комунікації з клієнтом) |

## 2. Матриця ескалації

| Серйозність | Приклад | Час реакції | Адресати | Канали | Оновлення статусу |
|---|---|---|---|---|---|
| **SEV-1** | API недоступний (`OrderApiDown`), втрата/пошкодження даних БД, порушено SLA | 5 хв | L1 → L2 одразу → L3 за 15 хв; Product Owner | Телефон + `#oncall-orders` + incident-канал | Кожні 15 хв |
| **SEV-2** | Порушено SLO (INC-001), 5xx > 5 %, швидке спалення бюджету | 15 хв | L1 → L2 за 30 хв | `#oncall-orders` + пейджер | Кожні 30 хв |
| **SEV-3** | Деградація в межах бюджету, повільне спалення, проблема документації | 4 год (робочий час) | L1, задача в беклог L2 | Issue в трекері | Щоденно |

Post-mortem обов'язковий для SEV-1 і SEV-2, а також для будь-якого інциденту, що вичерпав Error Budget.

## 3. Known Issues (відомі проблеми та обходи)

| ID | Проблема | Обхід (workaround) | Закривається |
|---|---|---|---|
| KI-1 | Подія з `send_order_notification() == False` ніде не зберігається | Знайти в логах API рядки `notification_publish_failed`, повторно надіслати вручну після підняття брокера | CAPA-3 (outbox) |
| KI-2 | `orders.py` не викликає модуль сповіщень, тож події при створенні замовлень не генеруються | Немає; споживачі отримують статуси вручну | RFC-001 + CAPA-3 |
| KI-3 | `GET /orders/{id}` завжди повертає `in_transit` | Перевіряти статус у джерелі оператора | RFC-001 |
| KI-4 | Метрики Prometheus фактично не збираються, SLI рахуються моделлю | Ручний запуск `scripts/simulate_incident.py` для SLI-3 | Підключення `prometheus-fastapi-instrumentator` (беклог) |

## 4. Пріоритети технічного вдосконалення legacy-компонента

Пріоритет визначається оцінкою P × I з [реєстру техборгу](maintenance/legacy-notifications.md#4-реєстр-технічного-боргу-та-ризиків).

| Пріоритет | Борг | Дія | Стан |
|---|---|---|---|
| 1 | TD-1 Code (20) | Чесний результат публікації | ✅ CAPA-1 |
| 2 | TD-2 Architecture (16) | Outbox + реальний AMQP-клієнт; оновити SDD | CAPA-3 / RFC-002, 2027-01 |
| 3 | TD-3 Test (15) | Тести failure-mode у DoD/CI | CAPA-2, 2026-12-12 |
| 4 | TD-4 Documentation (12) | Docstring, схема події, запис у code-reference | Разом з RFC-002 |
| 5 | TD-5 Code (12) | Експорт метрик у Prometheus | Беклог, Q1 2027 |

## 5. Регулярні операції супроводу

| Операція | Періодичність | Документ |
|---|---|---|
| Restore drill | Щомісяця | [ISD §6](architecture/isd.md#6-restore-drill-тестове-відновлення) |
| Засідання CCB | Щотижня | [Регламент CCB](changes/CCB-2026-12-protocol.md#регламент-ccb) |
| Огляд Error Budget | Щотижня на CCB | [Error Budget Policy](operations/error-budget.md) |
| Аудит `review_date` документації | Щоквартально та в CI | `scripts/check_review_dates.py` |
| Перегляд runbook-ів | Після кожного інциденту та щоквартально | [RB-001](runbooks/RB-001.md) |
