"""Punto de entrada de la API."""
from fastapi import Depends, FastAPI, Response, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from core.db import get_db

app = FastAPI(title="Pulso")


@app.get("/health")
def health(response: Response, db: Session = Depends(get_db)) -> dict[str, str]:
    """200 solo si la API y la base responden. Lo usan Docker, Cloudflare y las sondas."""
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {"status": "error", "db": "down"}
    return {"status": "ok", "db": "up"}
