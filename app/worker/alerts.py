"""Sends alerts. For now it only logs them; email comes in the next step."""
import logging

from core.models import Monitor

log = logging.getLogger("pulso.alerts")


def send_down_alert(monitor: Monitor, reason: str | None) -> None:
    log.warning("DOWN  | %s (%s) | user %s | %s", monitor.name, monitor.url, monitor.user.email, reason)


def send_recovery_alert(monitor: Monitor) -> None:
    log.warning("UP    | %s (%s) | user %s", monitor.name, monitor.url, monitor.user.email)
