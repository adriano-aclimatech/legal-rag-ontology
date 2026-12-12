"""Tests for the graph expander."""

from unittest.mock import MagicMock, patch

import pytest

from legal_rag.infrastructure.graph_expander import Neo4jGraphExpander


@pytest.fixture
def mock_neo4j_driver() -> MagicMock:
    """Create a mock Neo4j driver."""
    driver = MagicMock()
    session = MagicMock()
    driver.session.return_value.__enter__.return_value = session
    return driver


def test_from_config_creates_expander() -> None:
    """Test that from_config creates an expander with a driver."""
    with patch("legal_rag.infrastructure.graph_expander.GraphDatabase.driver") as mock_driver:
        expander = Neo4jGraphExpander.from_config(
            uri="bolt://localhost:7687", user="neo4j", password="test"
        )
        mock_driver.assert_called_once_with("bolt://localhost:7687", auth=("neo4j", "test"))
        assert isinstance(expander, Neo4jGraphExpander)


def test_expand_empty_seeds(mock_neo4j_driver: MagicMock) -> None:
    """Test that expand returns empty list for empty seeds."""
    expander = Neo4jGraphExpander(mock_neo4j_driver)
    result = expander.expand(seed_uris=[], max_hops=2)
    assert result == []


def test_expand_single_hop(mock_neo4j_driver: MagicMock) -> None:
    """Test that expand traverses one hop."""
    session = mock_neo4j_driver.session.return_value.__enter__.return_value

    # Mock first hop results
    record1 = MagicMock()
    record1.__getitem__ = lambda self, key: {
        "uri": "http://example.org/Entity2",
        "label": "Entity 2",
        "definition": "Test entity",
        "entity_type": ["class"],
        "predicate": "http://example.org/relatesTo",
        "kind": "some",
    }[key]

    # Mock second hop (no results)
    session.run.side_effect = [
        [record1],  # First hop
        [],  # Second hop
    ]

    expander = Neo4jGraphExpander(mock_neo4j_driver)
    result = expander.expand(seed_uris=["http://example.org/Entity1"], max_hops=2)

    assert len(result) == 1
    assert result[0]["uri"] == "http://example.org/Entity2"
    assert result[0]["origin"] == "graph_expansion"
    assert result[0]["hops"] == 1


def test_expand_multiple_hops(mock_neo4j_driver: MagicMock) -> None:
    """Test that expand traverses multiple hops."""
    session = mock_neo4j_driver.session.return_value.__enter__.return_value

    # Mock first hop
    record1 = MagicMock()
    record1.__getitem__ = lambda self, key: {
        "uri": "http://example.org/Entity2",
        "label": "Entity 2",
        "definition": "",
        "entity_type": ["class"],
        "predicate": "http://example.org/relatesTo",
        "kind": "some",
    }[key]

    # Mock second hop
    record2 = MagicMock()
    record2.__getitem__ = lambda self, key: {
        "uri": "http://example.org/Entity3",
        "label": "Entity 3",
        "definition": "",
        "entity_type": ["class"],
        "predicate": "http://example.org/relatesTo",
        "kind": "some",
    }[key]

    session.run.side_effect = [
        [record1],  # First hop
        [record2],  # Second hop
    ]

    expander = Neo4jGraphExpander(mock_neo4j_driver)
    result = expander.expand(seed_uris=["http://example.org/Entity1"], max_hops=2)

    assert len(result) == 2
    assert result[0]["uri"] == "http://example.org/Entity2"
    assert result[0]["hops"] == 1
    assert result[1]["uri"] == "http://example.org/Entity3"
    assert result[1]["hops"] == 2


def test_expand_avoids_duplicates(mock_neo4j_driver: MagicMock) -> None:
    """Test that expand avoids duplicate entities."""
    session = mock_neo4j_driver.session.return_value.__enter__.return_value

    # Mock results that include a seed entity
    record1 = MagicMock()
    record1.__getitem__ = lambda self, key: {
        "uri": "http://example.org/Entity1",  # Same as seed
        "label": "Entity 1",
        "definition": "",
        "entity_type": ["class"],
        "predicate": "http://example.org/relatesTo",
        "kind": "some",
    }[key]

    session.run.side_effect = [
        [record1],
        [],
    ]

    expander = Neo4jGraphExpander(mock_neo4j_driver)
    result = expander.expand(seed_uris=["http://example.org/Entity1"], max_hops=2)

    # Should not include the seed entity
    assert len(result) == 0


def test_expand_with_predicate_filter(mock_neo4j_driver: MagicMock) -> None:
    """Test that expand applies predicate filter."""
    session = mock_neo4j_driver.session.return_value.__enter__.return_value
    session.run.return_value = []

    expander = Neo4jGraphExpander(mock_neo4j_driver)
    expander.expand(
        seed_uris=["http://example.org/Entity1"],
        max_hops=1,
        predicates=["http://example.org/relatesTo"],
    )

    # Check that the query includes the predicate filter
    call_args = session.run.call_args
    query = call_args[0][0]
    assert "r.predicate IN" in query


def test_expand_without_predicate_filter(mock_neo4j_driver: MagicMock) -> None:
    """Test that expand works without predicate filter."""
    session = mock_neo4j_driver.session.return_value.__enter__.return_value
    session.run.return_value = []

    expander = Neo4jGraphExpander(mock_neo4j_driver)
    expander.expand(seed_uris=["http://example.org/Entity1"], max_hops=1)

    # Check that the query does not include the predicate filter
    call_args = session.run.call_args
    query = call_args[0][0]
    assert "r.predicate IN" not in query


def test_close_closes_driver(mock_neo4j_driver: MagicMock) -> None:
    """Test that close closes the driver."""
    expander = Neo4jGraphExpander(mock_neo4j_driver)
    expander.close()
    mock_neo4j_driver.close.assert_called_once()


@pytest.mark.integration
def test_integration_expand() -> None:
    """Integration test: expand entities in a real Neo4j instance."""
    import os

    if not os.environ.get("LEGAL_RAG_INTEGRATION"):
        pytest.skip("Integration tests not enabled")

    from legal_rag.config import Settings

    settings = Settings.from_env(os.environ)
    expander = Neo4jGraphExpander.from_config(
        uri=settings.neo4j_uri,
        user=settings.neo4j_user,
        password=settings.neo4j_password,
    )

    try:
        # This test requires entities to be loaded in Neo4j
        result = expander.expand(
            seed_uris=["http://example.org/Person"],
            max_hops=1,
        )
        # Just verify it runs without error
        assert isinstance(result, list)
    finally:
        expander.close()
