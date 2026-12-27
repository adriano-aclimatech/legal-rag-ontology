"""Tests for the Neo4j adapter."""

from unittest.mock import MagicMock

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


def _assert_neo4j_safe(value: object) -> None:
    """Neo4j properties are primitives or arrays of one primitive type."""
    if value is None or isinstance(value, (str, int, float, bool)):
        return
    assert isinstance(value, list), f"not a Neo4j property: {value!r}"
    if not value:
        return
    kind = type(value[0])
    assert kind in (str, int, float, bool)
    assert all(isinstance(item, kind) for item in value), value


def test_upsert_entity_sends_only_primitive_properties(
    mock_driver: MagicMock, sample_entity: OntologyEntity
) -> None:
    """A labeled entity must be writable. Neo4j rejects maps as property values."""
    adapter = Neo4jAdapter(mock_driver)
    adapter.upsert_entity(sample_entity)

    session = mock_driver.session.return_value.__enter__.return_value
    params = session.run.call_args.kwargs
    for _name, value in params.items():
        _assert_neo4j_safe(value)


def test_upsert_entity_calls_merge(mock_driver: MagicMock, sample_entity: OntologyEntity) -> None:
    """Test that upsert_entity calls MERGE with correct parameters."""
    adapter = Neo4jAdapter(mock_driver)
    adapter.upsert_entity(sample_entity)

    mock_driver.session.assert_called_once()
    session = mock_driver.session.return_value.__enter__.return_value
    session.run.assert_called_once()

    call_args = session.run.call_args
    query = call_args[0][0]
    assert "MERGE" in query
    assert "uri: $uri" in query
    assert "e.name = $name" in query


def test_upsert_entity_name_from_label(mock_driver: MagicMock) -> None:
    """Entity name should come from the first rdfs:label when present."""
    from legal_rag.domain.entities import Text

    entity = OntologyEntity(
        uri="http://example.org#Foo",
        kinds=frozenset({"class"}),
        labels=(Text(value="Foo Class", language="en"),),
        alt_labels=(),
        descriptions={},
        is_deprecated=False,
        is_stub=False,
        constraints=(),
    )
    adapter = Neo4jAdapter(mock_driver)
    adapter.upsert_entity(entity)

    call_kwargs = mock_driver.session.return_value.__enter__.return_value.run.call_args[1]
    assert call_kwargs["name"] == "Foo Class"


def test_upsert_entity_name_from_iri_fragment(mock_driver: MagicMock) -> None:
    """Entity name should fall back to the IRI local part when no label exists."""
    entity = OntologyEntity(
        uri="http://example.org#Bar",
        kinds=frozenset({"class"}),
        labels=(),
        alt_labels=(),
        descriptions={},
        is_deprecated=False,
        is_stub=False,
        constraints=(),
    )
    adapter = Neo4jAdapter(mock_driver)
    adapter.upsert_entity(entity)

    call_kwargs = mock_driver.session.return_value.__enter__.return_value.run.call_args[1]
    assert call_kwargs["name"] == "Bar"


def test_upsert_edge_creates_missing_endpoints(mock_driver: MagicMock, sample_edge: Edge) -> None:
    """An edge whose target was not ingested must still be written."""
    adapter = Neo4jAdapter(mock_driver)
    adapter.upsert_edge(sample_edge)

    query = mock_driver.session.return_value.__enter__.return_value.run.call_args[0][0]
    assert "MERGE (source:Entity {uri: $source_uri})" in query
    assert "MERGE (target:Entity {uri: $target_uri})" in query
    assert "MATCH (target:Entity {uri: $target_uri})" not in query


def test_upsert_edge_calls_merge(mock_driver: MagicMock, sample_edge: Edge) -> None:
    """Test that upsert_edge calls MERGE with correct parameters."""
    adapter = Neo4jAdapter(mock_driver)
    adapter.upsert_edge(sample_edge)

    mock_driver.session.assert_called_once()
    session = mock_driver.session.return_value.__enter__.return_value
    session.run.assert_called_once()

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

    session = mock_driver.session.return_value.__enter__.return_value
    assert session.run.call_count == 2


def test_upsert_edges_calls_upsert_edge_for_each(mock_driver: MagicMock, sample_edge: Edge) -> None:
    """Test that upsert_edges calls upsert_edge for each edge."""
    adapter = Neo4jAdapter(mock_driver)
    edges = [sample_edge, sample_edge]
    adapter.upsert_edges(edges)

    session = mock_driver.session.return_value.__enter__.return_value
    assert session.run.call_count == 2


def test_from_config_creates_adapter() -> None:
    """Test that from_config creates an adapter with a driver."""
    from unittest.mock import patch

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
    """Integration test: upsert an entity to a real Neo4j instance."""
    import os

    if not os.environ.get("LEGAL_RAG_INTEGRATION"):
        pytest.skip("Integration tests not enabled")

    from legal_rag.config import Settings

    settings = Settings.from_env(os.environ)
    adapter = Neo4jAdapter.from_config(
        uri=settings.neo4j_uri,
        user=settings.neo4j_user,
        password=settings.neo4j_password,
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

        with adapter.driver.session() as session:
            result = session.run("MATCH (e:Entity {uri: $uri}) RETURN e", uri=entity.uri)
            record = result.single()
            assert record is not None
            assert record["e"]["uri"] == entity.uri
    finally:
        adapter.close()


@pytest.mark.integration
def test_integration_upsert_edge() -> None:
    """Integration test: upsert an edge to a real Neo4j instance."""
    import os

    if not os.environ.get("LEGAL_RAG_INTEGRATION"):
        pytest.skip("Integration tests not enabled")

    from legal_rag.config import Settings

    settings = Settings.from_env(os.environ)
    adapter = Neo4jAdapter.from_config(
        uri=settings.neo4j_uri,
        user=settings.neo4j_user,
        password=settings.neo4j_password,
    )

    try:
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

        edge = Edge(
            source="http://example.org/Source",
            predicate="http://example.org/relatesTo",
            kind="some",
            target="http://example.org/Target",
        )
        adapter.upsert_edge(edge)

        with adapter.driver.session() as session:
            result = session.run(
                """
                MATCH (s:Entity {uri: $source})
                -[r:RELATIONSHIP {predicate: $predicate}]->
                (t:Entity {uri: $target})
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
