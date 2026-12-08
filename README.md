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

Dashboard: http://localhost:8000 · Interactive API docs: http://localhost:8000/docs

Run the tests:

```bash
docker compose run --rm api pytest -v
```

## How outage detection works

1. Every 15 s the worker picks the monitors whose interval has elapsed and checks them in parallel.
2. A monitor is marked **down only after 2 consecutive failures**, to avoid false alarms from a single network blip.
3. Going down opens an incident and sends one email; recovering closes the incident and sends another. No repeated alerts while it stays down.
4. Results are committed to the database **before** emails are sent.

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
| `app/web/` | Frontend (HTML, CSS, vanilla JS): login, dashboard and public status page |
| `app/worker/` | Background worker: checks URLs, detects outages, sends email alerts |
| `app/tests/` | Unit tests (pytest) |
| `app/migrations/` | Alembic migrations |
| `compose.yaml` | Services to run everything together |
| `docs/` | Troubleshooting guide |

## Problems I solved

- **Alembic could not import app modules inside the container** (`ModuleNotFoundError: No module named 'core'`). Fixed by setting `PYTHONPATH=/app` in the Dockerfile.
- **The API crashed on every start after renaming a migration.** Two files had the same revision id (`0001`), so Alembic could not resolve the history. Fixed by keeping a single file per revision.
- **Alerts seemed not to fire during tests.** By design, a monitor goes down only after 2 consecutive failed checks, so detection takes about 2 × the check interval. Documented it and tested with a 60-second interval.

More errors and how to fix them: [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md).
