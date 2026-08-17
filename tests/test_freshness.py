from __future__ import annotations

from datetime import UTC, datetime, timedelta

from bounty_radar_telegram.utils import days_old, freshness_score


def test_freshness_boundaries_use_an_explicit_clock():
    now = datetime(2026, 8, 17, 12, 0, tzinfo=UTC)

    assert freshness_score((now - timedelta(days=2)).isoformat(), now=now) == 100.0
    assert freshness_score((now - timedelta(days=3)).isoformat(), now=now) == 85.0
    assert freshness_score((now - timedelta(days=8)).isoformat(), now=now) == 65.0
    assert freshness_score((now - timedelta(days=31)).isoformat(), now=now) == 40.0
    assert freshness_score((now - timedelta(days=91)).isoformat(), now=now) == 15.0


def test_future_timestamp_is_never_negative_age():
    now = datetime(2026, 8, 17, 12, 0, tzinfo=UTC)

    assert days_old((now + timedelta(days=1)).isoformat(), now=now) == 0
