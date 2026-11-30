---
owner: Іван Кіореско
status: published
review_date: 2027-05-20
tags:
  - architecture
  - adr
---

# ADR-0001: Використання PostgreSQL 15 замість SQLite

- **Статус:** Accepted
- **Контекст:** Файлова БД SQLite спричиняла блокування запису при конкурентних HTTP-запитах.
- **Рішення:** Перехід на реляційну СУБД PostgreSQL 15 у контейнері Docker.
- **Зв'язки:** [[sdd|SDD]], [[isd|ISD]], [[legacy-sqlite-notes|Архів нотаток SQLite]].
