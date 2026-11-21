# Logistic Order Service

REST microservice for creating and tracking delivery orders with asynchronous event notifications.

## Quick Start (Local Onboarding)
1. Clone repository and navigate to project root.
2. Start infrastructure and API: `docker compose -f deploy/docker-compose.yml up -d`
3. Verify service health: `curl http://localhost:8000/health`
4. Open interactive API docs: `http://localhost:8000/docs`

## Architecture Passport
- System Design Document: [docs/sdd.md](docs/sdd.md)
- Infrastructure Specification: [docs/isd.md](docs/isd.md)
- Architecture Decision Records: [docs/architecture/adr/](docs/architecture/adr/)

## Supported Operations
- Create, view, and cancel delivery orders via /orders endpoints.
