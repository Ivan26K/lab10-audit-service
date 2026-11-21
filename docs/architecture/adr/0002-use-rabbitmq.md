# ADR-0002: Asynchronous Order Notifications via RabbitMQ
- **Status:** Accepted
- **Context:** Sending order status updates synchronously inside HTTP handlers increased API latency and risked data loss if downstream consumers were unavailable.
- **Considered Alternatives:** Synchronous HTTP webhook calls, Redis Pub/Sub, RabbitMQ (AMQP broker).
- **Decision:** Decouple notification delivery using RabbitMQ message queues.
- **Consequences:** Low API response latency and guaranteed message buffering; adds broker container operational overhead.
