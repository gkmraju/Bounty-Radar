from __future__ import annotations

from datetime import UTC, datetime, timedelta

from bounty_radar_telegram.models import Bounty
from bounty_radar_telegram.services.ranking import RankingService


def test_ranking_accepts_a_fixed_clock(settings):
    now = datetime(2026, 8, 17, 12, 0, tzinfo=UTC)
    bounty = Bounty(
        id="rank-fixed",
        title="Python API bounty",
        platform="github",
        url="https://example.com/issues/1",
        prize_min=1_000,
        prize_max=5_000,
        currency="USD",
        category="oss-bounty",
        skills=["python", "api"],
        difficulty="intermediate",
        freshness_date=(now - timedelta(days=3)).isoformat(),
        trust_score=80.0,
        description="A Python API bounty.",
        scope_summary="Add a documented API feature.",
    )

    ranking = RankingService(settings, db=None).rank_bounty(bounty, now=now)

    assert ranking.freshness_score == 85.0
    assert ranking.difficulty_fit_score == 100.0
    assert ranking.competition_score == 72.0
    assert ranking.score == round(
        ranking.prize_score * 0.35
        + 100.0 * 0.25
        + 85.0 * 0.15
        + 80.0 * 0.15
        + 72.0 * 0.10,
        2,
    )
