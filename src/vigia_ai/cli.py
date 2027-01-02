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
  regional:      item,region,price  (regionalised Robust Z-Score, Paper 5.6;
                                     region = N|NE|CO|SE|S, bundled synthetic
                                     regional basket)
  opacity:       portal,days_since_update,machine_readable,bulk_download,
                 open_api,search,historical_archive,text_layer,lai_channel,
                 data_dictionary,open_licence
                                     (Portal Opacity Index, Paper 5.7; booleans
                                     as true/false, 1/0 or yes/no)
  compat:        program,item,ncm,cnae
                                     (budget-line x NCM/CNAE compatibility
                                     matrix, Paper 5.8; programme =
                                     PNAE|FUNDEB|SUS, bundled SYNTHETIC
                                     demonstration allowlists)
  graph:         company,partner,address,tender,bid_amount,won,
                 founded_months,share_capital
                                     (local corporate-graph builder, Paper
                                     5.9; QSA-style partner/address links,
                                     cover-bidding and shell-company
                                     heuristics over SYNTHETIC bid records)
  semantic:      description         (CATMAT/NCM semantic standardisation
                                     prototype, Paper 5.10; deterministic
                                     local hashing embeddings over the
                                     bundled SYNTHETIC catalogue)

Subcommands ``dossier`` and ``ui`` (Paper 5.11, E3 civic action):

  vigia-ai dossier report.json [report2.json ...] [--lang pt|en|es]
      [--entity NAME] [-o dossier.md] [--representation draft.md]
  vigia-ai ui [--port 8765] [--lang pt|en|es] [--write ui.html]

Subcommand ``city-mirror`` (Paper 5.5, One-City Mirror Kit):

  vigia-ai city-mirror --config city.json --snapshot-a DIR_A --snapshot-b DIR_B \
      [-o report.json] [--markdown weekly.md] [--lang pt|en|es]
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
    COMPAT_MATRIX,
    COVER_MIN_COBIDS,
    DEFAULT_TETO_BRL,
    EMBED_DIM,
    GRAPH_SIGNAL_WEIGHTS,
    LIMIT_ART75,
    OPACITY_DIMENSIONS,
    REGIONAL_MIN_SAMPLES,
    SEMANTIC_MATCH_THRESHOLD,
    SEMANTIC_REVIEW_THRESHOLD,
    SHELL_CAPITAL_MULTIPLE,
    SHELL_YOUNG_MONTHS,
    analyse_graph,
    build_corporate_graph,
    check_benford,
    check_compat_records,
    check_fracionamento,
    check_brand_restriction,
    check_teto,
    compute_idi,
    compute_opacity,
    regional_robust_z,
    robust_z,
    standardise_records,
)

_TRUE_WORDS = {"true", "1", "yes", "y", "sim", "s", "verdadeiro"}


def _parse_bool(value):
    return str(value).strip().lower() in _TRUE_WORDS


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
    elif detector == "regional":
        findings = [asdict(regional_robust_z(float(r["price"]), r["item"], r["region"]))
                    for r in rows]
        params = {"z_alert": 2.5, "z_critical": 3.5,
                  "min_regional_samples": REGIONAL_MIN_SAMPLES,
                  "basket": "bundled SYNTHETIC regional basket (demonstration data)"}
    elif detector == "opacity":
        findings = []
        for r in rows:
            snap = {"portal": r["portal"],
                    "days_since_update": int(r["days_since_update"])}
            for name in OPACITY_DIMENSIONS:
                snap[name] = _parse_bool(r.get(name, ""))
            findings.append(asdict(compute_opacity(snap)))
        findings.sort(key=lambda f: (f["score"], f["portal"]))
        params = {"dimensions": OPACITY_DIMENSIONS, "points_per_dimension": 10,
                  "timeliness": "1.0 if <=30 days, 0.5 if <=90 days, else 0.0",
                  "levels": ">=80 transparent, >=50 partial, >=25 opaque, else critical"}
    elif detector == "compat":
        findings = [asdict(f) for f in check_compat_records(rows)]
        params = {"programmes": sorted(COMPAT_MATRIX),
                  "rule": "compatible only if every supplied code (NCM chapter "
                          "and CNAE division) is on the programme allowlist; "
                          "no code supplied = unverifiable",
                  "matrix": "bundled SYNTHETIC demonstration allowlists "
                            "(demonstration data, not a legal opinion)"}
    elif detector == "graph":
        graph = build_corporate_graph(rows)
        findings = [asdict(f) for f in analyse_graph(rows)]
        params = {"companies": len(graph.companies),
                  "nodes": sum(len(v) for v in graph.nodes.values()),
                  "edges": len(graph.edges),
                  "signal_weights": GRAPH_SIGNAL_WEIGHTS,
                  "cover_min_cobids": COVER_MIN_COBIDS,
                  "shell_young_months": SHELL_YOUNG_MONTHS,
                  "shell_capital_multiple": SHELL_CAPITAL_MULTIPLE,
                  "levels": ">=50 critical, >=25 alert, else ok",
                  "note": "signals are qualified indications, never proof"}
    elif detector == "semantic":
        findings = [asdict(f) for f in standardise_records(rows)]
        params = {"embed_dim": EMBED_DIM,
                  "encoder": "deterministic local hashing embeddings "
                             "(word unigrams + character 3-grams, SHA-256)",
                  "match_threshold": SEMANTIC_MATCH_THRESHOLD,
                  "review_threshold": SEMANTIC_REVIEW_THRESHOLD,
                  "catalogue": "bundled SYNTHETIC demonstration catalogue "
                               "(fictitious SYN- codes, not official "
                               "CATMAT/CATSER tables)",
                  "levels": ">=match standardised, >=review candidate for "
                            "human review, else unmatched with no code"}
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


