"""Tests for D1 — CATMAT/NCM semantic standardisation prototype."""

from vigia_ai.cli import run
from vigia_ai.detectors import (
    EMBED_DIM, SEMANTIC_MATCH_THRESHOLD, SEMANTIC_REVIEW_THRESHOLD,
    SYNTHETIC_CATALOGUE, cosine_similarity, embed_text, extract_measure,
    standardise_description, standardise_records)


def test_embedding_is_deterministic_normalised_and_fixed_dim():
    a, b = embed_text("Notebook portátil"), embed_text("Notebook portátil")
    assert a == b and len(a) == EMBED_DIM
    assert abs(sum(v * v for v in a) - 1.0) < 1e-9


def test_embedding_ignores_case_accents_and_word_order():
    assert embed_text("NOTEBOOK Portatil") == embed_text("portátil notebook")


def test_empty_description_is_zero_vector_and_unmatched():
    assert all(v == 0.0 for v in embed_text(""))
    assert all(v == 0.0 for v in embed_text("de da do"))
    f = standardise_description("")
    assert f.level == "unmatched" and not f.matched and f.code == ""
    assert cosine_similarity(embed_text(""), embed_text("arroz")) == 0.0


def test_exact_canonical_description_standardises_with_similarity_one():
    f = standardise_description("Notebook portátil")
    assert f.level == "standardised" and f.matched
    assert f.code == "SYN-CATMAT-001" and f.similarity == 1.0
    assert f.ncm_chapter == "84" and f.unit == "un"


def test_free_variants_standardise_to_the_right_entries():
    cases = {
        "Papel sulfite A4 branco": "SYN-CATMAT-002",
        "Arroz branco tipo 1 pacote 5 kg": "SYN-CATMAT-003",
        "Óleo diesel S10": "SYN-CATMAT-004",
        "Insulina medicamento frasco 10 ml": "SYN-CATMAT-005",
        "Mesa escolar de madeira": "SYN-CATMAT-006",
        "Serviço mensal de limpeza predial": "SYN-CATSER-001",
    }
    for text, code in cases.items():
        f = standardise_description(text)
        assert f.code == code and f.matched, text


def test_partial_match_is_review_candidate_not_a_match():
    f = standardise_description("Álcool 70 por cento 1 litro")
    assert f.level == "review" and not f.matched
    assert f.code == "SYN-CATMAT-007"  # candidate offered for human review
    assert SEMANTIC_REVIEW_THRESHOLD <= f.similarity < SEMANTIC_MATCH_THRESHOLD


def test_unrelated_description_is_unmatched_with_no_code():
    for text in ("Parafuso sextavado zincado", "xyzqw florp glibber"):
        f = standardise_description(text)
        assert f.level == "unmatched" and not f.matched
        assert f.code == "" and f.canonical == ""


def test_margin_and_runner_up_are_published():
    f = standardise_description("Notebook portátil 14 polegadas")
    assert f.similarity > f.runner_up_similarity  # runner-up may be negative
    assert abs(f.margin - (f.similarity - f.runner_up_similarity)) < 2e-4


def test_measure_extraction_prefers_mass_volume_and_ignores_model_codes():
    assert extract_measure("Arroz pacote 5 kg") == {"quantity": 5.0, "unit": "kg"}
    assert extract_measure("Insulina frasco 10 ml") == {"quantity": 10.0, "unit": "ml"}
    assert extract_measure("Óleo diesel S10 litro") is None
    assert extract_measure("Notebook portátil") is None
    f = standardise_description("Arroz branco tipo 1 pacote 5 kg")
    assert f.measure == {"quantity": 5.0, "unit": "kg"}


def test_catalogue_is_synthetic_and_thresholds_ordered():
    assert all(e["code"].startswith("SYN-") for e in SYNTHETIC_CATALOGUE)
    assert 0.0 < SEMANTIC_REVIEW_THRESHOLD < SEMANTIC_MATCH_THRESHOLD < 1.0


def test_records_preserve_order_and_custom_catalogue_is_used():
    rows = [{"description": "diesel"}, {"description": "notebook portátil"}]
    out = standardise_records(rows)
    assert [f.code for f in out] == ["SYN-CATMAT-004", "SYN-CATMAT-001"]
    custom = [{"code": "X-1", "system": "CATMAT", "canonical": "Parafuso sextavado",
               "unit": "un", "ncm_chapter": "73"}]
    f = standardise_description("Parafuso sextavado zincado", catalogue=custom)
    assert f.matched and f.code == "X-1" and f.ncm_chapter == "73"


def test_cli_semantic_detector_on_example():
    report = run("semantic", "examples/semantic.csv")
    assert report["detector"] == "semantic"
    assert report["parameters"]["embed_dim"] == EMBED_DIM
    by_desc = {f["description"]: f for f in report["findings"]}
    assert by_desc["Notebook portátil 14 polegadas"]["level"] == "standardised"
    assert by_desc["Álcool 70 por cento 1 litro"]["level"] == "review"
    assert by_desc["Parafuso sextavado zincado"]["level"] == "unmatched"
    assert sum(1 for f in report["findings"] if f["matched"]) == 7
