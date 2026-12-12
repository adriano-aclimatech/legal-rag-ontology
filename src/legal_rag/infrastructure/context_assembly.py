"""Context assembly for query results.

Assembles the final context dictionary per spec §6 contract.
Combines results from hybrid retrieval and graph expansion.
"""

from typing import Any

from legal_rag.infrastructure.graph_expander import Neo4jGraphExpander
from legal_rag.infrastructure.hybrid_retriever import HybridRetriever


def assemble_context(
    query: str,
    retriever: HybridRetriever,
    expander: Neo4jGraphExpander,
    query_dense: list[float],
    query_sparse: dict[int, float],
    top_k: int = 10,
    max_hops: int = 2,
    source_version: str = "unknown",
) -> dict[str, Any]:
    """Assemble context for a query.

    Combines hybrid retrieval results with graph expansion to produce
    the final context dictionary per spec §6.

    Args:
        query: The original query string.
        retriever: Hybrid retriever instance.
        expander: Graph expander instance.
        query_dense: Dense query vector.
        query_sparse: Sparse query vector.
        top_k: Number of results to retrieve.
        max_hops: Number of hops for graph expansion.
        source_version: Version identifier for the source ontology.

    Returns:
        Context dictionary per spec §6 contract.
    """
    # Step 1: Hybrid retrieval
    retrieval_results = retriever.retrieve(
        query_dense=query_dense,
        query_sparse=query_sparse,
        top_k=top_k,
    )

    # Step 2: Build initial entities list from retrieval
    entities = []
    seed_uris = []

    for payload, dense_score, sparse_score in retrieval_results:
        uri = payload.get("uri", "")
        if not uri:
            continue

        seed_uris.append(uri)
        entities.append(
            {
                "uri": uri,
                "label": payload.get("label", ""),
                "definition": payload.get("definition", ""),
                "entity_type": payload.get("entity_type", []),
                "score": (dense_score + sparse_score) / 2,
                "origin": "hybrid",
                "source_version": source_version,
            }
        )

    # Step 3: Graph expansion
    expanded_entities = expander.expand(
        seed_uris=seed_uris,
        max_hops=max_hops,
    )

    # Step 4: Add expanded entities to the list
    for expanded in expanded_entities:
        entities.append(
            {
                "uri": expanded["uri"],
                "label": expanded.get("label", ""),
                "definition": expanded.get("definition", ""),
                "entity_type": expanded.get("entity_type", []),
                "score": 0.0,  # Expanded entities don't have retrieval scores
                "origin": "graph_expansion",
                "source_version": source_version,
                "hops": expanded.get("hops", 0),
            }
        )

    # Step 5: Build relations list from expanded entities
    relations = []
    for expanded in expanded_entities:
        predicate = expanded.get("predicate", "")
        if predicate:
            relations.append(
                {
                    "source": expanded.get("source_uri", ""),
                    "predicate": predicate,
                    "kind": expanded.get("kind", ""),
                    "target": expanded["uri"],
                    "hops": expanded.get("hops", 0),
                }
            )

    # Step 6: Assemble final context
    context = {
        "query": query,
        "entities": entities,
        "relations": relations,
    }

    return context
