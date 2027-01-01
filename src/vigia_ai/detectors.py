"""Deterministic anti-fraud detectors (Paper sections 4.1-4.5).

All functions are pure, deterministic and dependency-free (standard library
only), so any third party can reproduce an alert bit-for-bit from the same
input data and parameters.
"""

from __future__ import annotations

import hashlib
import math
import re
import statistics
import unicodedata
from collections import defaultdict
from dataclasses import dataclass, field

# ---------------------------------------------------------------------------
# 4.3 Constitutional ceiling (Art. 37, XI, CF/88) and the IDI index
# ---------------------------------------------------------------------------

#: Default ceiling: monthly subsidy of a Brazilian Supreme Court (STF)
#: minister, the constitutional pay ceiling reference (value in BRL, 2025).
DEFAULT_TETO_BRL = 46366.19

IDI_FT_THRESHOLD = 0.75  # paid in more than 9 of the last 12 months
IDI_UC_THRESHOLD = 0.80  # paid to more than 80% of the career members


@dataclass
class TetoFinding:
    cpf: str
    period: str  # YYYY-MM
    total: float
    teto: float
    excess: float


def check_teto(records, teto=DEFAULT_TETO_BRL):
    """Consolidate all payments per CPF per month and flag ceiling breaches.

    records: iterable of dicts with keys ``cpf``, ``period`` (``YYYY-MM``)
    and ``amount`` (float). Every parcel counts — base pay, commissioned
    functions, bonuses, per-diems, allowances and retroactive payments —
    regardless of the label attached to it.
    """
    totals = defaultdict(float)
    for rec in records:
        totals[(rec["cpf"], rec["period"])] += float(rec["amount"])
    findings = []
    for (cpf, period), total in sorted(totals.items()):
        if total > teto:
            findings.append(
                TetoFinding(cpf=cpf, period=period, total=round(total, 2),
                            teto=teto, excess=round(total - teto, 2))
            )
    return findings


@dataclass
class IdiFinding:
    label: str
    f_t: float
    u_c: float
    r_s: float
    idi: float
    disguised_remuneration: bool


def compute_idi(label, months_paid, career_recipients, career_size,
                mean_amount, subsidy):
    """Índice de Desnaturação Indenizatória (IDI) — Paper section 4.3.

    IDI = f_t * u_c * min(1, r_s / 0.20)

    f_t: temporal frequency = months paid / 12
    u_c: universality = recipients / career size
    r_s: proportion over the subsidy = mean amount / subsidy

    A label classified as indemnity/eventual is flagged as disguised
    remuneration when f_t >= 0.75 and u_c >= 0.80.
    """
    if career_size <= 0:
        raise ValueError("career_size must be positive")
    if subsidy <= 0:
        raise ValueError("subsidy must be positive")
    if not 0 <= months_paid <= 12:
        raise ValueError("months_paid must be between 0 and 12")
    f_t = months_paid / 12.0
    u_c = career_recipients / career_size
    r_s = mean_amount / subsidy
    idi = f_t * u_c * min(1.0, r_s / 0.20)
    return IdiFinding(
        label=label, f_t=round(f_t, 6), u_c=round(u_c, 6),
        r_s=round(r_s, 6), idi=round(idi, 6),
        disguised_remuneration=(f_t >= IDI_FT_THRESHOLD and u_c >= IDI_UC_THRESHOLD),
    )


# ---------------------------------------------------------------------------
# Fracionamento de despesa — Art. 75, Lei nº 14.133/2021
# ---------------------------------------------------------------------------

#: Direct-contracting (dispensa) limits of Art. 75, I and II, of Law
#: 14.133/2021, as updated by Decreto nº 12.343/2024 (BRL).
LIMIT_ART75 = {
    "obras_engenharia": 125451.15,   # Art. 75, I  — works and engineering services
    "compras_servicos": 62725.59,    # Art. 75, II — other services and purchases
}


@dataclass
class FracionamentoFinding:
    ug: str
    subelemento: str
    fiscal_year: int
    category: str
    count: int
    total: float
    limit: float
    excess: float


def check_fracionamento(records, limits=None):
    """Aggregate dispensa purchases per management unit (UG), expense
    sub-element and fiscal year; flag groups whose accumulated total exceeds
    the Art. 75 limit — the signature of improper expense splitting.

    records: dicts with keys ``ug``, ``subelemento``, ``fiscal_year``,
    ``amount`` and ``category`` (``obras_engenharia`` or
    ``compras_servicos``).
    """
    limits = limits or LIMIT_ART75
    agg = {}
    for rec in records:
        key = (rec["ug"], rec["subelemento"], int(rec["fiscal_year"]),
               rec["category"])
        count, total = agg.get(key, (0, 0.0))
        agg[key] = (count + 1, total + float(rec["amount"]))
    findings = []
    for (ug, sub, year, category), (count, total) in sorted(agg.items()):
        limit = limits[category]
        if total > limit:
            findings.append(FracionamentoFinding(
                ug=ug, subelemento=sub, fiscal_year=year, category=category,
                count=count, total=round(total, 2), limit=limit,
                excess=round(total - limit, 2)))
    return findings


# ---------------------------------------------------------------------------
# 4.1 Robust Z-Score overprice detection (median / MAD)
# ---------------------------------------------------------------------------

Z_ALERT = 2.5     # moderate overprice alert
Z_CRITICAL = 3.5  # critical alert / precautionary block


