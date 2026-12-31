"""One-City Mirror Kit (Paper section 5.5) — municipal scaling, one city
at a time.

National civic-auditing projects have declared, in their own words, that
they cannot scale to states and municipalities because public data at
those levels is not standardised. This module takes the opposite route:
a forkable, replicable kit that mirrors ONE municipality end-to-end —
official gazettes, PNCP procurement and city-council (camara) spending —
and produces a reproducible weekly diff: "what changed this week".

Everything here is pure standard library, deterministic and local-first,
following the reproducibility pattern of the detector engine: every file
and every record carries a SHA-256 hash, and every report carries the
code version and the parameters used.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
from dataclasses import dataclass, field
from pathlib import Path

from . import __version__
from .detectors import check_brand_restriction, check_fracionamento, robust_z

#: Source kinds mirrored for a city. File names inside a snapshot
#: directory are ``<kind>.json`` or ``<kind>.csv``.
SOURCE_KINDS = ("gazette", "procurement", "council")


# ---------------------------------------------------------------------------
# Hashing helpers
# ---------------------------------------------------------------------------

def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def record_hash(record: dict) -> str:
    """SHA-256 of the canonical JSON encoding of one record."""
    canonical = json.dumps(record, sort_keys=True, ensure_ascii=False,
                           separators=(",", ":"))
    return sha256_bytes(canonical.encode("utf-8"))


# ---------------------------------------------------------------------------
# City configuration (JSON — stdlib only, no YAML dependency)
# ---------------------------------------------------------------------------

@dataclass
class CityConfig:
    name: str
    uf: str
    ibge_code: str
    sources: dict = field(default_factory=dict)  # kind -> {"url":..., "format":...}

    def to_dict(self):
        return {"name": self.name, "uf": self.uf, "ibge_code": self.ibge_code,
                "sources": self.sources}


def load_config(path) -> CityConfig:
    """Load and validate a city configuration file (JSON).

    Required keys: ``name``, ``uf`` (2 letters), ``ibge_code`` (7 digits).
    ``sources`` maps each source kind (gazette / procurement / council) to
    an object with at least a ``url`` — where the citizen obtains that
    source for their city.
    """
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    for key in ("name", "uf", "ibge_code"):
        if not data.get(key):
            raise ValueError(f"city config missing required key: {key}")
    if len(str(data["uf"])) != 2:
        raise ValueError("uf must have exactly 2 characters")
    if not (str(data["ibge_code"]).isdigit() and len(str(data["ibge_code"])) == 7):
        raise ValueError("ibge_code must have exactly 7 digits")
    sources = data.get("sources", {})
    for kind in sources:
        if kind not in SOURCE_KINDS:
            raise ValueError(f"unknown source kind in config: {kind}")
    return CityConfig(name=str(data["name"]), uf=str(data["uf"]),
                      ibge_code=str(data["ibge_code"]), sources=sources)


# ---------------------------------------------------------------------------
# Snapshot ingestion
# ---------------------------------------------------------------------------

@dataclass
class Snapshot:
    kind: str
    source_file: str
    file_sha256: str
    records: dict = field(default_factory=dict)       # id -> record (dict)
    record_hashes: dict = field(default_factory=dict)  # id -> sha256

    @property
    def count(self):
        return len(self.records)


def _read_records(path: Path):
    if path.suffix.lower() == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            data = data.get("records", [])
        return [dict(r) for r in data]
    if path.suffix.lower() == ".csv":
        text = path.read_text(encoding="utf-8")
        return [dict(r) for r in csv.DictReader(io.StringIO(text))]
    raise ValueError(f"unsupported snapshot file format: {path.name}")


def ingest_snapshot(path, kind) -> Snapshot:
    """Ingest one snapshot export (JSON or CSV) of one source kind.

    Every record must carry a unique ``id``. The snapshot stores the
    SHA-256 of the whole file and the SHA-256 of each record, so any
    later tampering — of the file or of a single record — is detectable.
    """
    if kind not in SOURCE_KINDS:
        raise ValueError(f"unknown source kind: {kind}")
    path = Path(path)
    records, hashes = {}, {}
    for rec in _read_records(path):
        rid = rec.get("id")
        if rid is None or str(rid) == "":
            raise ValueError(f"record without 'id' in {path.name}")
        rid = str(rid)
        if rid in records:
            raise ValueError(f"duplicate record id '{rid}' in {path.name}")
        records[rid] = rec
        hashes[rid] = record_hash(rec)
    return Snapshot(kind=kind, source_file=str(path),
                    file_sha256=sha256_file(path),
                    records=records, record_hashes=hashes)


def ingest_snapshot_dir(directory) -> dict:
    """Ingest every ``<kind>.json``/``<kind>.csv`` found in a directory.

    Returns {kind: Snapshot} for the kinds present; missing kinds are
    simply absent (a city may start with a single source).
    """
    directory = Path(directory)
    found = {}
    for kind in SOURCE_KINDS:
        for suffix in (".json", ".csv"):
            candidate = directory / f"{kind}{suffix}"
            if candidate.exists():
                found[kind] = ingest_snapshot(candidate, kind)
                break
    return found


# ---------------------------------------------------------------------------
# Weekly diff
# ---------------------------------------------------------------------------

@dataclass
class KindDiff:
    kind: str
    added: list = field(default_factory=list)    # ids only in the new snapshot
    removed: list = field(default_factory=list)  # ids only in the old snapshot
    changed: list = field(default_factory=list)  # {"id", "fields": {f: {"old","new"}}}
    unchanged_count: int = 0

    def to_dict(self):
        return {"kind": self.kind, "added": self.added, "removed": self.removed,
                "changed": self.changed, "unchanged_count": self.unchanged_count,
                "added_count": len(self.added), "removed_count": len(self.removed),
                "changed_count": len(self.changed)}


def diff_snapshots(old: Snapshot | None, new: Snapshot | None) -> KindDiff:
    """Compare two snapshots of the same kind: new, removed and changed
    records, with the exact field-level changes for the changed ones."""
    kind = (new or old).kind
    old_records = old.records if old else {}
    new_records = new.records if new else {}
    diff = KindDiff(kind=kind)
    diff.added = sorted(set(new_records) - set(old_records))
    diff.removed = sorted(set(old_records) - set(new_records))
    for rid in sorted(set(old_records) & set(new_records)):
        if old.record_hashes[rid] == new.record_hashes[rid]:
            diff.unchanged_count += 1
            continue
        fields = {}
        keys = sorted(set(old_records[rid]) | set(new_records[rid]))
        for key in keys:
            ov, nv = old_records[rid].get(key), new_records[rid].get(key)
            if ov != nv:
                fields[key] = {"old": ov, "new": nv}
        diff.changed.append({"id": rid, "fields": fields})
    return diff


# ---------------------------------------------------------------------------
# Detectors over mirrored procurement data
# ---------------------------------------------------------------------------

def run_procurement_detectors(records) -> dict:
    """Run the applicable VIGIA-AI detectors over mirrored procurement
    records (the newer snapshot of a weekly run).

    - brand restriction (Paper 4.6): every record with a ``description``;
    - expense splitting (Art. 75): records carrying ``ug``,
      ``subelemento``, ``fiscal_year``, ``amount`` and ``category``;
    - robust Z-Score overpricing: records carrying ``price`` and
      ``reference_prices`` (';'-separated string or list).
    """
    brand = []
    for rec in records:
        if rec.get("description"):
            finding = check_brand_restriction(str(rec["description"]))
            if finding.flagged:
                brand.append({"id": str(rec.get("id", "")),
                              "brand": finding.brand, "marker": finding.marker})
    splitting_rows = [r for r in records
                      if all(k in r for k in ("ug", "subelemento",
                                              "fiscal_year", "amount", "category"))]
    splitting = [{"ug": f.ug, "subelemento": f.subelemento,
                  "fiscal_year": f.fiscal_year, "category": f.category,
                  "count": f.count, "total": f.total, "limit": f.limit,
                  "excess": f.excess}
                 for f in check_fracionamento(splitting_rows)] if splitting_rows else []
    overprice = []
    for rec in records:
        refs = rec.get("reference_prices")
        if rec.get("price") in (None, "") or not refs:
            continue
        if isinstance(refs, str):
            refs = [x for x in refs.split(";") if x.strip()]
        finding = robust_z(float(rec["price"]), [float(x) for x in refs])
        if finding.level != "ok":
            overprice.append({"id": str(rec.get("id", "")),
                              "price": finding.price, "z_robusto": finding.z_robusto,
                              "level": finding.level})
    return {"brand_restrictions": brand, "expense_splitting": splitting,
            "overpricing": overprice,
            "findings_count": len(brand) + len(splitting) + len(overprice)}


# ---------------------------------------------------------------------------
# Weekly report
# ---------------------------------------------------------------------------

def weekly_report(config: CityConfig, before_dir, after_dir) -> dict:
    """Build the full weekly-diff report comparing two snapshot
    directories for one configured city."""
    before = ingest_snapshot_dir(before_dir)
    after = ingest_snapshot_dir(after_dir)
    kinds = [k for k in SOURCE_KINDS if k in before or k in after]
    diffs = {k: diff_snapshots(before.get(k), after.get(k)).to_dict() for k in kinds}
    manifest = {}
    for label, snaps in (("before", before), ("after", after)):
        manifest[label] = {k: {"file": snaps[k].source_file,
                               "file_sha256": snaps[k].file_sha256,
                               "records": snaps[k].count}
                           for k in snaps}
    procurement_after = list(after["procurement"].records.values()) \
        if "procurement" in after else []
    detectors = run_procurement_detectors(procurement_after)
    summary = {
        "added": sum(d["added_count"] for d in diffs.values()),
        "removed": sum(d["removed_count"] for d in diffs.values()),
        "changed": sum(d["changed_count"] for d in diffs.values()),
        "unchanged": sum(d["unchanged_count"] for d in diffs.values()),
    }
    return {
        "tool": "vigia-ai",
        "version": __version__,
        "report": "city-mirror-weekly-diff",
        "city": config.to_dict(),
        "parameters": {"source_kinds": list(SOURCE_KINDS),
                       "detectors_on_after_snapshot": ["edital", "fracionamento",
                                                       "sobrepreco"]},
        "snapshots": manifest,
        "summary": summary,
        "diff": diffs,
        "detector_findings": detectors,
    }


_TITLES = {
    "pt": {
        "gazette": "Diário Oficial — novos atos",
        "procurement": "Licitações (PNCP) — novos editais e contratos",
        "council": "Câmara Municipal — novas despesas",
    },
    "en": {
        "gazette": "Official gazette — new acts",
        "procurement": "Procurement (PNCP) — new tenders and contracts",
        "council": "City council — new expenses",
    },
    "es": {
        "gazette": "Diario Oficial — nuevos actos",
        "procurement": "Licitaciones (PNCP) — nuevos pliegos y contratos",
        "council": "Concejo Municipal — nuevos gastos",
    },
}


def render_markdown(report: dict, lang: str = "pt") -> str:
    """Render the weekly diff as a human-readable Markdown page — the
    'what changed this week' page a citizen reads (or a fork publishes)."""
    city = report["city"]
    s = report["summary"]
    if lang == "en":
        head = f"# What changed this week — {city['name']} ({city['uf']})"
        intro = (f"One-City Mirror weekly diff. Added: **{s['added']}** · "
                 f"Removed: **{s['removed']}** · Changed: **{s['changed']}** · "
                 f"Unchanged: {s['unchanged']}. Anomaly = qualified indication, "
                 f"never a conviction.")
        det_head = "## Detector findings on the newer procurement snapshot"
        none = "_No changes in this source this week._"
    elif lang == "es":
        head = f"# Qué cambió esta semana — {city['name']} ({city['uf']})"
        intro = (f"Diff semanal del Espejo de Una Ciudad. Nuevos: **{s['added']}** · "
                 f"Eliminados: **{s['removed']}** · Modificados: **{s['changed']}** · "
                 f"Sin cambios: {s['unchanged']}. Anomalía = indicio calificado, "
                 f"nunca una condena.")
        det_head = "## Hallazgos de los detectores en la foto más reciente de licitaciones"
        none = "_Sin cambios en esta fuente esta semana._"
    else:
        head = f"# O que mudou esta semana — {city['name']} ({city['uf']})"
        intro = (f"Diff semanal do Espelho de Uma Cidade. Novos: **{s['added']}** · "
                 f"Removidos: **{s['removed']}** · Alterados: **{s['changed']}** · "
                 f"Sem alteração: {s['unchanged']}. Anomalia = indício qualificado, "
                 f"nunca condenação.")
        det_head = "## Achados dos detectores no snapshot mais recente de licitações"
        none = "_Sem mudanças nesta fonte nesta semana._"
    lines = [head, "", intro, ""]
    for kind in SOURCE_KINDS:
        d = report["diff"].get(kind)
        if d is None:
            continue
        lines.append(f"## {_TITLES.get(lang, _TITLES['en'])[kind]}")
        lines.append("")
        if not (d["added"] or d["removed"] or d["changed"]):
            lines.append(none)
            lines.append("")
            continue
        for rid in d["added"]:
            lines.append(f"- **NEW** `{rid}`")
        for rid in d["removed"]:
            lines.append(f"- **REMOVED** `{rid}`")
        for change in d["changed"]:
            parts = "; ".join(
                f"{f}: {v['old']} → {v['new']}" for f, v in change["fields"].items())
            lines.append(f"- **CHANGED** `{change['id']}` — {parts}")
        lines.append("")
    det = report["detector_findings"]
    lines.append(det_head)
    lines.append("")
    det_labels = {
        "pt": ("Restrições de marca sinalizadas", "Grupos de fracionamento sinalizados",
               "Alertas de sobrepreço"),
        "en": ("Brand restrictions flagged", "Expense-splitting groups flagged",
               "Overpricing alerts"),
        "es": ("Restricciones de marca señaladas", "Grupos de fraccionamiento señalados",
               "Alertas de sobreprecio"),
    }
    l_brand, l_split, l_over = det_labels.get(lang, det_labels["en"])
    lines.append(f"- {l_brand}: **{len(det['brand_restrictions'])}**")
    lines.append(f"- {l_split}: **{len(det['expense_splitting'])}**")
    lines.append(f"- {l_over}: **{len(det['overpricing'])}**")
    for item in det["brand_restrictions"]:
        lines.append(f"  - `{item['id']}`: brand '{item['brand']}' "
                     f"(marker '{item['marker']}')")
    lines.append("")
    lines.append(f"Generated by vigia-ai {report['version']} · city IBGE "
                 f"{city['ibge_code']} · snapshot hashes in the JSON report.")
    lines.append("")
    return "\n".join(lines)
