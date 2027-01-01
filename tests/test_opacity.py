"""Tests for E2 — Portal Opacity Index over synthetic portal snapshots."""

import pytest

from vigia_ai.cli import run
from vigia_ai.detectors import (
    OPACITY_DIMENSIONS,
    SYNTHETIC_PORTAL_SNAPSHOTS,
    compute_opacity,
    rank_opacity,
)

FULL = {"portal": "X", "days_since_update": 0,
        **{name: True for name in OPACITY_DIMENSIONS}}


def test_perfect_portal_scores_100_transparent():
    f = compute_opacity(FULL)
    assert f.score == 100.0 and f.level == "transparent" and f.missing == []


def test_empty_portal_scores_only_timeliness():
    snap = {"portal": "Y", "days_since_update": 10}
    f = compute_opacity(snap)
    assert f.score == 10.0 and f.level == "critical"
    assert f.missing == OPACITY_DIMENSIONS  # missing booleans count as absent


def test_each_dimension_is_worth_exactly_10_points():
    base = compute_opacity({"portal": "Z", "days_since_update": 999}).score
    for name in OPACITY_DIMENSIONS:
        f = compute_opacity({"portal": "Z", "days_since_update": 999, name: True})
        assert f.score == base + 10.0, name


def test_timeliness_bands():
    def score(days):
        return compute_opacity({"portal": "T", "days_since_update": days}).score
    assert score(30) == 10.0 and score(31) == 5.0
    assert score(90) == 5.0 and score(91) == 0.0


def test_stale_portal_lists_timeliness_as_missing():
    f = compute_opacity({"portal": "T", "days_since_update": 200,
                         **{n: True for n in OPACITY_DIMENSIONS}})
    assert f.score == 90.0 and f.missing == ["timeliness"]


def test_negative_days_raise():
    with pytest.raises(ValueError):
        compute_opacity({"portal": "T", "days_since_update": -1})


def test_level_thresholds():
    def level_for(true_count, days=999):
        snap = {"portal": "L", "days_since_update": days}
        for name in OPACITY_DIMENSIONS[:true_count]:
            snap[name] = True
        return compute_opacity(snap).level
    assert level_for(8) == "transparent"
    assert level_for(5) == "partial"
    assert level_for(3) == "opaque"
    assert level_for(2) == "critical"


def test_bundled_synthetic_snapshots_cover_all_levels():
    levels = {f.level for f in rank_opacity(SYNTHETIC_PORTAL_SNAPSHOTS)}
    assert levels == {"transparent", "partial", "opaque", "critical"}
    for snap in SYNTHETIC_PORTAL_SNAPSHOTS:
        assert "fictitious" in snap["portal"]


def test_ranking_is_most_opaque_first():
    ranked = rank_opacity(SYNTHETIC_PORTAL_SNAPSHOTS)
    scores = [f.score for f in ranked]
    assert scores == sorted(scores)
    assert ranked[0].portal.startswith("Portal Gama")
    assert ranked[-1].portal.startswith("Portal Alfa")


def test_cli_opacity_detector_on_example():
    report = run("opacity", "examples/opacity.csv")
    assert report["detector"] == "opacity"
    assert report["findings_count"] == 4
    by_portal = {f["portal"]: f for f in report["findings"]}
    assert by_portal["Portal Alfa (fictitious)"]["score"] == 100.0
    assert by_portal["Portal Beta (fictitious)"]["score"] == 65.0
    assert by_portal["Portal Delta (fictitious)"]["score"] == 35.0
    assert by_portal["Portal Gama (fictitious)"]["level"] == "critical"
    # CLI output is already in ranking order (most opaque first).
    assert report["findings"][0]["portal"].startswith("Portal Gama")


def test_cli_opacity_accepts_numeric_booleans():
    import csv
    import tempfile
    import os
    with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["portal", "days_since_update"] + OPACITY_DIMENSIONS)
        w.writerow(["Portal Num (fictitious)", 5] + [1] * len(OPACITY_DIMENSIONS))
        path = fh.name
    try:
        report = run("opacity", path)
        assert report["findings"][0]["score"] == 100.0
    finally:
        os.unlink(path)