@dataclass
class SobreprecoFinding:
    price: float
    median: float
    mad: float
    z_robusto: float
    level: str  # "ok" | "alert" | "critical"


def robust_z(price, reference_prices):
    """Z_robusto = 0.6745 * (P_contracted - median_ref) / MAD

    MAD = median(|P_i - median_ref|). The median/MAD pair is used instead of
    mean/standard deviation because both are resistant to inflated fraudulent
    quotes. Edge case MAD == 0: z is 0 when price == median, +inf otherwise.
    """
    refs = [float(p) for p in reference_prices]
    if not refs:
        raise ValueError("reference_prices must not be empty")
    median = statistics.median(refs)
    mad = statistics.median([abs(p - median) for p in refs])
    if mad == 0:
        z = 0.0 if float(price) == median else math.inf
    else:
        z = 0.6745 * (float(price) - median) / mad
    if z > Z_CRITICAL:
        level = "critical"
    elif z > Z_ALERT:
        level = "alert"
    else:
        level = "ok"
    return SobreprecoFinding(price=float(price), median=median, mad=mad,
                             z_robusto=(z if math.isinf(z) else round(z, 6)),
                             level=level)


# ---------------------------------------------------------------------------
# 4.5 Benford's Law first-digit forensic check
# ---------------------------------------------------------------------------

BENFORD_EXPECTED = {d: math.log10(1 + 1 / d) for d in range(1, 10)}


@dataclass
class BenfordFinding:
    n: int
    observed: dict = field(default_factory=dict)
    expected: dict = field(default_factory=dict)
    chi_square: float = 0.0
    mad_conformity: float = 0.0
    flag: bool = False


def _first_digit(value):
    v = abs(float(value))
    if v == 0:
        return None
    while v >= 10:
        v /= 10.0
    while v < 1:
        v *= 10.0
    return int(v)


def check_benford(values, chi2_critical=20.09, mad_critical=0.015):
    """First-digit Benford analysis over a set of amounts.

    Returns observed vs. expected proportions, the chi-square statistic
    (df=8; 20.09 is the 0.01 critical value) and the mean absolute deviation
    (MAD conformity; > 0.015 indicates non-conformity under Nigrini's
    first-digit criteria). Empty input yields n=0 and no flag.
    """
    counts = defaultdict(int)
    n = 0
    for v in values:
        d = _first_digit(v)
        if d is not None:
            counts[d] += 1
            n += 1
    if n == 0:
        return BenfordFinding(n=0, expected=dict(BENFORD_EXPECTED))
    observed = {d: counts.get(d, 0) / n for d in range(1, 10)}
    chi2 = sum(
        (counts.get(d, 0) - BENFORD_EXPECTED[d] * n) ** 2 / (BENFORD_EXPECTED[d] * n)
        for d in range(1, 10)
    )
    mad_conf = sum(abs(observed[d] - BENFORD_EXPECTED[d]) for d in range(1, 10)) / 9.0
    return BenfordFinding(
        n=n, observed={str(d): round(observed[d], 6) for d in range(1, 10)},
        expected={str(d): round(BENFORD_EXPECTED[d], 6) for d in range(1, 10)},
        chi_square=round(chi2, 4), mad_conformity=round(mad_conf, 6),
        flag=(chi2 > chi2_critical or mad_conf > mad_critical),
    )


# ---------------------------------------------------------------------------
# 4.6 Central procurement platform — brand-restriction checker
# ---------------------------------------------------------------------------

#: Well-known brands used by the deterministic checker. The list is data,
#: not law: deployments on the central platform extend it from CATMAT and
#: from the unified procurement database itself.
KNOWN_BRANDS = [
    "acer", "apple", "asus", "dell", "hp", "lenovo", "lg", "microsoft",
    "positivo", "samsung", "sony", "xiaomi", "motorola", "philips",
    "electrolux", "bosch", "makita", "toyota", "volkswagen", "fiat", "ford",
]

#: Markers that turn a brand mention into an exclusivity restriction
#: (Portuguese, English, Spanish).
EXCLUSIVITY_MARKERS = [
    "somente", "apenas", "exclusivamente", "unica marca", "única marca",
    "only", "solely", "exclusively", "single brand",
    "solamente", "únicamente", "unicamente", "exclusivamente",
]

#: Equivalence clauses that remove the exclusivity (the specification stays
#: open to technically equivalent offers).
EQUIVALENCE_MARKERS = [
    "ou equivalente", "ou similar", "ou compativel", "ou compatível",
    "or equivalent", "or similar",
    "o equivalente", "o similar",
]


# ---------------------------------------------------------------------------
# D2 — Regionalised reference basket + regionalised Robust Z-Score
# ---------------------------------------------------------------------------

#: Brazilian macro-regions (IBGE codes used across public price panels).
MACRO_REGIONS = {
    "N": "Norte",
    "NE": "Nordeste",
    "CO": "Centro-Oeste",
    "SE": "Sudeste",
    "S": "Sul",
}

#: Minimum number of regional quotes before a regional basket is trusted on
#: its own; below this the check falls back to the pooled national basket and
#: says so in the finding (``basis == "national_fallback"``).
REGIONAL_MIN_SAMPLES = 3

