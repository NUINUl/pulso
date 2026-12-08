"""Tests for the state machine that decides when a monitor is down or recovered."""
from core.models import MonitorStatus
from worker.state import Transition, next_state

UP, DOWN, UNKNOWN = MonitorStatus.UP, MonitorStatus.DOWN, MonitorStatus.UNKNOWN


def test_first_success_marks_up_without_alert():
    assert next_state(UNKNOWN, 0, ok=True) == (UP, 0, Transition.NONE)


def test_single_failure_does_not_mark_down():
    # One network blip must not trigger an alert
    assert next_state(UP, 0, ok=False) == (UP, 1, Transition.NONE)


def test_second_consecutive_failure_marks_down():
    assert next_state(UP, 1, ok=False) == (DOWN, 2, Transition.WENT_DOWN)


def test_staying_down_does_not_repeat_alert():
    assert next_state(DOWN, 2, ok=False) == (DOWN, 3, Transition.NONE)


def test_success_after_down_recovers():
    assert next_state(DOWN, 5, ok=True) == (UP, 0, Transition.RECOVERED)


def test_success_resets_failure_count():
    assert next_state(UP, 1, ok=True) == (UP, 0, Transition.NONE)
