---
owner: Іван Кіореско
status: published
review_date: 2027-02-28
tags:
  - architecture
  - ops
---

# Infrastructure Specification Document (ISD)

Пов'язані документи: [[sdd|System Design Document (SDD)]], [[local-setup|Локальне розгортання]], [[0001-use-postgresql|ADR-0001]].

## Топологія та відновлення (Disaster Recovery)

- **Контейнери:** `api` (порт 8000), `db` (PostgreSQL 15, порт 5432), `rabbitmq` (порти 5672/15672).
- **Цільові показники відновлення:** `RTO = 30 хвилин`, `RPO = 24 години` (щоденний `pg_dump`).
