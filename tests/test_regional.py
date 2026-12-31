"""Tests for D2 — regionalised reference basket + regionalised Robust Z."""

import pytest

from vigia_ai.cli import run
from vigia_ai.detectors import (
    MACRO_REGIONS,
    SYNTHETIC_REGIONAL_BASKET,
    basket_stats,
    build_regional_basket,
    regional_robust_z,
)


def test_bundled_basket_covers_all_regions_and_is_labelled_synthetic():
    for item, regions in SYNTHETIC_REGIONAL_BASKET.items():
        assert set(regions) == set(MACRO_REGIONS), item
        for refs in regions.values():
            assert len(refs) >= 3


def test_fair_north_price_not_flagged_regionally():
    f = regional_robust_z(33.0, "arroz_tipo1_5kg", "N")
    assert f.basis == "regional"
    assert f.regional_median == 34.0 and f.regional_level == "ok"


def test_regionalisation_catches_overprice_hidden_nationally():
    # Notebook at 2900 in the Southeast: critical against the SE basket,
    # invisible (ok) against the pooled national basket.
    f = regional_robust_z(2900.0, "notebook_educacional", "SE")
    assert f.regional_level == "critical"
    assert f.national_level == "ok"
    assert f.verdict_differs is True


def test_regional_level_can_exceed_national_level():
    f = regional_robust_z(36.0, "arroz_tipo1_5kg", "S")
    assert f.regional_level == "critical"
    assert f.national_level == "alert"
    assert f.verdict_differs is True


def test_price_at_regional_median_is_ok():
    f = regional_robust_z(2300.0, "notebook_educacional", "SE")
    assert f.regional_z == 0.0 and f.regional_level == "ok"


def test_unknown_region_and_item_raise():
    with pytest.raises(ValueError):
        regional_robust_z(10.0, "arroz_tipo1_5kg", "XX")
    with pytest.raises(ValueError):
        regional_robust_z(10.0, "item_inexistente", "SE")


def test_region_code_is_case_insensitive():
    f = regional_robust_z(33.0, "arroz_tipo1_5kg", "n")
    assert f.region == "N"


def test_build_basket_groups_and_validates():
    basket = build_regional_basket([
        {"item": "x", "region": "se", "price": 10},
        {"item": "x", "region": "SE", "price": 12},
        {"item": "x", "region": "N", "price": 20},
    ])
    assert basket == {"x": {"SE": [10.0, 12.0], "N": [20.0]}}
    with pytest.raises(ValueError):
        build_regional_basket([{"item": "x", "region": "ZZ", "price": 1}])


def test_basket_stats_marks_insufficient_cells():
    basket = build_regional_basket([
        {"item": "x", "region": "SE", "price": 10},
        {"item": "x", "region": "SE", "price": 12},
        {"item": "x", "region": "SE", "price": 14},
        {"item": "x", "region": "N", "price": 20},
    ])
    stats = {(e.item, e.region): e for e in basket_stats(basket)}
    assert stats[("x", "SE")].sufficient is True
    assert stats[("x", "SE")].median == 12.0 and stats[("x", "SE")].mad == 2.0
    assert stats[("x", "N")].sufficient is False


def test_insufficient_regional_cell_falls_back_and_says_so():
    basket = {"x": {"SE": [10.0, 12.0, 14.0], "N": [20.0]}}
    f = regional_robust_z(11.0, "x", "N", basket=basket)
    assert f.basis == "national_fallback"
    assert f.regional_z == f.national_z


def test_cli_regional_detector_on_example():
    report = run("regional", "examples/sobrepreco_regional.csv")
    assert report["detector"] == "regional"
    assert report["findings_count"] == 5
    by_price = {(f["item"], f["price"]): f for f in report["findings"]}
    assert by_price[("notebook_educacional", 2900.0)]["regional_level"] == "critical"
    assert by_price[("arroz_tipo1_5kg", 33.0)]["regional_level"] == "ok"
    assert report["parameters"]["basket"].startswith("bundled SYNTHETIC")