#: Bundled SYNTHETIC regional reference basket: item -> region -> quote list.
#: These prices are fictitious demonstration data, not real market data; a
#: deployment replaces them with quotes collected from public price panels
#: (e.g. PNCP / Painel de Preços) grouped by the supplier's macro-region.
#: The North prices are deliberately higher (freight), which is exactly the
#: effect a single national basket would misread as overpricing.
SYNTHETIC_REGIONAL_BASKET = {
    "arroz_tipo1_5kg": {
        "N": [32.0, 33.0, 34.0, 35.0, 36.0],
        "NE": [27.0, 28.0, 29.0, 30.0, 31.0],
        "CO": [26.0, 27.0, 28.0, 29.0, 30.0],
        "SE": [25.0, 26.0, 27.0, 28.0, 29.0],
        "S": [24.0, 25.0, 26.0, 27.0, 28.0],
    },
    "notebook_educacional": {
        "N": [2500.0, 2600.0, 2700.0, 2800.0, 2900.0],
        "NE": [2250.0, 2350.0, 2450.0, 2550.0, 2650.0],
        "CO": [2150.0, 2250.0, 2350.0, 2450.0, 2550.0],
        "SE": [2100.0, 2200.0, 2300.0, 2400.0, 2500.0],
        "S": [2050.0, 2150.0, 2250.0, 2350.0, 2450.0],
    },
    "diesel_s10_litro": {
        "N": [6.90, 7.00, 7.10, 7.20, 7.30],
        "NE": [6.40, 6.50, 6.60, 6.70, 6.80],
        "CO": [6.30, 6.40, 6.50, 6.60, 6.70],
        "SE": [6.10, 6.20, 6.30, 6.40, 6.50],
        "S": [6.00, 6.10, 6.20, 6.30, 6.40],
    },
}


@dataclass
class BasketEntry:
    item: str
    region: str
    n: int
    median: float
    mad: float
    sufficient: bool


def build_regional_basket(records, min_samples=REGIONAL_MIN_SAMPLES):
    """Group quote records into a regional basket: item -> region -> quotes.

    records: dicts with keys ``item``, ``region`` (macro-region code) and
    ``price``. Returns ``{item: {region: [prices...]}}`` with regions
    validated against :data:`MACRO_REGIONS`. The companion
    :func:`basket_stats` summarises each cell (n, median, MAD, sufficiency).
    """
    basket = {}
    for rec in records:
        region = str(rec["region"]).strip().upper()
        if region not in MACRO_REGIONS:
            raise ValueError(f"unknown macro-region: {rec['region']!r}")
        basket.setdefault(str(rec["item"]), {}).setdefault(region, []).append(
            float(rec["price"]))
    return basket


def basket_stats(basket, min_samples=REGIONAL_MIN_SAMPLES):
    """Per-cell statistics of a basket built by :func:`build_regional_basket`
    (or the bundled synthetic basket): one :class:`BasketEntry` per
    (item, region), sorted by item then region."""
    entries = []
    for item in sorted(basket):
        for region in sorted(basket[item]):
            refs = basket[item][region]
            median = statistics.median(refs)
            mad = statistics.median([abs(p - median) for p in refs])
            entries.append(BasketEntry(
                item=item, region=region, n=len(refs), median=median,
                mad=mad, sufficient=len(refs) >= min_samples))
    return entries


@dataclass
class RegionalFinding:
    item: str
    region: str
    price: float
    basis: str  # "regional" | "national_fallback"
    regional_median: float
    regional_mad: float
    regional_z: float
    regional_level: str  # "ok" | "alert" | "critical"
    national_median: float
    national_mad: float
    national_z: float
    national_level: str
    verdict_differs: bool


def regional_robust_z(price, item, region, basket=None,
                      min_samples=REGIONAL_MIN_SAMPLES):
    """Robust Z-Score of ``price`` against the basket of its OWN region,
    reported side by side with the pooled national score (Paper §5.6).

    A single national basket systematically misjudges regions whose prices
    are structurally higher (freight, distance): a fair price in the North
    can look like overpricing nationally, and real overpricing in the
    Southeast can hide inside the national spread. The regional score is
    therefore the verdict; the national score is kept in the finding so a
    reviewer can see exactly what regionalisation changed
    (``verdict_differs``).

    When the regional cell has fewer than ``min_samples`` quotes, the
    regional score falls back to the national pool and ``basis`` records
    ``"national_fallback"`` — never a silent substitution.
    """
    basket = basket if basket is not None else SYNTHETIC_REGIONAL_BASKET
    region = str(region).strip().upper()
    if region not in MACRO_REGIONS:
        raise ValueError(f"unknown macro-region: {region!r}")
    if item not in basket:
        raise ValueError(f"item not in basket: {item!r}")
    regional_refs = list(basket[item].get(region, []))
    national_refs = [p for refs in basket[item].values() for p in refs]
    if not national_refs:
        raise ValueError(f"basket has no quotes for item: {item!r}")
    national = robust_z(price, national_refs)
    if len(regional_refs) >= min_samples:
        regional = robust_z(price, regional_refs)
        basis = "regional"
    else:
        regional = national
        basis = "national_fallback"
    return RegionalFinding(
        item=item, region=region, price=float(price), basis=basis,
        regional_median=regional.median, regional_mad=regional.mad,
        regional_z=regional.z_robusto, regional_level=regional.level,
        national_median=national.median, national_mad=national.mad,
        national_z=national.z_robusto, national_level=national.level,
        verdict_differs=(regional.level != national.level),
    )


@dataclass
class BrandRestrictionFinding:
    text: str
    brand: str | None
    marker: str | None
    has_equivalence_clause: bool
    flagged: bool


def _normalize(text):
    return " " + " ".join(str(text).lower().split()) + " "


