# System Design Document - Logistic Order Service

## 1. C4 Container Diagram
```mermaid
C4Container
    title Container diagram for Logistic Order Service
    Person(client, "Client / Operator", "Creates and tracks delivery orders")
    System_Boundary(s1, "Logistic Order Service") {
        Container(api, "REST API Service", "Python, FastAPI", "Handles HTTP requests, validation, routing. Deployed via deploy/docker-compose.yml")
        Container(worker, "Notification Publisher", "Python Core", "Publishes order domain events to broker")
        ContainerDb(db, "Orders Database", "PostgreSQL 15", "Stores orders and delivery statuses")
        ContainerQueue(mq, "Message Broker", "RabbitMQ 3", "Async event delivery queue")
    }
    Rel(client, api, "Uses", "HTTPS/JSON")
    Rel(api, db, "Reads/Writes", "SQL/TCP")
    Rel(api, worker, "Invokes", "Internal call")
    Rel(worker, mq, "Publishes events", "AMQP")
```

## 2. Components
- API Layer (src/api/orders.py) - Exposes REST endpoints for order creation and tracking; depends on src/core/models.py and src/core/notifications.py. Deployment spec - docs/isd.md section 1.
- Domain Models (src/core/models.py) - Pydantic schemas (OrderCreate) validating incoming payloads; consumed by src/api/orders.py.
- Notification Publisher (src/core/notifications.py) - Emits order events to RabbitMQ; invoked by src/api/orders.py. Deployment spec - docs/isd.md section 2.
- Application Entrypoint (src/main.py) - Initializes FastAPI app, mounts /orders router and /health probe. Deployment spec - docs/isd.md section 1.

## 3. Data Model
- orders - id (PK, int), item_name (varchar), quantity (int), destination (varchar), status (varchar: created / in_transit / delivered), created_at (timestamp).

## 4. API Contracts
- POST /orders/ - Request {"item_name": "string", "quantity": 1, "destination": "string"} - Response 200 {"status": "created", "order": {...}}
- GET /orders/{order_id} - Response 200 {"order_id": 1, "status": "in_transit"}
- GET /health - Response 200 {"status": "ok"}
- DELETE /orders/{order_id} - Cancels an active order. Response 200 {"order_id": 1, "status": "cancelled"}
