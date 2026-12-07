"""API entry point."""
from fastapi import Depends, FastAPI, Response, status
from sqlalchemy import text
from sqlalchemy.orm import Session
from starlette.middleware.sessions import SessionMiddleware

from api import routes_auth, routes_monitors
from core.config import settings
from core.db import get_db

app = FastAPI(title="Pulso")

# Session cookie signed with SECRET_KEY: the browser cannot tamper with it
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.secret_key,
    session_cookie="pulso_session",
    max_age=60 * 60 * 24 * 7,  # 7 days
    same_site="lax",
    https_only=settings.environment == "prod",  # HTTPS-only in production
)

app.include_router(routes_auth.router)
app.include_router(routes_monitors.router)


@app.get("/health")
def health(response: Response, db: Session = Depends(get_db)) -> dict[str, str]:
    """Returns 200 only if the API and the database respond. Used by Docker, Cloudflare and the probes."""
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {"status": "error", "db": "down"}
    return {"status": "ok", "db": "up"}