def check_brand_restriction(text, brands=None):
    """Flag tender item descriptions that restrict bidding to a single brand.

    A description is flagged when it (1) names a known brand, (2) carries an
    exclusivity marker ("somente", "apenas", "only", "solamente", ...) and
    (3) has NO equivalence clause ("ou equivalente", "or equivalent",
    "o equivalente"). Brand mentions with an equivalence clause, and purely
    technical specifications with no brand at all, are not flagged: on the
    central platform, procurement is specified by technical characteristics,
    never by brand (Paper section 4.6).
    """
    brands = brands or KNOWN_BRANDS
    norm = _normalize(text)
    brand = next((b for b in brands if f" {b} " in norm or f" {b}," in norm
                  or f" {b}." in norm or norm.strip().endswith(b)), None)
    marker = next((m for m in EXCLUSIVITY_MARKERS if m in norm), None)
    has_eq = any(m in norm for m in EQUIVALENCE_MARKERS)
    flagged = bool(brand and marker and not has_eq)
    return BrandRestrictionFinding(text=str(text), brand=brand, marker=marker,
                                   has_equivalence_clause=has_eq, flagged=flagged)


# ---------------------------------------------------------------------------
# E2 — Portal Opacity Index over synthetic portal snapshots
# ---------------------------------------------------------------------------

#: Boolean dimensions of the Portal Opacity Index (Paper §5.7). Each is a
#: verifiable property of a transparency portal snapshot, not an opinion:
#: the data either is there, in that form, or it is not.
OPACITY_DIMENSIONS = [
    "machine_readable",     # structured data (CSV/JSON), not only scanned PDF
    "bulk_download",        # full-base download in one operation
    "open_api",             # documented open API
    "search",               # search over the published content
    "historical_archive",   # past years remain accessible
    "text_layer",           # documents carry a text layer (not image-only scans)
    "lai_channel",          # Access-to-Information request channel is published
    "data_dictionary",      # fields are documented in a data dictionary
    "open_licence",         # reuse terms / open licence are stated
]

#: Timeliness bands (days since the portal's last update): fresh portals
#: score in full, stale ones in part, abandoned ones not at all.
OPACITY_FRESH_DAYS = 30
OPACITY_STALE_DAYS = 90


def _timeliness_score(days_since_update):
    days = int(days_since_update)
    if days < 0:
        raise ValueError("days_since_update must not be negative")
    if days <= OPACITY_FRESH_DAYS:
        return 1.0
    if days <= OPACITY_STALE_DAYS:
        return 0.5
    return 0.0


def _opacity_level(score):
    if score >= 80:
        return "transparent"
    if score >= 50:
        return "partial"
    if score >= 25:
        return "opaque"
    return "critical"


@dataclass
class OpacityFinding:
    portal: str
    days_since_update: int
    dimensions: dict = field(default_factory=dict)
    timeliness: float = 0.0
    score: float = 0.0
    level: str = "critical"  # transparent | partial | opaque | critical
    missing: list = field(default_factory=list)


def compute_opacity(snapshot):
    """Portal Opacity Index of ONE portal snapshot (Paper §5.7).

    snapshot: dict with key ``portal``, key ``days_since_update`` (int) and
    one boolean per name in :data:`OPACITY_DIMENSIONS`; a missing boolean
    counts as absent (False) and is listed in ``missing`` — never assumed
    present. Score = 100 x (sum of dimensions + timeliness) / 10, so every
    dimension is worth exactly 10 points and the arithmetic can be checked
    by hand from the finding itself.
    """
    dims = {name: bool(snapshot.get(name, False)) for name in OPACITY_DIMENSIONS}
    timeliness = _timeliness_score(snapshot["days_since_update"])
    score = round(100.0 * (sum(dims.values()) + timeliness) / 10.0, 1)
    missing = [name for name, ok in dims.items() if not ok]
    if timeliness == 0.0:
        missing.append("timeliness")
    return OpacityFinding(
        portal=str(snapshot["portal"]), days_since_update=int(snapshot["days_since_update"]),
        dimensions=dims, timeliness=timeliness, score=score,
        level=_opacity_level(score), missing=missing)


def rank_opacity(snapshots):
    """Findings for many snapshots, most opaque first (score ascending,
    portal name as tie-break) — the public ranking order of Paper §5.7."""
    return sorted((compute_opacity(s) for s in snapshots),
                  key=lambda f: (f.score, f.portal))


# ---------------------------------------------------------------------------
# E1 — Budget-line x NCM/CNAE compatibility matrix (PNAE/FUNDEB/SUS)
# ---------------------------------------------------------------------------

#: Demonstration compatibility matrix for earmarked budget lines: programme
#: -> allowed NCM chapters (first 2 digits) and allowed CNAE divisions
#: (first 2 digits). This bundled matrix is SYNTHETIC demonstration data
#: that implements the STRUCTURE defined in the Paper (each earmarked
#: account carries an allowlist of compatible NCM chapters and CNAE
#: divisions); a deployment replaces the lists with the allowlists in
#: force for its own programmes and records that provenance in its report.
#: It is not, by itself, a legal opinion on any real purchase.
COMPAT_MATRIX = {
    "PNAE": {  # school meals: food, agriculture and food trade
        "ncm_chapters": {"01", "02", "03", "04", "05", "07", "08", "09",
                         "10", "11", "12", "15", "16", "17", "18", "19",
                         "20", "21", "22"},
        "cnae_divisions": {"01", "02", "10", "11", "46", "47"},
    },
    "FUNDEB": {  # basic education: books, paper, school material, furniture
        "ncm_chapters": {"39", "40", "48", "49", "84", "85", "90", "94",
                         "95", "96"},
        "cnae_divisions": {"31", "32", "41", "43", "47", "58", "59", "85"},
    },
    "SUS": {  # health: medicines, medical instruments and health services
        "ncm_chapters": {"28", "29", "30", "33", "38", "39", "40", "84",
                         "85", "90", "94"},
        "cnae_divisions": {"21", "32", "38", "46", "81", "86", "87"},
    },
}


