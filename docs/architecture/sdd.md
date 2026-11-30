---
owner: Іван Кіореско
status: published
review_date: 2027-05-20
tags:
  - architecture
  - sdd
---

# System Design Document (SDD) — Logistic Order Service

Пов'язані документи: [[isd|Infrastructure Specification (ISD)]], [[0001-use-postgresql|ADR-0001]], [[0002-use-rabbitmq|ADR-0002]], [[reference|OpenAPI Reference]].

## 1. C4 Container Diagram

```mermaid
C4Container
    title Container diagram for Logistic Order Service
    Person(client, "Client / Operator", "Creates and tracks delivery orders")
    System_Boundary(s1, "Logistic Order Service") {
        Container(api, "REST API Service", "Python, FastAPI", "Handles HTTP requests, validation, routing")
        Container(worker, "Notification Publisher", "Python Core", "Publishes order domain events")
        ContainerDb(db, "Orders Database", "PostgreSQL 15", "Stores orders and delivery statuses")
    }
    ContainerQueue(mq, "Message Broker", "RabbitMQ 3", "Async event delivery queue")
    Rel(client, api, "Uses", "HTTPS/JSON")
    Rel(api, db, "Reads/Writes", "SQL/TCP")
    Rel(api, worker, "Invokes", "Internal call")
    Rel(worker, mq, "Publishes events", "AMQP")
```

## 2. Модель даних

Таблиця `orders`: `id` (PK), `item_name` (varchar), `quantity` (int), `destination` (varchar), `status` (varchar), `created_at` (timestamp).
