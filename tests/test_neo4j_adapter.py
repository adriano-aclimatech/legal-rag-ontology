"""Tests for the Neo4j adapter."""

from unittest.mock import MagicMock, patch

import pytest

from legal_rag.domain.entities import Edge, OntologyEntity, Text
from legal_rag.infrastructure.neo4j_adapter import Neo4jAdapter


@pytest.fixture
def mock_driver() -> MagicMock:
    """Create a mock Neo4j driver."""
    driver = MagicMock()
    session = MagicMock()
    driver.session.return_value.__enter__.return_value = session
    return driver


@pytest.fixture
def sample_entity() -> OntologyEntity:
    """Create a sample entity for testing."""
    return OntologyEntity(
        uri="http://example.org/Person",
        kinds=frozenset({"class"}),
        labels=(Text(value="Person", language="en"),),
        alt_labels=(),
        descriptions={
            "http://www.w3.org/2000/01/rdf-schema#comment": (
                Text(value="A human being", language="en"),
            ),
        },
        is_deprecated=False,
        is_stub=False,
        constraints=(),
    )


@pytest.fixture
def sample_edge() -> Edge:
    """Create a sample edge for testing."""
    return Edge(
        source="http://example.org/Person",
        predicate="http://example.org/hasName",
        kind="some",
        target="http://example.org/Name",
    )


def test_upsert_entity_calls_merge(mock_driver: MagicMock, sample_entity: OntologyEntity) -> None:
    """Test that upsert_entity calls MERGE with correct parameters."""
    adapter = Neo4jAdapter(mock_driver)
    adapter.upsert_entity(sample_entity)

    # Verify session was used
    mock_driver.session.assert_called_once()
    session = mock_driver.session.return_value.__enter__.return_value
    session.run.assert_called_once()

    # Verify the query contains MERGE
    call_args = session.run.call_args
    query = call_args[0][0]
    assert "MERGE" in query
    assert "uri: $uri" in query


def test_upsert_edge_calls_merge(mock_driver: MagicMock, sample_edge: Edge) -> None:
    """Test that upsert_edge calls MERGE with correct parameters."""
    adapter = Neo4jAdapter(mock_driver)
    adapter.upsert_edge(sample_edge)

    # Verify session was used
    mock_driver.session.assert_called_once()
    session = mock_driver.session.return_value.__enter__.return_value
    session.run.assert_called_once()

    # Verify the query contains MERGE
    call_args = session.run.call_args
    query = call_args[0][0]
    assert "MERGE" in query
    assert "source_uri" in query
    assert "target_uri" in query


def test_upsert_entities_calls_upsert_entity_for_each(
    mock_driver: MagicMock, sample_entity: OntologyEntity
) -> None:
    """Test that upsert_entities calls upsert_entity for each entity."""
    adapter = Neo4jAdapter(mock_driver)
    entities = [sample_entity, sample_entity]
    adapter.upsert_entities(entities)

    # Should call session.run twice (once per entity)
    session = mock_driver.session.return_value.__enter__.return_value
    assert session.run.call_count == 2


def test_upsert_edges_calls_upsert_edge_for_each(mock_driver: MagicMock, sample_edge: Edge) -> None:
    """Test that upsert_edges calls upsert_edge for each edge."""
    adapter = Neo4jAdapter(mock_driver)
    edges = [sample_edge, sample_edge]
    adapter.upsert_edges(edges)

    # Should call session.run twice (once per edge)
    session = mock_driver.session.return_value.__enter__.return_value
    assert session.run.call_count == 2


def test_from_config_creates_adapter() -> None:
    """Test that from_config creates an adapter with a driver."""
    with patch("legal_rag.infrastructure.neo4j_adapter.GraphDatabase.driver") as mock_driver:
        adapter = Neo4jAdapter.from_config(
            uri="bolt://localhost:7687", user="neo4j", password="test"
        )
        mock_driver.assert_called_once_with("bolt://localhost:7687", auth=("neo4j", "test"))
        assert isinstance(adapter, Neo4jAdapter)


def test_close_closes_driver(mock_driver: MagicMock) -> None:
    """Test that close closes the driver."""
    adapter = Neo4jAdapter(mock_driver)
    adapter.close()
    mock_driver.close.assert_called_once()


@pytest.mark.integration
def test_integration_upsert_entity() -> None:
    """Integration test: upsert an entity to a real Neo4j instance.

    Requires Neo4j to be running at bolt://localhost:7687 with neo4j/test credentials.
    Set LEGAL_RAG_INTEGRATION=1 to run this test.
    """
    import os

    if not os.environ.get("LEGAL_RAG_INTEGRATION"):
        pytest.skip("Integration tests not enabled")

    from legal_rag.config import Settings

    settings = Settings.from_env(os.environ)
    adapter = Neo4jAdapter.from_config(
        uri=settings.neo4j_uri, user=settings.neo4j_user, password=settings.neo4j_password
    )

    try:
        entity = OntologyEntity(
            uri="http://example.org/TestEntity",
            kinds=frozenset({"class"}),
            labels=(Text(value="Test Entity", language="en"),),
            alt_labels=(),
            descriptions={},
            is_deprecated=False,
            is_stub=False,
            constraints=(),
        )

        adapter.upsert_entity(entity)

        # Verify the entity was created
        with adapter.driver.session() as session:
            result = session.run("MATCH (e:Entity {uri: $uri}) RETURN e", uri=entity.uri)
            record = result.single()
            assert record is not None
            assert record["e"]["uri"] == entity.uri
    finally:
        adapter.close()


@pytest.mark.integration
def test_integration_upsert_edge() -> None:
    """Integration test: upsert an edge to a real Neo4j instance.

    Requires Neo4j to be running at bolt://localhost:7687 with neo4j/test credentials.
    Set LEGAL_RAG_INTEGRATION=1 to run this test.
    """
    import os

    if not os.environ.get("LEGAL_RAG_INTEGRATION"):
        pytest.skip("Integration tests not enabled")

    from legal_rag.config import Settings

    settings = Settings.from_env(os.environ)
    adapter = Neo4jAdapter.from_config(
        uri=settings.neo4j_uri, user=settings.neo4j_user, password=settings.neo4j_password
    )

    try:
        # First create the source and target entities
        source = OntologyEntity(
            uri="http://example.org/Source",
            kinds=frozenset({"class"}),
            labels=(),
            alt_labels=(),
            descriptions={},
            is_deprecated=False,
            is_stub=False,
            constraints=(),
        )
        target = OntologyEntity(
            uri="http://example.org/Target",
            kinds=frozenset({"class"}),
            labels=(),
            alt_labels=(),
            descriptions={},
            is_deprecated=False,
            is_stub=False,
            constraints=(),
        )
        adapter.upsert_entities([source, target])

        # Then create the edge
        edge = Edge(
            source="http://example.org/Source",
            predicate="http://example.org/relatesTo",
            kind="some",
            target="http://example.org/Target",
        )
        adapter.upsert_edge(edge)

        # Verify the edge was created
        with adapter.driver.session() as session:
            result = session.run(
                """
                MATCH (s:Entity {uri: $source})-[r:RELATIONSHIP {predicate: $predicate}]->(t:Entity {uri: $target})
                RETURN r
                """,
                source=edge.source,
                predicate=edge.predicate,
                target=edge.target,
            )
            record = result.single()
            assert record is not None
            assert record["r"]["kind"] == edge.kind
    finally:
        adapter.close()
