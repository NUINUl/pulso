"""Decides whether a monitor changed state. Pure logic: easy to unit test."""
from enum import StrEnum

from core.models import MonitorStatus

FAILURES_TO_MARK_DOWN = 2  # avoids false alarms from a single network blip


class Transition(StrEnum):
    NONE = "none"  # nothing to report
    WENT_DOWN = "went_down"
    RECOVERED = "recovered"


def next_state(
    current: MonitorStatus, consecutive_failures: int, ok: bool
) -> tuple[MonitorStatus, int, Transition]:
    """Returns (new status, new failure count, transition to alert about)."""
    if ok:
        if current == MonitorStatus.DOWN:
            return MonitorStatus.UP, 0, Transition.RECOVERED
        return MonitorStatus.UP, 0, Transition.NONE

    failures = consecutive_failures + 1
    if failures >= FAILURES_TO_MARK_DOWN and current != MonitorStatus.DOWN:
        return MonitorStatus.DOWN, failures, Transition.WENT_DOWN
    return current, failures, Transition.NONE
