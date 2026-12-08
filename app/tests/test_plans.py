"""Tests for plan limits: Pro must always be at least as generous as Free."""
from core.plans import Plan, limits_for


def test_free_limits():
    free = limits_for(Plan.FREE)
    assert free.max_monitors == 5 and free.min_interval_seconds == 300


def test_pro_is_more_generous_than_free():
    free, pro = limits_for(Plan.FREE), limits_for(Plan.PRO)
    assert pro.max_monitors > free.max_monitors
    assert pro.min_interval_seconds < free.min_interval_seconds
    assert pro.history_days > free.history_days
