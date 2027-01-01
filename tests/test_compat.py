"""Tests for E1 — budget-line x NCM/CNAE compatibility matrix."""

import pytest

from vigia_ai.cli import run
from vigia_ai.detectors import COMPAT_MATRIX, check_compat, check_compat_records


def test_pnae_food_purchase_is_compatible():
    f = check_compat("PNAE", "Arroz", ncm="1006.30", cnae="46.23")
    assert f.level == "compatible" and not f.flagged
    assert f.ncm_chapter == "10" and f.cnae_division == "46"
    assert f.ncm_allowed is True and f.cnae_allowed is True


def test_pnae_diesel_is_incompatible_on_both_codes():
    f = check_compat("PNAE", "Diesel", ncm="2710.19", cnae="47.81")
    # NCM chapter 27 (fuel) is not a PNAE food chapter; CNAE 47 is allowed
    # for food retail in general, but one matching code never launders the
    # other under double verification.
    assert f.ncm_allowed is False and f.cnae_allowed is True
    assert f.level == "incompatible" and f.flagged


def test_cnae_mismatch_alone_makes_incompatible():
    f = check_compat("SUS", "Medicamento", ncm="3004.90", cnae="45.11")
    assert f.ncm_allowed is True and f.cnae_allowed is False
    assert f.level == "incompatible" and f.flagged


def test_fundeb_book_and_sus_medicine_are_compatible():
    assert check_compat("FUNDEB", "Livros", ncm="4901", cnae="58").level == "compatible"
    assert check_compat("SUS", "Medicamento", ncm="3004", cnae="86").level == "compatible"


def test_single_code_verdict_rests_on_that_code_alone():
    ok = check_compat("PNAE", "Feijao", ncm="0713.33")
    assert ok.level == "compatible" and ok.cnae_allowed is None
    bad = check_compat("PNAE", "Movel de luxo", cnae="31.01")
    assert bad.level == "incompatible" and bad.ncm_allowed is None


def test_missing_codes_are_unverifiable_never_compatible():
    f = check_compat("PNAE", "Sem codigos")
    assert f.level == "unverifiable" and not f.flagged
    assert f.ncm_chapter is None and f.cnae_division is None
    short = check_compat("SUS", "Codigo curto", ncm="3", cnae="")
    assert short.level == "unverifiable"


def test_programme_name_is_case_insensitive_and_validated():
    assert check_compat("pnae", "Arroz", ncm="1006").program == "PNAE"
    with pytest.raises(ValueError):
        check_compat("MERENDA", "Arroz", ncm="1006")


def test_formatted_and_bare_codes_parse_to_same_prefix():
    a = check_compat("SUS", "X", ncm="3004.90", cnae="86.10-1")
    b = check_compat("SUS", "X", ncm="300490", cnae="8610")
    assert (a.ncm_chapter, a.cnae_division) == (b.ncm_chapter, b.cnae_division) == ("30", "86")


def test_matrix_covers_the_three_named_programmes():
    assert sorted(COMPAT_MATRIX) == ["FUNDEB", "PNAE", "SUS"]
    for prog, allow in COMPAT_MATRIX.items():
        assert allow["ncm_chapters"] and allow["cnae_divisions"], prog
        assert all(len(c) == 2 and c.isdigit() for c in allow["ncm_chapters"])
        assert all(len(c) == 2 and c.isdigit() for c in allow["cnae_divisions"])


def test_records_preserve_order():
    rows = [{"program": "SUS", "item": "A", "ncm": "3004", "cnae": "86"},
            {"program": "PNAE", "item": "B", "ncm": "8703", "cnae": "45"}]
    out = check_compat_records(rows)
    assert [f.item for f in out] == ["A", "B"]
    assert [f.level for f in out] == ["compatible", "incompatible"]


def test_cli_compat_detector_on_example():
    report = run("compat", "examples/compat.csv")
    assert report["detector"] == "compat"
    assert report["findings_count"] == 7
    by_item = {f["item"]: f for f in report["findings"]}
    assert by_item["Arroz tipo 1 (fictitious)"]["level"] == "compatible"
    assert by_item["Diesel para gerador (fictitious)"]["flagged"] is True
    assert by_item["Livros didaticos (fictitious)"]["level"] == "compatible"
    assert by_item["Medicamento generico (fictitious)"]["level"] == "compatible"
    assert by_item["Automovel de passeio (fictitious)"]["flagged"] is True
    assert by_item["Compra sem codigos (fictitious)"]["level"] == "unverifiable"
    flagged = [f for f in report["findings"] if f["flagged"]]
    assert len(flagged) == 3
