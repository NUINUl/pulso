# Pulso

Uptime monitoring with Free and Pro plans. Pulso checks your websites, records latency and alerts you when they go down and when they recover.

> Work in progress: project 1 (core).

## Run locally

Requirements: Docker and Docker Compose.

```bash
cp .env.example .env        # then change the secrets
docker compose up -d --build
curl http://localhost:8000/health
```

Interactive API docs: http://localhost:8000/docs

## Plans

| Feature | Free | Pro |
| --- | --- | --- |
| Monitors | 5 | 50 |
| Check interval | Every 5 min | Every 1 min |
| History | 7 days | 90 days |
| Status page | "Powered by Pulso" | Unbranded |

Limits are enforced by the backend, which returns `402 Payment Required` when a limit is exceeded.

## Project structure

| Path | Contents |
| --- | --- |
| `app/core/` | Settings, database connection, models and plan limits |
| `app/api/` | API (FastAPI): auth and monitors |
| `app/migrations/` | Alembic migrations |
| `compose.yaml` | Services to run everything together |

## Problems I solved

- **Alembic could not import app modules inside the container** (`ModuleNotFoundError: No module named 'core'`). Fixed by setting `PYTHONPATH=/app` in the Dockerfile.