def _code_prefix(code):
    """First two digits of an NCM/CNAE code, or None when no code is given.

    Codes may arrive formatted ("0901.21.00", "86.10-1") or bare ("30");
    only the digits matter. A value with fewer than two digits carries no
    chapter/division and is treated as missing, never guessed.
    """
    if code is None:
        return None
    digits = "".join(ch for ch in str(code) if ch.isdigit())
    return digits[:2] if len(digits) >= 2 else None


@dataclass
class CompatFinding:
    program: str
    item: str
    ncm: str | None
    cnae: str | None
    ncm_chapter: str | None
    cnae_division: str | None
    ncm_allowed: bool | None  # None when no NCM code was supplied
    cnae_allowed: bool | None  # None when no CNAE code was supplied
    level: str  # "compatible" | "incompatible" | "unverifiable"
    flagged: bool


def check_compat(program, item, ncm=None, cnae=None, matrix=None):
    """Deterministic budget-line compatibility check (Paper section 5.8).

    Double verification: when BOTH codes are supplied, the purchase is
    compatible only if the NCM chapter AND the supplier CNAE division are
    both on the programme allowlist — one matching code never launders the
    other. When only one code is supplied, the verdict rests on that code
    alone and the other field records ``None``. When neither is supplied
    the level is ``"unverifiable"`` (not compatible, not flagged as
    incompatible): missing codes are reported, never assumed compatible.
    """
    matrix = matrix if matrix is not None else COMPAT_MATRIX
    prog = str(program).strip().upper()
    if prog not in matrix:
        raise ValueError(f"unknown programme: {program!r}")
    allow = matrix[prog]
    chapter = _code_prefix(ncm)
    division = _code_prefix(cnae)
    ncm_allowed = None if chapter is None else chapter in allow["ncm_chapters"]
    cnae_allowed = None if division is None else division in allow["cnae_divisions"]
    checks = [v for v in (ncm_allowed, cnae_allowed) if v is not None]
    if not checks:
        level = "unverifiable"
    elif all(checks):
        level = "compatible"
    else:
        level = "incompatible"
    return CompatFinding(
        program=prog, item=str(item),
        ncm=(str(ncm) if ncm not in (None, "") else None),
        cnae=(str(cnae) if cnae not in (None, "") else None),
        ncm_chapter=chapter, cnae_division=division,
        ncm_allowed=ncm_allowed, cnae_allowed=cnae_allowed,
        level=level, flagged=(level == "incompatible"))


def check_compat_records(records, matrix=None):
    """Apply :func:`check_compat` to record dicts with keys ``program``,
    ``item`` and optional ``ncm`` / ``cnae``, preserving input order."""
    return [check_compat(r["program"], r["item"], ncm=r.get("ncm"),
                         cnae=r.get("cnae"), matrix=matrix) for r in records]


# ---------------------------------------------------------------------------
# D3 — Local corporate-graph builder (QSA-style) + cover-bidding / shell
# ---------------------------------------------------------------------------

#: Minimum co-bids before a pair can be read as cover bidding: the pair must
#: meet in at least this many tenders, one side winning every shared tender
#: and the other winning none of them.
COVER_MIN_COBIDS = 2

#: A winner founded at most this many months before is "young".
SHELL_YOUNG_MONTHS = 12

#: A winner whose total won exceeds this multiple of its share capital is
#: "thinly capitalised" for the contracts it took.
SHELL_CAPITAL_MULTIPLE = 10.0

#: Signal weights (Paper §5.9). Presence-based, never per-occurrence, so the
#: score of a company is bounded in [0, 100] and can be recomputed by hand.
GRAPH_SIGNAL_WEIGHTS = {
    "shared_partner": 25,
    "shared_address": 15,
    "cover_bidding": 30,
    "young_winner": 15,
    "thin_capital": 15,
}


@dataclass
class CorporateGraph:
    nodes: dict = field(default_factory=dict)  # type -> sorted [names]
    edges: list = field(default_factory=list)  # sorted [(src, kind, dst)]
    companies: list = field(default_factory=list)


@dataclass
class GraphFinding:
    company: str
    partners: list = field(default_factory=list)
    addresses: list = field(default_factory=list)
    tenders_bid: int = 0
    tenders_won: int = 0
    total_won: float = 0.0
    shared_partners: dict = field(default_factory=dict)
    shared_addresses: dict = field(default_factory=dict)
    cover_pairs: list = field(default_factory=list)
    signals: list = field(default_factory=list)
    score: int = 0
    level: str = "ok"  # "ok" | "alert" | "critical"
    flagged: bool = False


def _truthy(value):
    return str(value).strip().lower() in {"true", "1", "yes", "y", "sim", "s"}


