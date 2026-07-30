# ContextForge

ContextForge is an Enterprise AI Knowledge Platform. This sprint implements only the production infrastructure foundation: Docker, FastAPI application assembly, health checks, structured logging, lifecycle management, dependency injection, and connection managers for PostgreSQL, Redis, and Qdrant.

No document ingestion, embeddings, retrieval, chunking, LangChain, LangGraph, authentication, LLM calls, ORM models, repositories, or business workflows are implemented in this sprint.

## Architecture

The backend is intentionally thin and infrastructure-focused.

- FastAPI is created through `create_app()`; there is no global application initialization.
- Lifespan startup initializes infrastructure managers and stores them in an explicit dependency container.
- Routes expose only metadata, liveness, health, and readiness.
- Readiness checks PostgreSQL, Redis, and Qdrant with bounded timeouts.
- Middleware provides request IDs, structured access logs, processing time headers, compression, trusted host validation, CORS, and standardized error responses.
- Configuration is intentionally limited to infrastructure settings. Future product settings belong in later sprints.

## Configuration Architecture

Configuration is split into strongly typed sections under `backend/app/config` instead of one giant settings object. The root `Settings` object composes focused models for application, API, database, Redis, Qdrant, storage, logging, security, telemetry, workers, LLMs, embeddings, future authentication, evaluation, feature flags, and runtime behavior.

The canonical environment variable format is:

```text
CONTEXTFORGE_<SECTION>__<FIELD>
```

Examples:

```text
CONTEXTFORGE_APPLICATION__ENVIRONMENT=development
CONTEXTFORGE_API__PORT=8000
CONTEXTFORGE_DATABASE__POOL_SIZE=10
CONTEXTFORGE_FEATURE_FLAGS__ENABLE_STREAMING=true
```

The configuration registry provides lazy singleton loading, validation, caching, invalidation, and reload support. FastAPI dependencies in `app.config.dependency` expose the root settings and individual sections for future modules.

Blank optional secrets and URLs in `.env.example` are normalized to `None`. Secrets are redacted in configuration logs and summaries.

## Directory Structure

```text
backend/
  app/
    api/
      routes/
      dependencies/
      middleware/
    config/
    core/
    database/
    cache/
    vectorstore/
    services/
    repositories/
    schemas/
    models/
    logging/
    telemetry/
    exceptions/
    security/
    utils/
    tests/
    main.py
docker/
  prometheus/
  grafana/
scripts/
```

## Infrastructure Decisions

- `python:3.12-slim` keeps the API image small while matching the required runtime.
- The Dockerfile uses a multi-stage build for dependency layer caching and runs as a non-root user.
- Docker Compose uses named volumes for PostgreSQL, Redis, Qdrant, and Grafana state.
- Services communicate over a dedicated bridge network.
- API startup waits for healthy PostgreSQL, Redis, and Qdrant containers.
- Redis uses append-only persistence and an explicit memory eviction policy.
- PostgreSQL is initialized with UTF-8 and UTC timezone configuration.
- Qdrant exposes REST and gRPC ports and stores data in a named volume.
- Prometheus, Grafana, MLflow, and frontend services are included behind Compose profiles for future activation.

## Prerequisites

- Docker and Docker Compose
- Python 3.12 for local development without Docker

## Docker Startup

```powershell
Copy-Item .env.example .env
docker compose up --build
```

The API is available at:

- `http://localhost:8000/`
- `http://localhost:8000/docs`
- `http://localhost:8000/health`
- `http://localhost:8000/live`
- `http://localhost:8000/ready`

## Docker Shutdown

```powershell
docker compose down
```

To remove named volumes:

```powershell
docker compose down --volumes
```

## Development Mode

```powershell
python -m pip install -e ".[dev]"
$env:PYTHONPATH = "backend"
python -m uvicorn app.main:create_app --factory --reload --app-dir backend
```

Or use:

```powershell
.\scripts\dev.ps1
```

## Testing

```powershell
python -m pip install -e ".[dev]"
python -m pytest
```

## API

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/` | Service metadata |
| `GET` | `/health` | Initialized component status |
| `GET` | `/live` | Process liveness |
| `GET` | `/ready` | Dependency readiness |
| `GET` | `/api/v1/health` | Versioned health endpoint |
| `GET` | `/api/v1/live` | Versioned liveness endpoint |
| `GET` | `/api/v1/ready` | Versioned readiness endpoint |

Errors use this format:

```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request validation failed",
    "details": {}
  }
}
```

## Future Roadmap

- Configuration hardening and secret provider integration
- Alembic migration conventions and first domain models
- Repository interfaces and persistence adapters
- Authentication and authorization
- Document ingestion pipeline
- Embedding and vector indexing
- Retrieval and reranking
- Conversation APIs
- Evaluation and telemetry
- Worker processes and async job orchestration
- Production observability dashboards

## Persistence Architecture

This project implements a complete enterprise persistence framework using Clean Architecture principles. 

### Core Technologies
- **SQLAlchemy 2.x**: The industry-standard Python SQL toolkit and Object Relational Mapper.
- **AsyncPG**: A high-performance asynchronous PostgreSQL database client library.
- **Why Async?**: FastAPI is fundamentally asynchronous. Synchronous database drivers would block the event loop, severely limiting throughput and scalability. AsyncPG coupled with SQLAlchemy's native async extensions provides maximum concurrency and performance for modern web applications.

### Repository Pattern
The Repository pattern is used to isolate the business logic from data access code. 
- It provides an abstraction over database operations, acting like an in-memory collection of domain objects.
- A `GenericRepository` provides standard CRUD methods (`create`, `get`, `update`, `delete`, `soft_delete`, `paginate`, etc.).
- Repositories ensure consistency and simplify testing by allowing the database layer to be easily mocked.

### Unit of Work & Transactions
The Unit of Work (UoW) pattern maintains a list of objects affected by a business transaction and coordinates writing out changes.
- In our framework, the UoW acts as a context manager for `AsyncSession` transactions.
- The `TransactionManager` seamlessly handles nested transactions (savepoints) and ensures that operations either completely succeed (`commit`) or gracefully fail (`rollback`).
- It provides access to Repositories configured with the current active transaction context.

### Optimistic Locking
To safely handle concurrent updates without complex locks:
- Entities include a `version` integer column.
- When saving an update, the database verifies the record's version matches what was read.
- If it does not match, it indicates a concurrent modification and raises an `OptimisticLockError`, ensuring data integrity without blocking operations.

### Soft Delete Strategy
To prevent permanent, accidental data loss and retain historical context:
- Records are not physically removed via standard delete operations by default.
- Instead, a `soft_delete()` method sets the `deleted_at` timestamp and `is_deleted` boolean flag.
- Read operations (like `get` and `list`) automatically filter out soft-deleted records.
- Records can be recovered via `restore()` or permanently wiped via `force_delete()`.

### Connection Pool
The application uses SQLAlchemy's robust connection pooling features:
- Provides a steady pool of database connections to minimize overhead.
- Includes pool recycling and pre-ping to ensure connections are healthy before being checked out.
- Handled safely during application lifecycle startup and shutdown.

### Migration Workflow
Database schemas are managed using **Alembic**:
- Configured comprehensively for asynchronous operations (`env.py`).
- Automatic generation of migration scripts based on the declarative base models.
- Includes strict naming conventions for constraints and indexes to ensure consistency across multiple schemas and environments.