def run_city_mirror(config_path, before_dir, after_dir, lang="pt"):
    """Weekly One-City Mirror diff (Paper 5.5): returns (json_report, markdown)."""
    from .city_mirror import load_config, render_markdown, weekly_report
    config = load_config(config_path)
    report = weekly_report(config, before_dir, after_dir)
    return report, render_markdown(report, lang=lang)


def _main_city_mirror(argv):
    parser = argparse.ArgumentParser(
        prog="vigia-ai city-mirror",
        description="One-City Mirror Kit: weekly diff of one municipality "
                    "(gazette + PNCP procurement + council spending).")
    parser.add_argument("--config", required=True, help="city configuration JSON")
    parser.add_argument("--snapshot-a", "--before", dest="before", required=True,
                        help="older snapshot directory (gazette/procurement/council files)")
    parser.add_argument("--snapshot-b", "--after", dest="after", required=True,
                        help="newer snapshot directory")
    parser.add_argument("--lang", default="pt", choices=["pt", "en", "es"],
                        help="language of the Markdown weekly page")
    parser.add_argument("-o", "--output", help="write the JSON report to this file")
    parser.add_argument("--markdown", help="write the Markdown weekly page to this file")
    args = parser.parse_args(argv)
    report, markdown = run_city_mirror(args.config, args.before, args.after,
                                       lang=args.lang)
    text = json.dumps(report, indent=2, ensure_ascii=False)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    else:
        print(text)
    if args.markdown:
        with open(args.markdown, "w", encoding="utf-8") as fh:
            fh.write(markdown)
    return 0


def _main_dossier(argv):
    parser = argparse.ArgumentParser(
        prog="vigia-ai dossier",
        description="E3: build a technical dossier and/or a DRAFT "
                    "representation from detector JSON reports (Paper 5.11). "
                    "The draft is never sent anywhere by this tool.")
    parser.add_argument("reports", nargs="+", help="detector JSON report files")
    parser.add_argument("--lang", default="pt", choices=["pt", "en", "es"])
    parser.add_argument("--entity", default="",
                        help="body examined, printed on both documents")
    parser.add_argument("-o", "--output", help="write the dossier Markdown here "
                                               "(default: stdout)")
    parser.add_argument("--representation",
                        help="also write the DRAFT representation Markdown here")
    args = parser.parse_args(argv)
    from .dossier import load_report, render_dossier, render_representation
    reports = [load_report(p) for p in args.reports]
    dossier = render_dossier(reports, lang=args.lang, entity=args.entity)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(dossier)
    else:
        print(dossier)
    if args.representation:
        with open(args.representation, "w", encoding="utf-8") as fh:
            fh.write(render_representation(reports, lang=args.lang,
                                           entity=args.entity))
    return 0


def _main_ui(argv):
    parser = argparse.ArgumentParser(
        prog="vigia-ai ui",
        description="E3: local web UI (Paper 5.11) — a self-contained page "
                    "served on 127.0.0.1 only, or written out with --write.")
    parser.add_argument("--lang", default="pt", choices=["pt", "en", "es"])
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--write", help="write the standalone UI HTML to this "
                                        "file instead of serving it")
    args = parser.parse_args(argv)
    from .dossier import render_ui_html, serve_ui
    if args.write:
        with open(args.write, "w", encoding="utf-8") as fh:
            fh.write(render_ui_html(args.lang))
        return 0
    return serve_ui(port=args.port, lang=args.lang)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "city-mirror":
        return _main_city_mirror(argv[1:])
    if argv and argv[0] == "dossier":
        return _main_dossier(argv[1:])
    if argv and argv[0] == "ui":
        return _main_ui(argv[1:])
    parser = argparse.ArgumentParser(
        prog="vigia-ai",
        description="Deterministic public-budget auditing detectors (VIGIA-AI).")
    parser.add_argument("detector",
                        choices=["teto", "idi", "fracionamento", "sobrepreco", "benford", "edital", "regional", "opacity", "compat", "graph", "semantic"])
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