def build_corporate_graph(records):
    """Build the local QSA-style corporate graph from bid records.

    records: dicts with keys ``company`` and optional ``partner``,
    ``address`` and ``tender`` (+ ``won``). Node types are ``company``,
    ``partner``, ``address`` and ``tender``; edge kinds are ``partner_of``,
    ``located_at``, ``bid_in`` and ``won``. Everything is local and
    deterministic: nodes and edges are returned sorted, duplicates removed.
    Rows without a company name carry no graph information and are skipped.
    """
    nodes = {"company": set(), "partner": set(), "address": set(), "tender": set()}
    edges = set()
    for rec in records:
        company = str(rec.get("company") or "").strip()
        if not company:
            continue
        nodes["company"].add(company)
        partner = str(rec.get("partner") or "").strip()
        if partner:
            nodes["partner"].add(partner)
            edges.add((partner, "partner_of", company))
        address = str(rec.get("address") or "").strip()
        if address:
            nodes["address"].add(address)
            edges.add((company, "located_at", address))
        tender = str(rec.get("tender") or "").strip()
        if tender:
            nodes["tender"].add(tender)
            edges.add((company, "bid_in", tender))
            if _truthy(rec.get("won", "")):
                edges.add((company, "won", tender))
    return CorporateGraph(
        nodes={k: sorted(v) for k, v in nodes.items()},
        edges=sorted(edges), companies=sorted(nodes["company"]))


def analyse_graph(records):
    """Cover-bidding and shell-company heuristics over the corporate graph.

    One finding per company, sorted by score descending then company name.
    Signals (presence-based, weights in :data:`GRAPH_SIGNAL_WEIGHTS`):
    ``shared_partner`` / ``shared_address`` — a partner or address shared
    with another company; ``cover_bidding`` — a pair meeting in at least
    :data:`COVER_MIN_COBIDS` tenders where one side won every shared tender
    and the other won none (both sides carry the signal: the winner as the
    beneficiary, the loser as the cover); ``young_winner`` — won a tender
    while founded at most :data:`SHELL_YOUNG_MONTHS` months earlier;
    ``thin_capital`` — total won above :data:`SHELL_CAPITAL_MULTIPLE` times
    the share capital. Levels: score >= 50 ``critical``, >= 25 ``alert``.
    A signal is a qualified indication, never proof of a cartel or a shell.
    """
    records = list(records)
    graph = build_corporate_graph(records)
    partners_of, addresses_of = {}, {}
    bids, wins, won_amount = {}, {}, {}
    founded, capital = {}, {}
    seen_win = set()
    for rec in records:
        company = str(rec.get("company") or "").strip()
        if not company:
            continue
        partners_of.setdefault(company, set())
        addresses_of.setdefault(company, set())
        bids.setdefault(company, set())
        wins.setdefault(company, set())
        if str(rec.get("partner") or "").strip():
            partners_of[company].add(str(rec["partner"]).strip())
        if str(rec.get("address") or "").strip():
            addresses_of[company].add(str(rec["address"]).strip())
        tender = str(rec.get("tender") or "").strip()
        if tender:
            bids[company].add(tender)
            if _truthy(rec.get("won", "")):
                wins[company].add(tender)
                key = (company, tender)
                if key not in seen_win:
                    seen_win.add(key)
                    try:
                        won_amount[company] = won_amount.get(company, 0.0) + float(rec.get("bid_amount") or 0)
                    except (TypeError, ValueError):
                        pass
        for store, key in ((founded, "founded_months"), (capital, "share_capital")):
            raw = rec.get(key)
            if raw not in (None, ""):
                try:
                    val = float(raw)
                except (TypeError, ValueError):
                    continue
                store[company] = min(store[company], val) if company in store else val

    def _shared(mapping):
        by_key = {}
        for comp, keys in mapping.items():
            for k in keys:
                by_key.setdefault(k, set()).add(comp)
        out = {}
        for comp, keys in mapping.items():
            shared = {k: sorted(by_key[k] - {comp}) for k in sorted(keys)
                      if len(by_key[k]) > 1}
            out[comp] = shared
        return out

    shared_partners = _shared(partners_of)
    shared_addresses = _shared(addresses_of)
    cover = {c: set() for c in graph.companies}
    for i, a in enumerate(graph.companies):
        for b in graph.companies[i + 1:]:
            common = bids.get(a, set()) & bids.get(b, set())
            if len(common) < COVER_MIN_COBIDS:
                continue
            a_won = common & wins.get(a, set())
            b_won = common & wins.get(b, set())
            if (len(a_won) == len(common) and not b_won) or (
                    len(b_won) == len(common) and not a_won):
                cover[a].add(b)
                cover[b].add(a)
    findings = []
    for company in graph.companies:
        signals = []
        if shared_partners.get(company):
            signals.append("shared_partner")
        if shared_addresses.get(company):
            signals.append("shared_address")
        if cover.get(company):
            signals.append("cover_bidding")
        total_won = round(won_amount.get(company, 0.0), 2)
        if wins.get(company) and company in founded and founded[company] <= SHELL_YOUNG_MONTHS:
            signals.append("young_winner")
        if total_won > 0 and company in capital and capital[company] > 0 and (
                total_won > SHELL_CAPITAL_MULTIPLE * capital[company]):
            signals.append("thin_capital")
        score = sum(GRAPH_SIGNAL_WEIGHTS[s] for s in signals)
        level = "critical" if score >= 50 else "alert" if score >= 25 else "ok"
        findings.append(GraphFinding(
            company=company, partners=sorted(partners_of.get(company, set())),
            addresses=sorted(addresses_of.get(company, set())),
            tenders_bid=len(bids.get(company, set())),
            tenders_won=len(wins.get(company, set())), total_won=total_won,
            shared_partners=shared_partners.get(company, {}),
            shared_addresses=shared_addresses.get(company, {}),
            cover_pairs=sorted(cover.get(company, set())), signals=signals,
            score=score, level=level, flagged=(level != "ok")))
    return sorted(findings, key=lambda f: (-f.score, f.company))


