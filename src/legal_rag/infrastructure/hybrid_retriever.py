"""Hybrid retriever using Qdrant dense + sparse vectors.

Combines dense (semantic) and sparse (lexical) search for improved retrieval quality.
Returns top-k results with separate scores for each modality.
"""

from typing import Any, Protocol

from qdrant_client import QdrantClient, models

from legal_rag.domain.entities import OntologyEntity


class RetrieverPort(Protocol):
    """Port for retrieval operations."""

    def retrieve(
        self,
        query_dense: list[float],
        query_sparse: dict[int, float],
        top_k: int = 10,
        entity_type_filter: str | None = None,
        types_filter: list[str] | None = None,
    ) -> list[tuple[OntologyEntity, float, float]]:
        """Retrieve entities using hybrid search.

        Returns list of (entity, dense_score, sparse_score) tuples.
        """
        ...


class HybridRetriever:
    """Hybrid retriever combining dense and sparse search in Qdrant."""

    def __init__(
        self,
        client: QdrantClient,
        collection_name: str = "ontology_entities",
    ) -> None:
        """Initialize the retriever.

        Args:
            client: Qdrant client instance.
            collection_name: Name of the collection to search.
        """
        self.client = client
        self.collection_name = collection_name

    @classmethod
    def from_config(
        cls,
        url: str,
        collection_name: str = "ontology_entities",
    ) -> "HybridRetriever":
        """Create a retriever from configuration.

        Args:
            url: Qdrant URL (e.g., http://localhost:6333).
            collection_name: Name of the collection to search.

        Returns:
            HybridRetriever instance.
        """
        client = QdrantClient(url=url)
        return cls(client, collection_name)

    def retrieve(
        self,
        query_dense: list[float],
        query_sparse: dict[int, float],
        top_k: int = 10,
        entity_type_filter: str | None = None,
        types_filter: list[str] | None = None,
    ) -> list[tuple[dict[str, Any], float, float]]:
        """Retrieve entities using hybrid search.

        Performs both dense and sparse search, then combines results.

        Args:
            query_dense: Dense query vector.
            query_sparse: Sparse query vector (index -> value).
            top_k: Number of results to return.
            entity_type_filter: Optional filter on entity_type field.
            types_filter: Optional filter on types field (list of type URIs).

        Returns:
            List of (payload, dense_score, sparse_score) tuples, sorted by combined score.
        """
        # Build filter if specified
        query_filter: models.Filter | None = None
        if entity_type_filter or types_filter:
            conditions: list[models.FieldCondition] = []
            if entity_type_filter:
                conditions.append(
                    models.FieldCondition(
                        key="entity_type",
                        match=models.MatchValue(value=entity_type_filter),
                    )
                )
            if types_filter:
                for type_uri in types_filter:
                    conditions.append(
                        models.FieldCondition(
                            key="types",
                            match=models.MatchValue(value=type_uri),
                        )
                    )
            if conditions:
                query_filter = models.Filter(must=conditions)  # type: ignore[arg-type]

        # Dense search
        dense_results = self.client.query_points(
            collection_name=self.collection_name,
            query=query_dense,
            using="dense",
            limit=top_k * 2,  # Get more to account for overlap
            query_filter=query_filter,
            with_payload=True,
        )

        # Sparse search
        sparse_results = self.client.query_points(
            collection_name=self.collection_name,
            query=models.SparseVector(
                indices=list(query_sparse.keys()),
                values=list(query_sparse.values()),
            ),
            using="sparse",
            limit=top_k * 2,
            query_filter=query_filter,
            with_payload=True,
        )

        # Combine results
        combined: dict[str, tuple[dict[str, Any] | None, float, float]] = {}

        for result in dense_results.points:
            if result.payload is None:
                continue
            uri = result.payload.get("uri")
            if uri is None:
                continue
            if uri not in combined:
                combined[uri] = (result.payload, 0.0, 0.0)
            payload, _, sparse_score = combined[uri]
            combined[uri] = (payload, result.score, sparse_score)

        for result in sparse_results.points:
            if result.payload is None:
                continue
            uri = result.payload.get("uri")
            if uri is None:
                continue
            if uri not in combined:
                combined[uri] = (result.payload, 0.0, 0.0)
            payload, dense_score, _ = combined[uri]
            combined[uri] = (payload, dense_score, result.score)

        # Sort by combined score (average of dense and sparse)
        sorted_results = sorted(
            combined.values(),
            key=lambda x: (x[1] + x[2]) / 2,
            reverse=True,
        )

        # Filter out None payloads and return
        return [
            (payload, dense_score, sparse_score)
            for payload, dense_score, sparse_score in sorted_results[:top_k]
            if payload is not None
        ]

    def close(self) -> None:
        """Close the Qdrant client."""
        self.client.close()
