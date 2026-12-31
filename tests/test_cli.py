"""CLI tests: JSON report shape and reproducibility fields."""

import hashlib
import json

from vigia_ai.cli import main, run

EXAMPLES = "examples"


def test_cli_teto_report(tmp_path):
    out = tmp_path / "report.json"
    rc = main(["teto", f"{EXAMPLES}/teto.csv", "-o", str(out)])
    assert rc == 0
    report = json.loads(out.read_text(encoding="utf-8"))
    assert report["tool"] == "vigia-ai"
    assert report["detector"] == "teto"
    assert report["version"]
    with open(f"{EXAMPLES}/teto.csv", "rb") as fh:
        assert report["input_sha256"] == hashlib.sha256(fh.read()).hexdigest()
    assert report["findings_count"] == len(report["findings"]) >= 1


def test_run_all_example_detectors():
    for detector, name in [("idi", "idi.csv"),
                           ("fracionamento", "fracionamento.csv"),
                           ("sobrepreco", "sobrepreco.csv"),
                           ("benford", "benford.csv"),
                           ("edital", "edital.csv")]:
        report = run(detector, f"{EXAMPLES}/{name}")
        assert report["detector"] == detector
        assert len(report["input_sha256"]) == 64
        assert report["input_rows"] >= 1
