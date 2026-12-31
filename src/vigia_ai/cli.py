"""VIGIA-AI command-line interface.

Runs the deterministic detectors over a CSV file and emits a JSON report
that carries the SHA-256 hash of the input file, the code version and every
parameter used — the reproducibility requirement of Paper section 5.

CSV schemas (one file per detector):

  teto:          cpf,period,amount
  idi:           label,months_paid,career_recipients,career_size,mean_amount,subsidy
  fracionamento: ug,subelemento,fiscal_year,amount,category
  sobrepreco:    price,reference_prices   (reference_prices separated by ';')
  benford:       amount
  edital:        item,description   (brand-restriction checker, Paper 4.6)
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from dataclasses import asdict

from . import __version__
from .detectors import (
    DEFAULT_TETO_BRL,
    LIMIT_ART75,
    check_benford,
    check_fracionamento,
    check_brand_restriction,
    check_teto,
    compute_idi,
    robust_z,
)


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _rows(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def run(detector, path, teto=DEFAULT_TETO_BRL):
    rows = _rows(path)
    params = {}
    if detector == "teto":
        params = {"teto_brl": teto}
        findings = [asdict(f) for f in check_teto(rows, teto=teto)]
    elif detector == "idi":
        findings = []
        for r in rows:
            f = compute_idi(
                label=r["label"], months_paid=int(r["months_paid"]),
                career_recipients=int(r["career_recipients"]),
                career_size=int(r["career_size"]),
                mean_amount=float(r["mean_amount"]),
                subsidy=float(r["subsidy"]))
            findings.append(asdict(f))
        params = {"ft_threshold": 0.75, "uc_threshold": 0.80}
    elif detector == "fracionamento":
        params = {"limits_art75_brl": LIMIT_ART75}
        findings = [asdict(f) for f in check_fracionamento(rows)]
    elif detector == "sobrepreco":
        findings = []
        for r in rows:
            refs = [float(x) for x in r["reference_prices"].split(";") if x.strip()]
            findings.append(asdict(robust_z(float(r["price"]), refs)))
        params = {"z_alert": 2.5, "z_critical": 3.5}
    elif detector == "edital":
        findings = [asdict(check_brand_restriction(r["description"])) for r in rows]
        params = {"rule": "brand + exclusivity marker + no equivalence clause"}
    elif detector == "benford":
        values = [float(r["amount"]) for r in rows]
        findings = [asdict(check_benford(values))]
        params = {"chi2_critical": 20.09, "mad_critical": 0.015}
    else:  # pragma: no cover
        raise ValueError(f"unknown detector: {detector}")
    return {
        "tool": "vigia-ai",
        "version": __version__,
        "detector": detector,
        "input_file": path,
        "input_sha256": _sha256(path),
        "input_rows": len(rows),
        "parameters": params,
        "findings_count": len(findings),
        "findings": findings,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="vigia-ai",
        description="Deterministic public-budget auditing detectors (VIGIA-AI).")
    parser.add_argument("detector",
                        choices=["teto", "idi", "fracionamento", "sobrepreco", "benford", "edital"])
    parser.add_argument("csv", help="input CSV file (see module docstring for schemas)")
    parser.add_argument("--teto", type=float, default=DEFAULT_TETO_BRL,
                        help="constitutional ceiling in BRL (teto detector only)")
    parser.add_argument("-o", "--output", help="write JSON report to this file")
    args = parser.parse_args(argv)
    report = run(args.detector, args.csv, teto=args.teto)
    text = json.dumps(report, indent=2, ensure_ascii=False)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
