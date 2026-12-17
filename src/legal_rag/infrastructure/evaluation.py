"""Evaluation runner for measuring retrieval quality.

Computes entity recall@k and relation coverage over the evaluation set.
"""

import json
from pathlib import Path
from typing import Any

from legal_rag.infrastructure.context_assembly import assemble_context
from legal_rag.infrastructure.graph_expander import Neo4jGraphExpander
from legal_rag.infrastructure.hybrid_retriever import HybridRetriever


def load_evaluation_set(queries_path: Path) -> list[dict[str, Any]]:
    """Load evaluation queries from JSONL file.

    Args:
        queries_path: Path to eval/queries.jsonl.

    Returns:
        List of query dictionaries with expected_uris and expected_relations.
    """
    queries = []
    with open(queries_path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                queries.append(json.loads(line))
    return queries


def compute_recall_at_k(predicted_uris: list[str], expected_uris: list[str], k: int) -> float:
    """Compute recall@k for entity retrieval.

    Args:
        predicted_uris: List of predicted entity URIs (ordered by relevance).
        expected_uris: List of expected entity URIs.
        k: Number of top results to consider.

    Returns:
        Recall@k score (0.0 to 1.0).
    """
    if not expected_uris:
        return 1.0  # No expected entities, perfect score

    predicted_set = set(predicted_uris[:k])
    expected_set = set(expected_uris)

    if not expected_set:
        return 1.0

    relevant_retrieved = len(predicted_set & expected_set)
    return relevant_retrieved / len(expected_set)


def compute_relation_coverage(
    predicted_relations: list[dict[str, Any]], expected_relations: list[dict[str, Any]]
) -> float:
    """Compute coverage for relation retrieval.

    Args:
        predicted_relations: List of predicted relations.
        expected_relations: List of expected relations.

    Returns:
        Relation coverage score (0.0 to 1.0).
    """
    if not expected_relations:
        return 1.0  # No expected relations, perfect score

    # Convert relations to tuples for comparison
    predicted_tuples = {
        (r.get("source", ""), r.get("predicate", ""), r.get("target", ""))
        for r in predicted_relations
    }
    expected_tuples = {
        (r.get("source", ""), r.get("predicate", ""), r.get("target", ""))
        for r in expected_relations
    }

    if not expected_tuples:
        return 1.0

    covered = len(predicted_tuples & expected_tuples)
    return covered / len(expected_tuples)


def run_evaluation(
    retriever: HybridRetriever,
    expander: Neo4jGraphExpander,
    queries_path: Path,
    results_path: Path,
    query_dense_fn: Any,
    query_sparse_fn: Any,
    top_k: int = 10,
    max_hops: int = 2,
    source_version: str = "eval",
) -> dict[str, Any]:
    """Run evaluation over the query set.

    Args:
        retriever: Hybrid retriever instance.
        expander: Graph expander instance.
        queries_path: Path to eval/queries.jsonl.
        results_path: Path to write eval/results.json.
        query_dense_fn: Function to generate dense query vector.
        query_sparse_fn: Function to generate sparse query vector.
        top_k: Number of results to retrieve.
        max_hops: Number of hops for graph expansion.
        source_version: Version identifier for the source ontology.

    Returns:
        Evaluation results dictionary.
    """
    queries = load_evaluation_set(queries_path)

    results: dict[str, Any] = {
        "total_queries": len(queries),
        "recall_at_k": [],
        "relation_coverage": [],
        "per_query_results": [],
    }

    for query_data in queries:
        query = query_data["query"]
        expected_uris = query_data.get("expected_uris", [])
        expected_relations = query_data.get("expected_relations", [])

        # Generate query vectors
        query_dense = query_dense_fn(query)
        query_sparse = query_sparse_fn(query)

        # Assemble context
        context = assemble_context(
            query=query,
            retriever=retriever,
            expander=expander,
            query_dense=query_dense,
            query_sparse=query_sparse,
            top_k=top_k,
            max_hops=max_hops,
            source_version=source_version,
        )

        # Extract predicted URIs and relations
        predicted_uris = [e["uri"] for e in context["entities"]]
        predicted_relations = context["relations"]

        # Compute metrics
        recall = compute_recall_at_k(predicted_uris, expected_uris, k=top_k)
        coverage = compute_relation_coverage(predicted_relations, expected_relations)

        results["recall_at_k"].append(recall)
        results["relation_coverage"].append(coverage)
        results["per_query_results"].append(
            {
                "query": query,
                "recall_at_k": recall,
                "relation_coverage": coverage,
                "predicted_entities": len(predicted_uris),
                "expected_entities": len(expected_uris),
                "predicted_relations": len(predicted_relations),
                "expected_relations": len(expected_relations),
            }
        )

    # Compute aggregate metrics
    if results["recall_at_k"]:
        results["mean_recall_at_k"] = sum(results["recall_at_k"]) / len(results["recall_at_k"])
    else:
        results["mean_recall_at_k"] = 0.0

    if results["relation_coverage"]:
        results["mean_relation_coverage"] = sum(results["relation_coverage"]) / len(
            results["relation_coverage"]
        )
    else:
        results["mean_relation_coverage"] = 0.0

    # Write results
    results_path.parent.mkdir(parents=True, exist_ok=True)
    with open(results_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    return results
