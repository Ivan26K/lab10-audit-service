# ADR-0001: Use PostgreSQL instead of SQLite for Order Persistence
- **Status:** Accepted
- **Context:** Initial prototype in Lab 1 used SQLite, which caused write locks under concurrent API requests and lacked network isolation in containers.
- **Considered Alternatives:** SQLite (single file), MongoDB (document store), PostgreSQL 15 (relational ACID DB).
- **Decision:** Adopt PostgreSQL 15 as the primary relational database in Docker Compose.
- **Consequences:** Safe concurrent writes, strict schema integrity, and standard `pg_dump` backups; requires running a separate DB container.
