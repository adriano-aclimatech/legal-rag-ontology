"""Tests for the hybrid retriever."""

from unittest.mock import MagicMock

import pytest

from legal_rag.infrastructure.hybrid_retriever import HybridRetriever


@pytest.fixture
def mock_qdrant_client() -> MagicMock:
    """Create a mock Qdrant client."""
    return MagicMock()


def test_from_config_creates_retriever() -> None:
    """Test that from_config creates a retriever with a client."""
    from unittest.mock import patch

    with patch("legal_rag.infrastructure.hybrid_retriever.QdrantClient") as mock_client:
        retriever = HybridRetriever.from_config(url="http://localhost:6333")
        mock_client.assert_called_once_with(url="http://localhost:6333")
        assert isinstance(retriever, HybridRetriever)


def test_retrieve_combines_dense_and_sparse(mock_qdrant_client: MagicMock) -> None:
    """Test that retrieve combines results from dense and sparse search."""
    # Mock dense results
    dense_result = MagicMock()
    dense_result.payload = {"uri": "http://example.org/Entity1"}
    dense_result.score = 0.9

    # Mock sparse results
    sparse_result = MagicMock()
    sparse_result.payload = {"uri": "http://example.org/Entity1"}
    sparse_result.score = 0.8

    mock_qdrant_client.query_points.side_effect = [
        MagicMock(points=[dense_result]),  # Dense search
        MagicMock(points=[sparse_result]),  # Sparse search
    ]

    retriever = HybridRetriever(mock_qdrant_client)
    results = retriever.retrieve(
        query_dense=[0.1] * 768,
        query_sparse={0: 0.5, 10: 0.3},
        top_k=10,
    )

    assert len(results) == 1
    payload, dense_score, sparse_score = results[0]
    assert payload["uri"] == "http://example.org/Entity1"
    assert dense_score == 0.9
    assert sparse_score == 0.8


def test_retrieve_handles_missing_results(mock_qdrant_client: MagicMock) -> None:
    """Test that retrieve handles entities that only appear in one search."""
    # Mock dense results (Entity1)
    dense_result = MagicMock()
    dense_result.payload = {"uri": "http://example.org/Entity1"}
    dense_result.score = 0.9

    # Mock sparse results (Entity2)
    sparse_result = MagicMock()
    sparse_result.payload = {"uri": "http://example.org/Entity2"}
    sparse_result.score = 0.8

    mock_qdrant_client.query_points.side_effect = [
        MagicMock(points=[dense_result]),
        MagicMock(points=[sparse_result]),
    ]

    retriever = HybridRetriever(mock_qdrant_client)
    results = retriever.retrieve(
        query_dense=[0.1] * 768,
        query_sparse={0: 0.5},
        top_k=10,
    )

    assert len(results) == 2
    # Entity1 should have dense_score=0.9, sparse_score=0.0
    # Entity2 should have dense_score=0.0, sparse_score=0.8


def test_retrieve_applies_entity_type_filter(mock_qdrant_client: MagicMock) -> None:
    """Test that retrieve applies entity_type filter."""
    mock_qdrant_client.query_points.side_effect = [
        MagicMock(points=[]),
        MagicMock(points=[]),
    ]

    retriever = HybridRetriever(mock_qdrant_client)
    retriever.retrieve(
        query_dense=[0.1] * 768,
        query_sparse={0: 0.5},
        top_k=10,
        entity_type_filter="class",
    )

    # Check that query_filter was passed
    call_args = mock_qdrant_client.query_points.call_args_list[0]
    assert call_args.kwargs["query_filter"] is not None


def test_retrieve_applies_types_filter(mock_qdrant_client: MagicMock) -> None:
    """Test that retrieve applies types filter."""
    mock_qdrant_client.query_points.side_effect = [
        MagicMock(points=[]),
        MagicMock(points=[]),
    ]

    retriever = HybridRetriever(mock_qdrant_client)
    retriever.retrieve(
        query_dense=[0.1] * 768,
        query_sparse={0: 0.5},
        top_k=10,
        types_filter=["http://example.org/Type1"],
    )

    # Check that query_filter was passed
    call_args = mock_qdrant_client.query_points.call_args_list[0]
    assert call_args.kwargs["query_filter"] is not None


def test_retrieve_sorts_by_combined_score(mock_qdrant_client: MagicMock) -> None:
    """Test that retrieve sorts results by combined score."""
    # Entity1: dense=0.9, sparse=0.1, combined=0.5
    dense1 = MagicMock()
    dense1.payload = {"uri": "http://example.org/Entity1"}
    dense1.score = 0.9
    sparse1 = MagicMock()
    sparse1.payload = {"uri": "http://example.org/Entity1"}
    sparse1.score = 0.1

    # Entity2: dense=0.5, sparse=0.8, combined=0.65
    dense2 = MagicMock()
    dense2.payload = {"uri": "http://example.org/Entity2"}
    dense2.score = 0.5
    sparse2 = MagicMock()
    sparse2.payload = {"uri": "http://example.org/Entity2"}
    sparse2.score = 0.8

    mock_qdrant_client.query_points.side_effect = [
        MagicMock(points=[dense1, dense2]),
        MagicMock(points=[sparse1, sparse2]),
    ]

    retriever = HybridRetriever(mock_qdrant_client)
    results = retriever.retrieve(
        query_dense=[0.1] * 768,
        query_sparse={0: 0.5},
        top_k=10,
    )

    # Entity2 should come first (combined=0.65 > 0.5)
    assert results[0][0]["uri"] == "http://example.org/Entity2"
    assert results[1][0]["uri"] == "http://example.org/Entity1"


def test_retrieve_limits_to_top_k(mock_qdrant_client: MagicMock) -> None:
    """Test that retrieve limits results to top_k."""
    results = []
    for i in range(20):
        result = MagicMock()
        result.payload = {"uri": f"http://example.org/Entity{i}"}
        result.score = 0.9 - i * 0.01
        results.append(result)

    mock_qdrant_client.query_points.side_effect = [
        MagicMock(points=results),
        MagicMock(points=results),
    ]

    retriever = HybridRetriever(mock_qdrant_client)
    retrieved = retriever.retrieve(
        query_dense=[0.1] * 768,
        query_sparse={0: 0.5},
        top_k=5,
    )

    assert len(retrieved) == 5


def test_close_closes_client(mock_qdrant_client: MagicMock) -> None:
    """Test that close closes the client."""
    retriever = HybridRetriever(mock_qdrant_client)
    retriever.close()
    mock_qdrant_client.close.assert_called_once()