#: Bundled SYNTHETIC portal snapshots: fictitious portals only, created to
#: demonstrate and test the index across its whole range. They do not
#: describe any real portal or public body.
SYNTHETIC_PORTAL_SNAPSHOTS = [
    {"portal": "Portal Alfa (fictitious)", "days_since_update": 3,
     "machine_readable": True, "bulk_download": True, "open_api": True,
     "search": True, "historical_archive": True, "text_layer": True,
     "lai_channel": True, "data_dictionary": True, "open_licence": True},
    {"portal": "Portal Beta (fictitious)", "days_since_update": 45,
     "machine_readable": True, "bulk_download": False, "open_api": False,
     "search": True, "historical_archive": True, "text_layer": True,
     "lai_channel": True, "data_dictionary": False, "open_licence": True},
    {"portal": "Portal Delta (fictitious)", "days_since_update": 60,
     "machine_readable": True, "bulk_download": False, "open_api": False,
     "search": True, "historical_archive": False, "text_layer": False,
     "lai_channel": True, "data_dictionary": False, "open_licence": False},
    {"portal": "Portal Gama (fictitious)", "days_since_update": 120,
     "machine_readable": False, "bulk_download": False, "open_api": False,
     "search": True, "historical_archive": False, "text_layer": False,
     "lai_channel": True, "data_dictionary": False, "open_licence": False},
]


# ---------------------------------------------------------------------------
# D1 — CATMAT/NCM semantic standardisation prototype (local embeddings)
# ---------------------------------------------------------------------------
#
# Paper §4.1 step 1, as a *prototype*: free-text tender descriptions are
# mapped to the closest entry of a standardised catalogue (CATMAT/CATSER
# code + NCM chapter) by cosine similarity over dense vectors. The vectors
# here are deterministic *hashing embeddings* built locally from word and
# character n-gram features — no external model, no network, no download —
# so every mapping is reproducible bit-for-bit on any machine. A production
# deployment can swap the encoder for a trained language model behind the
# same interface; the thresholds, the catalogue contract and the honesty
# rules (a weak match is never presented as a standardisation) stay.

#: Embedding dimension of the local hashing encoder.
EMBED_DIM = 128

#: Similarity at or above which a description is standardised to the best
#: catalogue entry.
SEMANTIC_MATCH_THRESHOLD = 0.45

#: Similarity at or above which (but below the match threshold) the best
#: entry is offered as a candidate for human review — never as a match.
SEMANTIC_REVIEW_THRESHOLD = 0.25

#: Bundled SYNTHETIC demonstration catalogue. Codes are fictitious
#: demonstration identifiers (``SYN-`` prefix), NOT real CATMAT/CATSER
#: codes; the NCM chapters are the real chapter numbers the fictitious
#: entries would fall under. A deployment replaces this catalogue with the
#: official CATMAT/CATSER and NCM tables in force and records that
#: provenance in its report.
SYNTHETIC_CATALOGUE = [
    {"code": "SYN-CATMAT-001", "system": "CATMAT", "canonical": "Notebook portátil",
     "unit": "un", "ncm_chapter": "84"},
    {"code": "SYN-CATMAT-002", "system": "CATMAT", "canonical": "Papel A4 para impressão",
     "unit": "resma", "ncm_chapter": "48"},
    {"code": "SYN-CATMAT-003", "system": "CATMAT", "canonical": "Arroz branco tipo 1",
     "unit": "kg", "ncm_chapter": "10"},
    {"code": "SYN-CATMAT-004", "system": "CATMAT", "canonical": "Óleo diesel",
     "unit": "l", "ncm_chapter": "27"},
    {"code": "SYN-CATMAT-005", "system": "CATMAT", "canonical": "Medicamento insulina",
     "unit": "frasco", "ncm_chapter": "30"},
    {"code": "SYN-CATMAT-006", "system": "CATMAT", "canonical": "Mesa escolar de madeira",
     "unit": "un", "ncm_chapter": "94"},
    {"code": "SYN-CATMAT-007", "system": "CATMAT", "canonical": "Álcool etílico 70%",
     "unit": "l", "ncm_chapter": "22"},
    {"code": "SYN-CATSER-001", "system": "CATSER", "canonical": "Serviço de limpeza predial",
     "unit": "mes", "ncm_chapter": ""},
]

_STOPWORDS = {
    "a", "o", "as", "os", "de", "da", "do", "das", "dos", "e", "em", "para",
    "com", "sem", "tipo", "unidade", "un", "und",
}

_MEASURE_RE = re.compile(
    r"(?<![a-z0-9])(\d+(?:[.,]\d+)?)\s*(kg|g|mg|l|ml|litros?|quilos?|gramas?|resmas?|"
    r"pacotes?|caixas?|frascos?|unidades?|un|und|mes|meses)\b")

#: Mass/volume units outrank packaging units when both appear ("pacote 5 kg"
#: is a 5 kg item, not a quantity of one).
_MEASURE_PRIMARY = {"kg", "g", "mg", "l", "ml"}

