"""Public status page data. No login required, read-only."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.schemas import PublicMonitor, PublicStatus
from api.stats import monitor_stats
from core.db import get_db
from core.models import Monitor, User
from core.plans import limits_for

router = APIRouter(prefix="/public", tags=["public"])


@router.get("/status/{slug}", response_model=PublicStatus)
def public_status(slug: str, db: Session = Depends(get_db)) -> PublicStatus:
    user = db.scalar(select(User).where(User.status_slug == slug))
    if user is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Status page not found")

    monitors = db.scalars(
        select(Monitor).where(Monitor.user_id == user.id, Monitor.is_active.is_(True)).order_by(Monitor.id)
    ).all()
    return PublicStatus(
        slug=slug,
        branded=limits_for(user.plan).branded_status_page,
        monitors=[
            PublicMonitor(name=m.name, status=m.status, uptime_24h=monitor_stats(db, m.id)[0]) for m in monitors
        ],
    )
