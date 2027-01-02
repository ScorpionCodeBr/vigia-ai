"""Tests for E3 — local web UI + dossier / draft-representation generator."""

import json

import pytest

from vigia_ai.cli import main, run
from vigia_ai.dossier import (
    is_flagged, load_report, render_dossier, render_representation,
    render_ui_html, summarise)

EXAMPLES = "examples"


def _reports(tmp_path):
    paths = []
    for detector, name in [("teto", "teto.csv"), ("sobrepreco", "sobrepreco.csv"),
                           ("compat", "compat.csv"), ("opacity", "opacity.csv"),
                           ("graph", "graph.csv"), ("idi", "idi.csv"),
                           ("benford", "benford.csv"), ("semantic", "semantic.csv")]:
        report = run(detector, f"{EXAMPLES}/{name}")
        p = tmp_path / f"{detector}.json"
        p.write_text(json.dumps(report), encoding="utf-8")
        paths.append(str(p))
    return [load_report(p) for p in paths]


def test_flagged_logic_per_detector_family():
    assert is_flagged("compat", {"flagged": True})
    assert not is_flagged("compat", {"flagged": False})
    assert is_flagged("idi", {"disguised_remuneration": True})
    assert is_flagged("benford", {"flag": True})
    assert is_flagged("sobrepreco", {"level": "critical"})
    assert is_flagged("regional", {"regional_level": "alert", "level": "ok"})
    assert not is_flagged("sobrepreco", {"level": "ok"})
    assert is_flagged("teto", {"excess": 10.0})
    assert not is_flagged("teto", {"excess": 0.0})
    # semantic review candidates are NOT flagged indications
    assert not is_flagged("semantic", {"level": "review"})
    assert not is_flagged("semantic", {"level": "standardised"})


def test_summarise_counts_flagged(tmp_path):
    rows = summarise(_reports(tmp_path))
    by = {r["detector"]: r for r in rows}
    assert by["teto"]["flagged"] == 1 and by["teto"]["findings"] == 1
    assert by["sobrepreco"]["flagged"] == 1 and by["sobrepreco"]["findings"] == 2
    assert by["compat"]["flagged"] >= 1
    assert all(r["input_sha256"] and len(r["input_sha256"]) == 64
               for r in rows)


def test_dossier_is_deterministic_and_carries_reproducibility(tmp_path):
    reports = _reports(tmp_path)
    a = render_dossier(reports, lang="pt")
    b = render_dossier(reports, lang="pt")
    assert a == b
    for r in reports:
        assert r["input_sha256"] in a and r["detector"] in a
    assert "indício qualificado, nunca" in a  # honesty disclaimer up front
    assert "Anexo de reprodutibilidade" in a


def test_dossier_trilingual(tmp_path):
    reports = _reports(tmp_path)
    assert "Technical dossier" not in render_dossier(reports, lang="pt")
    assert "technical dossier" in render_dossier(reports, lang="en")
    assert "Expediente técnico" in render_dossier(reports, lang="es")
    with pytest.raises(ValueError):
        render_dossier(reports, lang="fr")


def test_dossier_with_no_flagged_findings_says_so(tmp_path):
    report = run("sobrepreco", f"{EXAMPLES}/sobrepreco.csv")
    report["findings"] = [f for f in report["findings"] if f["level"] == "ok"]
    text = render_dossier([report], lang="en")
    assert "No flagged findings" in text


def test_representation_is_an_unsigned_draft_in_all_languages(tmp_path):
    reports = _reports(tmp_path)
    for lang, marker in [("pt", "RASCUNHO"), ("en", "DRAFT"), ("es", "BORRADOR")]:
        text = render_representation(reports, lang=lang, entity="Ente Sintético")
        assert marker in text and "____" in text  # blank fields to fill in
        assert "Ente Sintético" in text or "Sintético" in text
    pt = render_representation(reports, lang="pt")
    assert "art. 74, § 2º" in pt  # citizen standing before the TCU
    assert "Assinatura: ____" in pt  # unsigned by construction


def test_load_report_rejects_non_reports(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text('{"hello": 1}', encoding="utf-8")
    with pytest.raises(ValueError):
        load_report(str(bad))


def test_ui_html_is_self_contained_and_offline():
    for lang in ("pt", "en", "es"):
        page = render_ui_html(lang)
        assert "http://" not in page and "https://" not in page
        assert "<script>" in page and 'type="file"' in page
        assert "isFlagged" in page
    with pytest.raises(ValueError):
        render_ui_html("fr")


def test_cli_dossier_and_ui_write(tmp_path):
    report_path = tmp_path / "sobrepreco.json"
    assert main(["sobrepreco", f"{EXAMPLES}/sobrepreco.csv",
                 "-o", str(report_path)]) == 0
    dossier_path = tmp_path / "dossier.md"
    rep_path = tmp_path / "minuta.md"
    rc = main(["dossier", str(report_path), "--lang", "pt",
               "-o", str(dossier_path), "--representation", str(rep_path)])
    assert rc == 0
    assert "Dossiê técnico" in dossier_path.read_text(encoding="utf-8")
    assert "MINUTA" in rep_path.read_text(encoding="utf-8")
    ui_path = tmp_path / "ui.html"
    assert main(["ui", "--write", str(ui_path), "--lang", "en"]) == 0
    assert "Local interface" in ui_path.read_text(encoding="utf-8")
