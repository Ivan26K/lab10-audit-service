# Infrastructure Specification Document - Logistic Order Service

## 1. Deployment Topology
Containerized multi-service deployment orchestrated via Docker Compose (`deploy/docker-compose.yml`).
- `api` container: FastAPI app on port `8000` (maps to `src/main.py` and `src/api/orders.py` in `docs/sdd.md`).
- `db` container: `postgres:15-alpine` on internal network port `5432`.
- `rabbitmq` container: `rabbitmq:3-management-alpine` on ports `5672` (AMQP) and `15672` (UI) (maps to `src/core/notifications.py` in `docs/sdd.md`).

## 2. Environments and Configuration
- **dev:** Local Docker Compose, debug logging enabled, hot-reload.
- **test:** Isolated ephemeral containers in CI runner for automated pytest execution.
- **prod:** Managed container runtime with persistent volumes for PostgreSQL and RabbitMQ.
- **Environment Variables (no secrets):** `APP_ENV`, `API_PORT=8000`, `DATABASE_URL`, `RABBITMQ_URL`, `LOG_LEVEL=INFO`.

## 3. CI/CD Pipeline (.github/workflows/ci.yml)
- **Triggers:** `push` and `pull_request` to `main`.
- **Stages:** Checkout - Dependency install - Automated tests (`pytest`) - Docs currency check.
- **Quality Gates:** 100%% unit/API tests pass; PRs changing `src/` must update `docs/`.

## 4. Monitoring and Disaster Recovery
- **Health Checks:** HTTP `GET /health` every 30s; container restart policy `unless-stopped`.
- **Backup Policy:** Daily automated `pg_dump` snapshots stored in off-site object storage with 14-day retention.
- **Recovery Objectives:** **RTO = 30 minutes** (container redeploy + snapshot restore); **RPO = 24 hours** (daily backup interval).
