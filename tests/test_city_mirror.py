"""One-City Mirror Kit tests (Paper 5.5): config, ingestion, hash
integrity, weekly diff and CLI integration, over the synthetic example
city in examples/city/ (fictitious data only)."""

import json

import pytest

from vigia_ai.city_mirror import (
    diff_snapshots,
    ingest_snapshot,
    ingest_snapshot_dir,
    load_config,
    record_hash,
    run_procurement_detectors,
    sha256_file,
    weekly_report,
)
from vigia_ai.cli import main

CITY = "examples/city"
SNAP_A = f"{CITY}/snapshot-a"
SNAP_B = f"{CITY}/snapshot-b"


# --- configuration ---------------------------------------------------------

def test_load_config_synthetic_city():
    cfg = load_config(f"{CITY}/city.config.json")
    assert cfg.uf == "EX"
    assert cfg.ibge_code == "0000000"
    assert set(cfg.sources) == {"gazette", "procurement", "council"}


def test_load_config_validation(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"name": "X", "uf": "EXX", "ibge_code": "123"}),
                   encoding="utf-8")
    with pytest.raises(ValueError):
        load_config(bad)
    missing = tmp_path / "missing.json"
    missing.write_text(json.dumps({"name": "X"}), encoding="utf-8")
    with pytest.raises(ValueError):
        load_config(missing)


# --- ingestion and hash integrity ------------------------------------------

def test_ingest_json_and_csv_snapshots():
    gazette = ingest_snapshot(f"{SNAP_A}/gazette.json", "gazette")
    assert gazette.count == 2
    assert gazette.file_sha256 == sha256_file(f"{SNAP_A}/gazette.json")
    assert all(len(h) == 64 for h in gazette.record_hashes.values())
    council = ingest_snapshot(f"{SNAP_A}/council.csv", "council")
    assert council.count == 2
    assert set(council.records) == {"C-001", "C-002"}


def test_ingest_rejects_missing_and_duplicate_ids(tmp_path):
    dup = tmp_path / "procurement.json"
    dup.write_text(json.dumps([{"id": "P-1"}, {"id": "P-1"}]), encoding="utf-8")
    with pytest.raises(ValueError):
        ingest_snapshot(dup, "procurement")
    noid = tmp_path / "gazette.json"
    noid.write_text(json.dumps([{"title": "sem id"}]), encoding="utf-8")
    with pytest.raises(ValueError):
        ingest_snapshot(noid, "gazette")


def test_record_hash_detects_tampering():
    rec = {"id": "P-001", "amount": "45000.00"}
    original = record_hash(rec)
    assert record_hash(dict(rec)) == original  # deterministic
    tampered = dict(rec, amount="1.00")
    assert record_hash(tampered) != original


def test_ingest_snapshot_dir_finds_all_kinds():
    snaps = ingest_snapshot_dir(SNAP_B)
    assert set(snaps) == {"gazette", "procurement", "council"}
    assert snaps["procurement"].count == 4


# --- weekly diff -------------------------------------------------------------

def test_weekly_diff_counts_and_details():
    before = ingest_snapshot_dir(SNAP_A)
    after = ingest_snapshot_dir(SNAP_B)
    proc = diff_snapshots(before["procurement"], after["procurement"])
    assert proc.added == ["P-003", "P-005"]
    assert proc.removed == ["P-002"]
    assert [c["id"] for c in proc.changed] == ["P-001"]
    assert proc.changed[0]["fields"]["amount"] == {"old": "45000.00",
                                                   "new": "52000.00"}
    assert proc.unchanged_count == 1  # P-004
    gaz = diff_snapshots(before["gazette"], after["gazette"])
    assert gaz.added == ["G-003"] and gaz.removed == [] and gaz.changed == []
    council = diff_snapshots(before["council"], after["council"])
    assert council.added == ["C-003"]
    assert [c["id"] for c in council.changed] == ["C-002"]


def test_empty_diff_when_snapshots_identical():
    a = ingest_snapshot_dir(SNAP_A)
    b = ingest_snapshot_dir(SNAP_A)
    for kind in a:
        d = diff_snapshots(a[kind], b[kind])
        assert d.added == [] and d.removed == [] and d.changed == []
        assert d.unchanged_count == a[kind].count


def test_diff_against_missing_snapshot_is_all_added():
    after = ingest_snapshot(f"{SNAP_B}/gazette.json", "gazette")
    d = diff_snapshots(None, after)
    assert sorted(d.added) == ["G-001", "G-002", "G-003"]
    assert d.removed == [] and d.changed == []


# --- detectors + full report + CLI -------------------------------------------

def test_detectors_over_mirrored_procurement():
    after = ingest_snapshot(f"{SNAP_B}/procurement.csv", "procurement")
    findings = run_procurement_detectors(list(after.records.values()))
    assert [f["id"] for f in findings["brand_restrictions"]] == ["P-003"]
    assert len(findings["expense_splitting"]) == 1  # UG02 group: 35000+32000
    assert findings["expense_splitting"][0]["excess"] > 0
    assert [f["id"] for f in findings["overpricing"]] == ["P-003"]
    assert findings["findings_count"] == 3


def test_weekly_report_and_cli(tmp_path):
    cfg = load_config(f"{CITY}/city.config.json")
    report = weekly_report(cfg, SNAP_A, SNAP_B)
    assert report["report"] == "city-mirror-weekly-diff"
    assert report["summary"] == {"added": 4, "removed": 1, "changed": 2,
                                 "unchanged": 4}
    assert len(report["snapshots"]["after"]["procurement"]["file_sha256"]) == 64

    out_json = tmp_path / "weekly.json"
    out_md = tmp_path / "weekly.md"
    rc = main(["city-mirror", "--config", f"{CITY}/city.config.json",
               "--snapshot-a", SNAP_A, "--snapshot-b", SNAP_B,
               "-o", str(out_json), "--markdown", str(out_md)])
    assert rc == 0
    saved = json.loads(out_json.read_text(encoding="utf-8"))
    assert saved["summary"]["added"] == 4
    md = out_md.read_text(encoding="utf-8")
    assert "O que mudou esta semana" in md
    assert "P-003" in md and "G-003" in md and "C-003" in md
