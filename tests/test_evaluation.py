"""Tests for the evaluation runner."""

import json
from pathlib import Path
from unittest.mock import MagicMock

from legal_rag.infrastructure.evaluation import (
    compute_recall_at_k,
    compute_relation_coverage,
    load_evaluation_set,
    run_evaluation,
)


def test_load_evaluation_set(tmp_path: Path) -> None:
    """Test loading evaluation queries from JSONL file."""
    queries_file = tmp_path / "queries.jsonl"
    queries_file.write_text(
        '{"query": "test1", "expected_uris": ["uri1"], "expected_relations": []}\n'
        '{"query": "test2", "expected_uris": ["uri2"], "expected_relations": []}\n',
        encoding="utf-8",
    )

    queries = load_evaluation_set(queries_file)

    assert len(queries) == 2
    assert queries[0]["query"] == "test1"
    assert queries[1]["query"] == "test2"


def test_compute_recall_at_k_perfect() -> None:
    """Test recall@k with perfect retrieval."""
    predicted = ["uri1", "uri2", "uri3"]
    expected = ["uri1", "uri2"]

    recall = compute_recall_at_k(predicted, expected, k=3)

    assert recall == 1.0


def test_compute_recall_at_k_partial() -> None:
    """Test recall@k with partial retrieval."""
    predicted = ["uri1", "uri3", "uri4"]
    expected = ["uri1", "uri2"]

    recall = compute_recall_at_k(predicted, expected, k=3)

    assert recall == 0.5  # 1 out of 2 expected


def test_compute_recall_at_k_none() -> None:
    """Test recall@k with no relevant retrieval."""
    predicted = ["uri3", "uri4", "uri5"]
    expected = ["uri1", "uri2"]

    recall = compute_recall_at_k(predicted, expected, k=3)

    assert recall == 0.0


def test_compute_recall_at_k_empty_expected() -> None:
    """Test recall@k with no expected entities."""
    predicted = ["uri1", "uri2"]
    expected: list[str] = []

    recall = compute_recall_at_k(predicted, expected, k=3)

    assert recall == 1.0  # No expected, perfect score


def test_compute_recall_at_k_limits_to_k() -> None:
    """Test that recall@k only considers top-k results."""
    predicted = ["uri3", "uri4", "uri1", "uri2"]
    expected = ["uri1", "uri2"]

    recall = compute_recall_at_k(predicted, expected, k=2)

    assert recall == 0.0  # uri1 and uri2 are at positions 3 and 4, not in top-2


def test_compute_relation_coverage_perfect() -> None:
    """Test relation coverage with perfect retrieval."""
    predicted = [
        {"source": "uri1", "predicate": "rel1", "target": "uri2"},
        {"source": "uri2", "predicate": "rel2", "target": "uri3"},
    ]
    expected = [
        {"source": "uri1", "predicate": "rel1", "target": "uri2"},
        {"source": "uri2", "predicate": "rel2", "target": "uri3"},
    ]

    coverage = compute_relation_coverage(predicted, expected)

    assert coverage == 1.0


def test_compute_relation_coverage_partial() -> None:
    """Test relation coverage with partial retrieval."""
    predicted = [
        {"source": "uri1", "predicate": "rel1", "target": "uri2"},
    ]
    expected = [
        {"source": "uri1", "predicate": "rel1", "target": "uri2"},
        {"source": "uri2", "predicate": "rel2", "target": "uri3"},
    ]

    coverage = compute_relation_coverage(predicted, expected)

    assert coverage == 0.5


def test_compute_relation_coverage_empty_expected() -> None:
    """Test relation coverage with no expected relations."""
    predicted = [{"source": "uri1", "predicate": "rel1", "target": "uri2"}]
    expected: list[dict[str, str]] = []

    coverage = compute_relation_coverage(predicted, expected)

    assert coverage == 1.0


def test_run_evaluation(tmp_path: Path) -> None:
    """Test running full evaluation."""
    # Create evaluation set
    queries_file = tmp_path / "queries.jsonl"
    queries_file.write_text(
        '{"query": "test1", "expected_uris": ["uri1"], "expected_relations": []}\n',
        encoding="utf-8",
    )

    results_file = tmp_path / "results.json"

    # Mock retriever and expander
    retriever = MagicMock()
    retriever.retrieve.return_value = [
        ({"uri": "uri1", "label": "Entity 1", "definition": "", "entity_type": []}, 0.9, 0.8),
    ]

    expander = MagicMock()
    expander.expand.return_value = []

    # Mock query vector functions
    def query_dense_fn(query: str) -> list[float]:
        return [0.1] * 768

    def query_sparse_fn(query: str) -> dict[int, float]:
        return {0: 0.5}

    results = run_evaluation(
        retriever=retriever,
        expander=expander,
        queries_path=queries_file,
        results_path=results_file,
        query_dense_fn=query_dense_fn,
        query_sparse_fn=query_sparse_fn,
    )

    assert results["total_queries"] == 1
    assert len(results["recall_at_k"]) == 1
    assert results["recall_at_k"][0] == 1.0
    assert results["mean_recall_at_k"] == 1.0
    assert results_file.exists()

    # Verify results file content
    with open(results_file, encoding="utf-8") as f:
        saved_results = json.load(f)
    assert saved_results["total_queries"] == 1


def test_run_evaluation_empty_set(tmp_path: Path) -> None:
    """Test running evaluation with empty query set."""
    queries_file = tmp_path / "queries.jsonl"
    queries_file.write_text("", encoding="utf-8")

    results_file = tmp_path / "results.json"

    retriever = MagicMock()
    expander = MagicMock()

    def query_dense_fn(query: str) -> list[float]:
        return [0.1] * 768

    def query_sparse_fn(query: str) -> dict[int, float]:
        return {0: 0.5}

    results = run_evaluation(
        retriever=retriever,
        expander=expander,
        queries_path=queries_file,
        results_path=results_file,
        query_dense_fn=query_dense_fn,
        query_sparse_fn=query_sparse_fn,
    )

    assert results["total_queries"] == 0
    assert results["mean_recall_at_k"] == 0.0
    assert results["mean_relation_coverage"] == 0.0
