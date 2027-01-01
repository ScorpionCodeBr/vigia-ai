"""Tests for D3 — local corporate-graph builder + cover/shell heuristics."""

from vigia_ai.cli import run
from vigia_ai.detectors import (
    GRAPH_SIGNAL_WEIGHTS, analyse_graph, build_corporate_graph)


def _rec(company, partner="", address="", tender="", amount=0, won=False,
         founded="", capital=""):
    return {"company": company, "partner": partner, "address": address,
            "tender": tender, "bid_amount": amount, "won": won,
            "founded_months": founded, "share_capital": capital}


PAIR = [
    _rec("Alfa", "Socio X", "Rua 1", "T1", 50000, True, 60, 200000),
    _rec("Beta", "Socio X", "Rua 1", "T1", 52000, False, 60, 200000),
    _rec("Alfa", "Socio X", "Rua 1", "T2", 60000, True, 60, 200000),
    _rec("Beta", "Socio X", "Rua 1", "T2", 61500, False, 60, 200000),
]


def test_graph_nodes_and_edges_are_sorted_and_deduplicated():
    g = build_corporate_graph(PAIR + PAIR[:1])
    assert g.companies == ["Alfa", "Beta"]
    assert g.nodes["partner"] == ["Socio X"]
    assert g.nodes["tender"] == ["T1", "T2"]
    assert ("Socio X", "partner_of", "Alfa") in g.edges
    assert ("Alfa", "won", "T1") in g.edges
    assert ("Beta", "won", "T1") not in g.edges
    assert len(g.edges) == len(set(g.edges))


def test_empty_and_companyless_input_yield_empty_graph():
    assert build_corporate_graph([]).companies == []
    assert analyse_graph([_rec("", "P")]) == []
    assert analyse_graph([]) == []


def test_linked_cover_pair_is_critical_for_both_sides():
    by = {f.company: f for f in analyse_graph(PAIR)}
    for name in ("Alfa", "Beta"):
        f = by[name]
        assert set(f.signals) == {"shared_partner", "shared_address", "cover_bidding"}
        assert f.score == 70 and f.level == "critical" and f.flagged
    assert by["Alfa"].cover_pairs == ["Beta"]
    assert by["Alfa"].shared_partners == {"Socio X": ["Beta"]}
    assert by["Alfa"].tenders_won == 2 and by["Alfa"].total_won == 110000.0
    assert by["Beta"].tenders_won == 0 and by["Beta"].total_won == 0.0


def test_single_cobid_is_not_cover_bidding():
    by = {f.company: f for f in analyse_graph(PAIR[:2])}
    assert "cover_bidding" not in by["Alfa"].signals
    # shared partner + address alone still alert (25 + 15)
    assert by["Alfa"].score == 40 and by["Alfa"].level == "alert"


def test_split_wins_are_not_cover_bidding():
    rows = PAIR[:2] + [
        _rec("Alfa", "Socio X", "Rua 1", "T2", 60000, False, 60, 200000),
        _rec("Beta", "Socio X", "Rua 1", "T2", 61500, True, 60, 200000)]
    by = {f.company: f for f in analyse_graph(rows)}
    assert all("cover_bidding" not in f.signals for f in by.values())


def test_young_thin_winner_is_alert_shell_signal():
    rows = [_rec("Delta", "Solo", "Rua 9", "T9", 90000, True, 6, 5000)]
    f = analyse_graph(rows)[0]
    assert f.signals == ["young_winner", "thin_capital"]
    assert f.score == 30 and f.level == "alert" and f.flagged


def test_old_well_capitalised_independent_winner_is_ok():
    rows = [_rec("Gama", "Solo", "Rua 8", "T8", 40000, True, 120, 500000)]
    f = analyse_graph(rows)[0]
    assert f.signals == [] and f.score == 0 and f.level == "ok" and not f.flagged


def test_young_loser_and_thin_loser_get_no_shell_signals():
    rows = [_rec("Perdedora", "Solo", "Rua 7", "T7", 90000, False, 3, 100)]
    f = analyse_graph(rows)[0]
    assert "young_winner" not in f.signals and "thin_capital" not in f.signals


def test_weights_sum_to_100():
    assert sum(GRAPH_SIGNAL_WEIGHTS.values()) == 100


def test_findings_sorted_by_score_then_name():
    out = analyse_graph(PAIR + [_rec("Gama", "Solo", "Rua 8", "T8", 1, True, 120, 500000)])
    assert [f.company for f in out] == ["Alfa", "Beta", "Gama"]


def test_cli_graph_detector_on_example():
    report = run("graph", "examples/graph.csv")
    assert report["detector"] == "graph"
    assert report["parameters"]["companies"] == 4
    assert report["parameters"]["nodes"] == 14
    by = {f["company"]: f for f in report["findings"]}
    assert by["Alfa Comercial (fictitious)"]["level"] == "critical"
    assert by["Beta Cobertura (fictitious)"]["level"] == "critical"
    assert by["Delta Recente (fictitious)"]["level"] == "alert"
    assert by["Gama Independente (fictitious)"]["level"] == "ok"
    assert sum(1 for f in report["findings"] if f["flagged"]) == 3
