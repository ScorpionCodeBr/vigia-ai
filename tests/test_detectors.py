"""Unit tests for every VIGIA-AI detector, including edge cases."""

import math

import pytest

from vigia_ai.detectors import (
    LIMIT_ART75,
    check_benford,
    check_fracionamento,
    check_teto,
    compute_idi,
    robust_z,
)

# --- Teto consolidado -------------------------------------------------------

def test_teto_flags_consolidated_breach_across_labels():
    rows = [
        {"cpf": "111", "period": "2026-01", "amount": 30000.0},
        {"cpf": "111", "period": "2026-01", "amount": 20000.0},  # "indenizatoria"
        {"cpf": "222", "period": "2026-01", "amount": 10000.0},
    ]
    findings = check_teto(rows, teto=46366.19)
    assert len(findings) == 1
    assert findings[0].cpf == "111"
    assert findings[0].total == 50000.0
    assert findings[0].excess == pytest.approx(3633.81)


def test_teto_exact_limit_is_not_a_breach():
    rows = [{"cpf": "111", "period": "2026-01", "amount": 46366.19}]
    assert check_teto(rows) == []


def test_teto_empty_input():
    assert check_teto([]) == []


def test_teto_separate_months_not_merged():
    rows = [
        {"cpf": "111", "period": "2026-01", "amount": 30000.0},
        {"cpf": "111", "period": "2026-02", "amount": 30000.0},
    ]
    assert check_teto(rows) == []


# --- IDI --------------------------------------------------------------------

def test_idi_disguised_remuneration_flagged():
    f = compute_idi("auxilio-x", months_paid=12, career_recipients=95,
                    career_size=100, mean_amount=10000.0, subsidy=46366.19)
    assert f.f_t == 1.0 and f.u_c == 0.95
    assert f.disguised_remuneration is True
    assert f.idi == pytest.approx(1.0 * 0.95 * min(1.0, (10000.0 / 46366.19) / 0.20))


def test_idi_threshold_boundaries():
    # f_t exactly 0.75 (9/12) and u_c exactly 0.80 must flag.
    f = compute_idi("v", months_paid=9, career_recipients=80, career_size=100,
                    mean_amount=1000.0, subsidy=40000.0)
    assert f.disguised_remuneration is True
    # One month less must not flag.
    f2 = compute_idi("v", months_paid=8, career_recipients=80, career_size=100,
                     mean_amount=1000.0, subsidy=40000.0)
    assert f2.disguised_remuneration is False


def test_idi_ratio_capped_at_one():
    f = compute_idi("v", months_paid=12, career_recipients=100, career_size=100,
                    mean_amount=50000.0, subsidy=40000.0)  # r_s = 1.25 > 0.20
    assert f.idi == pytest.approx(1.0)


def test_idi_invalid_inputs():
    with pytest.raises(ValueError):
        compute_idi("v", 12, 1, 0, 100.0, 100.0)
    with pytest.raises(ValueError):
        compute_idi("v", 13, 1, 10, 100.0, 100.0)
    with pytest.raises(ValueError):
        compute_idi("v", 12, 1, 10, 100.0, 0.0)


# --- Fracionamento ----------------------------------------------------------

def _disp(ug, sub, year, amount, cat="compras_servicos"):
    return {"ug": ug, "subelemento": sub, "fiscal_year": year,
            "amount": amount, "category": cat}


def test_fracionamento_flags_split_purchases():
    limit = LIMIT_ART75["compras_servicos"]
    rows = [_disp("UG1", "339030", 2026, limit / 2) for _ in range(3)]
    findings = check_fracionamento(rows)
    assert len(findings) == 1
    assert findings[0].count == 3
    assert findings[0].total == pytest.approx(limit * 1.5)


def test_fracionamento_below_limit_ok():
    rows = [_disp("UG1", "339030", 2026, 1000.0) for _ in range(5)]
    assert check_fracionamento(rows) == []


def test_fracionamento_years_and_categories_separate():
    big = LIMIT_ART75["compras_servicos"]
    rows = [_disp("UG1", "339030", 2025, big), _disp("UG1", "339030", 2026, big),
            _disp("UG1", "449051", 2026, big, cat="obras_engenharia")]
    # Each group is at (not above) its own limit -> no findings.
    assert check_fracionamento(rows) == []


