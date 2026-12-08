"""Worker: every few seconds, checks the monitors that are due and records the results.

Run with: python -m worker.main
"""
import asyncio
import logging
from datetime import datetime, timedelta, timezone

import httpx
from sqlalchemy import delete, or_, select
from sqlalchemy.orm import Session, selectinload

from core.db import SessionLocal
from core.models import Check, Incident, Monitor, User
from core.plans import PLAN_LIMITS
from worker.alerts import Alert, send_alert
from worker.checker import CheckResult, check_url
from worker.state import Transition, next_state

TICK_SECONDS = 15  # how often we look for due monitors
MAX_CONCURRENT_CHECKS = 20  # limits simultaneous HTTP requests
CLEANUP_EVERY = timedelta(hours=1)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)  # hides one log line per HTTP request
log = logging.getLogger("pulso.worker")


def now() -> datetime:
    return datetime.now(timezone.utc)


def due_monitors(db: Session) -> list[Monitor]:
    """Active monitors never checked, or whose interval has already passed."""
    monitors = db.scalars(
        select(Monitor)
        .options(selectinload(Monitor.user))
        .where(Monitor.is_active.is_(True))
        .where(or_(Monitor.last_checked_at.is_(None), Monitor.last_checked_at <= now() - timedelta(seconds=60)))
    ).all()
    # Exact interval check in Python (the SQL filter above only narrows the list)
    return [
        m for m in monitors
        if m.last_checked_at is None or now() - m.last_checked_at >= timedelta(seconds=m.interval_seconds)
    ]


def record_result(db: Session, monitor: Monitor, result: CheckResult) -> Alert | None:
    """Saves the check, updates the monitor state and returns an alert if the state changed."""
    db.add(Check(
        monitor_id=monitor.id, ok=result.ok, status_code=result.status_code,
        latency_ms=result.latency_ms, error=result.error,
    ))
    monitor.last_checked_at = now()
    monitor.status, monitor.consecutive_failures, transition = next_state(
        monitor.status, monitor.consecutive_failures, result.ok
    )

    if transition == Transition.WENT_DOWN:
        db.add(Incident(monitor_id=monitor.id, cause=result.error))
        return Alert(monitor.user.email, monitor.name, monitor.url, went_down=True, reason=result.error)
    if transition == Transition.RECOVERED:
        open_incident = db.scalar(
            select(Incident).where(Incident.monitor_id == monitor.id, Incident.resolved_at.is_(None))
        )
        if open_incident:
            open_incident.resolved_at = now()
        return Alert(monitor.user.email, monitor.name, monitor.url, went_down=False)
    return None


def cleanup_old_checks(db: Session) -> None:
    """Deletes checks older than each plan's history limit."""
    for plan, limits in PLAN_LIMITS.items():
        cutoff = now() - timedelta(days=limits.history_days)
        user_monitors = select(Monitor.id).join(User).where(User.plan == plan)
        db.execute(delete(Check).where(Check.monitor_id.in_(user_monitors), Check.checked_at < cutoff))
    db.commit()
    log.info("Old checks cleaned up")


async def run_tick(client: httpx.AsyncClient, semaphore: asyncio.Semaphore) -> None:
    with SessionLocal() as db:
        monitors = due_monitors(db)
        if not monitors:
            return

        async def limited_check(m: Monitor) -> CheckResult:
            async with semaphore:
                return await check_url(client, m.url)

        # All due monitors are checked in parallel, not one after another
        results = await asyncio.gather(*(limited_check(m) for m in monitors))
        alerts = [record_result(db, m, r) for m, r in zip(monitors, results)]
        db.commit()  # save first: an email never announces something that was not stored
        log.info("Checked %d monitor(s)", len(monitors))

    for alert in filter(None, alerts):
        # SMTP is blocking, so it runs in a thread to keep the event loop free
        await asyncio.to_thread(send_alert, alert)


async def main() -> None:
    log.info("Worker started")
    semaphore = asyncio.Semaphore(MAX_CONCURRENT_CHECKS)
    last_cleanup = now() - CLEANUP_EVERY
    headers = {"User-Agent": "PulsoMonitor/0.1"}
    async with httpx.AsyncClient(headers=headers) as client:
        while True:
            try:
                await run_tick(client, semaphore)
                if now() - last_cleanup >= CLEANUP_EVERY:
                    with SessionLocal() as db:
                        cleanup_old_checks(db)
                    last_cleanup = now()
            except Exception:
                # One bad tick must not kill the worker
                log.exception("Tick failed")
            await asyncio.sleep(TICK_SECONDS)


if __name__ == "__main__":
    asyncio.run(main())
