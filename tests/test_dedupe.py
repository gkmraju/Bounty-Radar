from __future__ import annotations

from bounty_radar_telegram.models import Bounty
from bounty_radar_telegram.services.dedupe import Deduplicator


def bounty(
    identifier: str,
    *,
    title: str,
    url: str,
    trust_score: float = 60.0,
    prize_max: float | None = 1_000.0,
    skills: list[str] | None = None,
    description: str = "Short description",
) -> Bounty:
    return Bounty(
        id=identifier,
        title=title,
        platform="github",
        url=url,
        prize_min=prize_max,
        prize_max=prize_max,
        currency="USD",
        category="oss-bounty",
        skills=skills or [],
        difficulty="intermediate",
        freshness_date="2026-08-17T00:00:00+00:00",
        trust_score=trust_score,
        description=description,
        scope_summary=description,
    )


def test_same_canonical_url_keeps_strongest_record_and_merges_details():
    strongest = bounty(
        "strong",
        title="Implement API pagination",
        url="https://EXAMPLE.com/issues/1/",
        trust_score=90.0,
        prize_max=2_000.0,
        skills=["python"],
    )
    duplicate = bounty(
        "duplicate",
        title="Implement API pagination",
        url="https://example.com/issues/1?utm_source=feed#details",
        trust_score=70.0,
        prize_max=1_000.0,
        skills=["api"],
        description="A substantially longer description supplied by the secondary source.",
    )

    deduped, removed = Deduplicator().dedupe([duplicate, strongest])

    assert removed == 1
    assert len(deduped) == 1
    assert deduped[0].id == "strong"
    assert deduped[0].skills == ["api", "python"]
    assert deduped[0].description == duplicate.description


def test_near_identical_titles_dedupe_across_different_sources():
    first = bounty(
        "first",
        title="Fix critical authentication bypass",
        url="https://example.com/programs/1",
    )
    second = bounty(
        "second",
        title="Fix critical authentication bypass!",
        url="https://other.example/bounties/99",
    )

    deduped, removed = Deduplicator().dedupe([first, second])

    assert removed == 1
    assert len(deduped) == 1


def test_unrelated_bounties_remain_separate():
    api = bounty("api", title="Add REST pagination", url="https://example.com/issues/1")
    docs = bounty("docs", title="Rewrite installation guide", url="https://example.com/issues/2")

    deduped, removed = Deduplicator().dedupe([api, docs])

    assert removed == 0
    assert {item.id for item in deduped} == {"api", "docs"}
