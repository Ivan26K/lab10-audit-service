---

owner: Іван Кіореско

status: published

review_date: 2027-03-05

tags:

  - architecture

  - ops

---



# Infrastructure Specification Document (ISD)



Пов'язані документи: [[sdd|System Design Document (SDD)]], [[local-setup|Локальне розгортання]], [[0001-use-postgresql|ADR-0001]].



## Топологія та відновлення (Disaster Recovery)



- **Контейнери:** `api` (порт 8000), `db` (PostgreSQL 15, порт 5432), `rabbitmq` (порти 5672/15672).

- **Цільові показники відновлення:** `RTO = 30 хвилин`, `RPO = 1 година` (оновлено в ЛР12, див. §3; раніше було 24 год).


## 1. Процедура розгортання версії

```bash
git fetch --tags && git checkout vX.Y.Z                       # тег релізу з CHANGELOG.md
docker compose -f deploy/docker-compose.yml pull db rabbitmq
docker compose -f deploy/docker-compose.yml up -d db rabbitmq # спочатку залежності
docker compose -f deploy/docker-compose.yml up -d --build api
```

**Health-перевірка після розгортання** (реліз вважається успішним, тільки якщо всі три пункти виконано):

1. `curl -fsS http://localhost:8000/health` повертає `{"status":"ok"}` протягом 60 с.
2. Smoke-запит `POST /orders/` повертає `200` (команда в [RB-001 §4](../runbooks/RB-001.md#4-верифікація)).
3. Протягом 15 хв після релізу алерти `OrderApiHigh5xxRate` і `RabbitMQUnreachable` не спрацьовують.

Якщо хоча б один пункт не виконано, виконати відкат за [RB-001 §5](../runbooks/RB-001.md#5-процедура-відкату).

## 2. Оновлення з міграціями схеми

1. Прочитати запис версії в `CHANGELOG.md` (розділ **Migrations**) і RFC, на який він посилається.
2. Зробити позачерговий бекап: `docker compose -f deploy/docker-compose.yml exec db pg_dump -U user -Fc orders_db > pre-vX.Y.Z.dump`.
3. Застосувати міграцію: `docker compose -f deploy/docker-compose.yml run --rm api alembic upgrade head`.
4. Розгорнути застосунок (§1).
5. Відкат міграції: `alembic downgrade -1`. Якщо міграція незворотна, відновити дамп з кроку 2.

Правило: незворотна міграція (drop column/table) допускається лише як **нормальна зміна з рішенням CCB** (див. [RFC-001](../changes/RFC-001.md)).

## 3. Відновлення після відмови (Disaster Recovery)

Порядок підняття з урахуванням залежностей:

```mermaid
flowchart LR
    A[1. PostgreSQL<br/>pg_isready] --> B[2. RabbitMQ<br/>diagnostics ping] --> C[3. API<br/>/health] --> D[4. Smoke POST /orders]
```

**Цільові значення та розрахунок:**

| Показник | Значення | Розрахунок / обґрунтування |
|---|---|---|
| **RTO** (допустимий час відновлення) | **30 хв** | Виявлення алертом 2 хв + реакція чергового 5 хв + restore БД (≈50 МБ, `pg_restore` ≈ 3 хв) + старт сервісів 2 хв + верифікація 3 хв ≈ **15 хв**. Резерв ×2 на непередбачене дає 30 хв. Місячний бюджет доступності 99.5 % = 216 хв (див. [Error Budget](../operations/error-budget.md)), тож одна відмова в межах RTO витрачає ≈ 14 % бюджету. |
| **RPO** (допустима втрата даних) | **1 год** | Щоденна повна копія + погодинні інкрементні (WAL-архів) дають максимальну втрату 60 хв. При навантаженні ≈ 40 замовлень/год це ≤ 40 замовлень, які оператор може відновити вручну з логів RabbitMQ. |

## 4. Політика резервного копіювання (Backup Policy)

| Параметр | Значення |
|---|---|
| Обсяг даних | БД `orders_db` ≈ 50 МБ (оцінка: ~100 тис. рядків × ~0.5 КБ); приріст ≈ 5 МБ/міс |
| Повна копія | Щодня о 02:00 UTC: `pg_dump -Fc orders_db` |
| Інкрементна копія | Щогодини: архів WAL-сегментів (`archive_command`) |
| Retention | Щоденні 14 днів, щотижневі (неділя) 8 тижнів, щомісячні 12 місяців |
| Шифрування | `gpg --symmetric --cipher-algo AES256`; ключ у сховищі секретів (GitHub Secrets / Vault), а не на хості |
| Цілісність | SHA-256 контрольна сума кожного файлу, перевірка при копіюванні |

**Правило 3-2-1:**

- **3 копії:** робоча БД + локальна копія + віддалена копія.
- **2 типи носіїв:** локальний диск хоста (`/var/backups/orders`) і об'єктне сховище (S3-сумісне).
- **1 поза майданчиком:** S3-бакет в іншому регіоні з увімкненим versioning та object lock на 14 днів (захист від ransomware).

```bash
# scripts/backup.sh (запускається cron о 02:00 UTC)
TS=$(date -u +%Y%m%dT%H%M)
docker compose -f deploy/docker-compose.yml exec -T db pg_dump -U user -Fc orders_db \
  | gpg --batch --symmetric --cipher-algo AES256 --passphrase-file /etc/backup.key \
  > /var/backups/orders/orders_$TS.dump.gpg
sha256sum /var/backups/orders/orders_$TS.dump.gpg > /var/backups/orders/orders_$TS.sha256
aws s3 cp /var/backups/orders/ s3://orders-backup-offsite/ --recursive --exclude "*" --include "orders_$TS*"
```

## 5. Процедура відновлення з резервної копії (Restore)

```bash
gpg --batch --decrypt --passphrase-file /etc/backup.key orders_<TS>.dump.gpg > orders.dump
sha256sum -c orders_<TS>.sha256
docker compose -f deploy/docker-compose.yml up -d db
docker compose -f deploy/docker-compose.yml exec -T db pg_restore -U user -d orders_db --clean --if-exists < orders.dump
```

## 6. Restore Drill (тестове відновлення)

> Резервна копія, відновлення з якої ніколи не перевірялося, резервною копією не вважається.

| Параметр | Значення |
|---|---|
| Періодичність | Щомісяця, перший понеділок, 10:00 UTC; додатково після зміни схеми |
| Середовище | Ізольований стенд `restore-drill` (окремий `docker compose -p drill`) — **ніколи не prod** |
| Відповідальний | On-call SRE поточного тижня |

**Кроки drill:**

1. Взяти **випадкову** копію з віддаленого S3 (не останню локальну).
2. Засікти час і виконати §5 на стенді `drill`.
3. Перевірити дані: `SELECT count(*), max(created_at) FROM orders;` — кількість збігається з метрикою на момент бекапу ±RPO.
4. Підняти API на стенді й виконати smoke-тест з [RB-001 §4](../runbooks/RB-001.md#4-верифікація).
5. Записати результат у журнал drill.

**Критерії успіху:** час відновлення ≤ RTO (30 хв), втрата даних ≤ RPO (1 год), smoke-тест зелений.

**Журнал drill:**

| Дата (UTC) | Копія | Час restore | Дані | Результат |
|---|---|---|---|---|
| 2026-12-07 | `orders_20261205T0200.dump.gpg` | заплановано | — | — |
