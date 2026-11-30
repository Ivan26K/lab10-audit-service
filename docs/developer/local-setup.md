---
owner: Іван Кіореско
status: published
review_date: 2027-02-28
tags:
  - developer
  - ops
---

# Налаштування локального середовища

Пов'язані документи: [[contributing|Регламент розробки]], [[isd|Infrastructure Specification (ISD)]], [[sdd|SDD]].

## Швидкий запуск через Docker Compose

    docker compose -f deploy/docker-compose.yml up -d
    curl http://localhost:8000/health