def test_fracionamento_empty():
    assert check_fracionamento([]) == []


# --- Sobrepreco / robust Z --------------------------------------------------

REFS = [10.0, 11.0, 12.0, 12.0, 13.0, 14.0, 100.0]  # median 12, MAD 1


def test_sobrepreco_formula():
    f = robust_z(12.0, REFS)
    assert f.median == 12.0 and f.mad == 1.0 and f.z_robusto == 0.0
    assert f.level == "ok"


def test_sobrepreco_alert_and_critical_levels():
    # z = 0.6745 * (P-12)/1 -> P=16 gives z=2.698 (alert); P=18 gives 4.047 (critical)
    assert robust_z(16.0, REFS).level == "alert"
    assert robust_z(18.0, REFS).level == "critical"
    assert robust_z(18.0, REFS).z_robusto == pytest.approx(0.6745 * 6)


def test_sobrepreco_mad_zero_edge_cases():
    refs = [50.0, 50.0, 50.0, 50.0]
    same = robust_z(50.0, refs)
    assert same.mad == 0.0 and same.z_robusto == 0.0 and same.level == "ok"
    diff = robust_z(60.0, refs)
    assert math.isinf(diff.z_robusto) and diff.level == "critical"


def test_sobrepreco_empty_reference_raises():
    with pytest.raises(ValueError):
        robust_z(10.0, [])


def test_sobrepreco_underpriced_is_ok():
    assert robust_z(5.0, REFS).level == "ok"


# --- Benford ----------------------------------------------------------------

def test_benford_conforming_data_not_flagged():
    # Amounts engineered to roughly follow Benford proportions.
    values = []
    for d, count in [(1, 301), (2, 176), (3, 125), (4, 97), (5, 79),
                     (6, 67), (7, 58), (8, 51), (9, 46)]:
        values.extend([d * 100.0] * count)
    result = check_benford(values)
    assert result.n == 1000
    assert result.flag is False


def test_benford_manipulated_data_flagged():
    values = [900.0] * 500 + [950.0] * 500  # everything starts with 9
    result = check_benford(values)
    assert result.flag is True
    assert result.observed["9"] == pytest.approx(1.0)


def test_benford_empty_and_zero_inputs():
    empty = check_benford([])
    assert empty.n == 0 and empty.flag is False
    zeros = check_benford([0, 0.0])
    assert zeros.n == 0 and zeros.flag is False


def test_benford_small_amounts_first_digit():
    result = check_benford([0.15, 0.0012, 123.4])
    assert result.n == 3
    assert result.observed["1"] == pytest.approx(1.0)


# --- Brand restriction (Paper 4.6) -------------------------------------------

from vigia_ai.detectors import check_brand_restriction


def test_brand_only_restriction_flagged():
    f = check_brand_restriction("Computador desktop, somente marca Dell, 16GB RAM")
    assert f.flagged is True and f.brand == "dell" and f.marker == "somente"


def test_brand_with_equivalence_clause_not_flagged():
    f = check_brand_restriction("Computador marca Dell ou equivalente, 16GB RAM")
    assert f.flagged is False and f.has_equivalence_clause is True


def test_technical_spec_without_brand_not_flagged():
    f = check_brand_restriction("Computador desktop, processador 8 núcleos, 16GB RAM, SSD 512GB")
    assert f.flagged is False and f.brand is None


def test_brand_mention_without_exclusivity_not_flagged():
    f = check_brand_restriction("Impressora HP, toner de alto rendimento")
    assert f.flagged is False


def test_brand_restriction_english_and_spanish():
    assert check_brand_restriction("Desktop computer, Lenovo brand only").flagged is True
    assert check_brand_restriction("Computadora, solamente marca Lenovo").flagged is True
    assert check_brand_restriction("Computadora marca Lenovo o equivalente").flagged is False


def test_brand_restriction_empty_text():
    f = check_brand_restriction("")
    assert f.flagged is False