_MEASURE_CANON = {
    "litro": "l", "litros": "l", "quilo": "kg", "quilos": "kg",
    "grama": "g", "gramas": "g", "resma": "resma", "resmas": "resma",
    "pacote": "pacote", "pacotes": "pacote", "caixa": "caixa",
    "caixas": "caixa", "frasco": "frasco", "frascos": "frasco",
    "unidade": "un", "unidades": "un", "und": "un", "meses": "mes",
}


def _semantic_tokens(text):
    """Normalised content tokens: lowercase, accents stripped, stopwords out."""
    raw = unicodedata.normalize("NFKD", str(text or "").lower())
    raw = "".join(c for c in raw if not unicodedata.combining(c))
    return [t for t in re.findall(r"[a-z0-9]+", raw) if t not in _STOPWORDS]


def embed_text(text, dim=EMBED_DIM):
    """Deterministic local hashing embedding of a description.

    Features are word unigrams (weight 1.0) and character 3-grams of each
    word (weight 0.5, so spelling variants and inflections still land near
    each other), hashed with SHA-256 into ``dim`` buckets with a signed
    projection, then L2-normalised. Pure function of the text: the same
    description always yields the same vector, on any machine, offline.
    An empty/contentless description yields the zero vector.
    """
    vec = [0.0] * dim
    for token in _semantic_tokens(text):
        features = [(token, 1.0)]
        padded = f"#{token}#"
        features += [(padded[i:i + 3], 0.5) for i in range(len(padded) - 2)]
        for feat, weight in features:
            digest = hashlib.sha256(feat.encode("utf-8")).digest()
            bucket = int.from_bytes(digest[:4], "big") % dim
            sign = 1.0 if digest[4] % 2 == 0 else -1.0
            vec[bucket] += sign * weight
    norm = math.sqrt(sum(v * v for v in vec))
    if norm == 0.0:
        return vec
    return [v / norm for v in vec]


def cosine_similarity(a, b):
    """Cosine similarity of two vectors (0.0 when either is the zero vector)."""
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    if na == 0.0 or nb == 0.0:
        return 0.0
    return sum(x * y for x, y in zip(a, b)) / (na * nb)


def extract_measure(text):
    """First explicit quantity+unit in a description, normalised.

    Returns ``{"quantity": float, "unit": str}`` or ``None`` when the text
    carries no measure (Paper §4.1: unit of measure and volume/weight are
    extracted alongside the standardised code, never invented).
    """
    raw = unicodedata.normalize("NFKD", str(text or "").lower())
    raw = "".join(c for c in raw if not unicodedata.combining(c))
    matches = list(_MEASURE_RE.finditer(raw))
    if not matches:
        return None
    chosen = next((m for m in matches
                   if _MEASURE_CANON.get(m.group(2), m.group(2)) in _MEASURE_PRIMARY),
                  matches[0])
    unit = _MEASURE_CANON.get(chosen.group(2), chosen.group(2))
    return {"quantity": float(chosen.group(1).replace(",", ".")), "unit": unit}


@dataclass
class SemanticFinding:
    description: str
    code: str = ""
    system: str = ""
    canonical: str = ""
    unit: str = ""
    ncm_chapter: str = ""
    similarity: float = 0.0
    runner_up_similarity: float = 0.0
    margin: float = 0.0
    measure: object = None
    level: str = "unmatched"  # "standardised" | "review" | "unmatched"
    matched: bool = False


def standardise_description(description, catalogue=None,
                            match_threshold=SEMANTIC_MATCH_THRESHOLD,
                            review_threshold=SEMANTIC_REVIEW_THRESHOLD):
    """Map one free-text description to its closest catalogue entry.

    Levels: best similarity >= ``match_threshold`` -> ``standardised``
    (``matched`` true, code filled); >= ``review_threshold`` ->
    ``review`` (best entry offered as a candidate, code still filled so a
    human can judge it, ``matched`` false); below -> ``unmatched`` with no
    code at all — a weak resemblance is never dressed up as a mapping.
    The runner-up similarity and the margin are published so a reviewer can
    see when two entries compete for the same description.
    """
    catalogue = SYNTHETIC_CATALOGUE if catalogue is None else catalogue
    query = embed_text(description)
    scored = sorted(
        ((cosine_similarity(query, embed_text(e["canonical"])), e)
         for e in catalogue),
        key=lambda p: (-p[0], p[1]["code"]))
    if not scored:
        return SemanticFinding(description=str(description or ""))
    best_sim, best = scored[0]
    runner = scored[1][0] if len(scored) > 1 else 0.0
    finding = SemanticFinding(
        description=str(description or ""),
        similarity=round(best_sim, 4),
        runner_up_similarity=round(runner, 4),
        margin=round(best_sim - runner, 4),
        measure=extract_measure(description))
    if best_sim >= review_threshold:
        finding.code = best["code"]
        finding.system = best["system"]
        finding.canonical = best["canonical"]
        finding.unit = best["unit"]
        finding.ncm_chapter = best["ncm_chapter"]
    if best_sim >= match_threshold:
        finding.level = "standardised"
        finding.matched = True
    elif best_sim >= review_threshold:
        finding.level = "review"
    return finding


def standardise_records(records, catalogue=None):
    """Apply :func:`standardise_description` to record dicts with a
    ``description`` key, preserving input order."""
    return [standardise_description(r.get("description", ""), catalogue=catalogue)
            for r in records]
