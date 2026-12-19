"""Tests for the Qdrant adapter."""

from unittest.mock import MagicMock, patch

import pytest

from legal_rag.domain.entities import Edge, OntologyEntity, Text
from legal_rag.infrastructure.qdrant_adapter import QdrantAdapter, compute_content_hash, point_id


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
def sample_relations() -> list[Edge]:
    """Create sample relations for testing."""
    return [
        Edge(
            source="http://example.org/Person",
            predicate="http://example.org/hasName",
            kind="some",
            target="http://example.org/Name",
        ),
    ]


def test_compute_content_hash_deterministic(
    sample_entity: OntologyEntity, sample_relations: list[Edge]
) -> None:
    """Test that content hash is deterministic."""
    hash1 = compute_content_hash(sample_entity, sample_relations)
    hash2 = compute_content_hash(sample_entity, sample_relations)
    assert hash1 == hash2


def test_compute_content_hash_changes_with_entity(
    sample_entity: OntologyEntity, sample_relations: list[Edge]
) -> None:
    """Test that content hash changes when entity changes."""
    hash1 = compute_content_hash(sample_entity, sample_relations)

    modified_entity = OntologyEntity(
        uri=sample_entity.uri,
        kinds=sample_entity.kinds,
        labels=(Text(value="Human", language="en"),),  # Changed label
        alt_labels=sample_entity.alt_labels,
        descriptions=sample_entity.descriptions,
        is_deprecated=sample_entity.is_deprecated,
        is_stub=sample_entity.is_stub,
        constraints=sample_entity.constraints,
    )

    hash2 = compute_content_hash(modified_entity, sample_relations)
    assert hash1 != hash2


def test_compute_content_hash_changes_with_relations(
    sample_entity: OntologyEntity, sample_relations: list[Edge]
) -> None:
    """Test that content hash changes when relations change."""
    hash1 = compute_content_hash(sample_entity, sample_relations)

    modified_relations = sample_relations + [
        Edge(
            source="http://example.org/Person",
            predicate="http://example.org/hasAge",
            kind="some",
            target="http://example.org/Age",
        ),
    ]

    hash2 = compute_content_hash(sample_entity, modified_relations)
    assert hash1 != hash2


def test_from_config_creates_adapter() -> None:
    """Test that from_config creates an adapter with a client."""
    with patch("legal_rag.infrastructure.qdrant_adapter.QdrantClient") as mock_client:
        adapter = QdrantAdapter.from_config(url="http://localhost:6333")
        mock_client.assert_called_once_with(url="http://localhost:6333")
        assert isinstance(adapter, QdrantAdapter)


def test_upsert_entity_returns_true_for_new_entity(
    sample_entity: OntologyEntity, sample_relations: list[Edge]
) -> None:
    """Test that upsert_entity returns True for a new entity."""
    mock_client = MagicMock()
    mock_client.get_collections.return_value = MagicMock(collections=[])
    mock_client.retrieve.return_value = []

    adapter = QdrantAdapter(mock_client)
    result = adapter.upsert_entity(
        entity=sample_entity,
        dense_vector=[0.1] * 768,
        sparse_vector={0: 0.5, 10: 0.3},
        relations=sample_relations,
        source_version="v1.0",
    )

    assert result is True
    mock_client.upsert.assert_called_once()


def test_upsert_entity_returns_false_for_unchanged_entity(
    sample_entity: OntologyEntity, sample_relations: list[Edge]
) -> None:
    """Test that upsert_entity returns False for an unchanged entity."""
    mock_client = MagicMock()
    content_hash = compute_content_hash(sample_entity, sample_relations)

    # Mock existing entity with same hash
    mock_point = MagicMock()
    mock_point.payload = {"content_hash": content_hash}
    mock_client.retrieve.return_value = [mock_point]

    adapter = QdrantAdapter(mock_client)
    result = adapter.upsert_entity(
        entity=sample_entity,
        dense_vector=[0.1] * 768,
        sparse_vector={0: 0.5, 10: 0.3},
        relations=sample_relations,
        source_version="v1.0",
    )

    assert result is False
    mock_client.upsert.assert_not_called()


def test_upsert_entity_returns_true_for_changed_entity(
    sample_entity: OntologyEntity, sample_relations: list[Edge]
) -> None:
    """Test that upsert_entity returns True for a changed entity."""
    mock_client = MagicMock()

    # Mock existing entity with different hash
    mock_point = MagicMock()
    mock_point.payload = {"content_hash": "different_hash"}
    mock_client.retrieve.return_value = [mock_point]

    adapter = QdrantAdapter(mock_client)
    result = adapter.upsert_entity(
        entity=sample_entity,
        dense_vector=[0.1] * 768,
        sparse_vector={0: 0.5, 10: 0.3},
        relations=sample_relations,
        source_version="v1.0",
    )

    assert result is True
    mock_client.upsert.assert_called_once()


def test_upsert_entities_counts_updated(
    sample_entity: OntologyEntity, sample_relations: list[Edge]
) -> None:
    """Test that upsert_entities returns count of updated entities."""
    mock_client = MagicMock()
    mock_client.retrieve.return_value = []  # All entities are new

    adapter = QdrantAdapter(mock_client)
    entities_with_vectors = [
        (sample_entity, [0.1] * 768, {0: 0.5}, sample_relations, "v1.0"),
        (sample_entity, [0.2] * 768, {1: 0.3}, sample_relations, "v1.0"),
    ]

    result = adapter.upsert_entities(entities_with_vectors)
    assert result == 2


def test_upsert_entity_point_id_is_a_uuid(
    sample_entity: OntologyEntity, sample_relations: list[Edge]
) -> None:
    """Qdrant rejects a URI as a point id. The id must be a UUID."""
    import uuid

    mock_client = MagicMock()
    mock_client.retrieve.return_value = []
    adapter = QdrantAdapter(mock_client)
    adapter.upsert_entity(
        entity=sample_entity,
        dense_vector=[0.1] * 768,
        sparse_vector={0: 0.5},
        relations=sample_relations,
        source_version="v1.0",
    )

    point = mock_client.upsert.call_args.kwargs["points"][0]
    assert point.id != sample_entity.uri
    uuid.UUID(str(point.id))
    assert point.payload["uri"] == sample_entity.uri


def test_payload_structure(sample_entity: OntologyEntity, sample_relations: list[Edge]) -> None:
    """Test that payload has the correct structure per spec §6."""
    mock_client = MagicMock()
    mock_client.retrieve.return_value = []

    adapter = QdrantAdapter(mock_client)
    adapter.upsert_entity(
        entity=sample_entity,
        dense_vector=[0.1] * 768,
        sparse_vector={0: 0.5},
        relations=sample_relations,
        source_version="v1.0",
    )

    # Check that upsert was called with correct payload structure
    call_args = mock_client.upsert.call_args
    points = call_args.kwargs["points"]
    assert len(points) == 1

    payload = points[0].payload
    assert "uri" in payload
    assert "label" in payload
    assert "definition" in payload
    assert "entity_type" in payload
    assert "types" in payload
    assert "parents" in payload
    assert "relations" in payload
    assert "source_version" in payload
    assert "content_hash" in payload
    assert "neo4j_ref" in payload


@pytest.mark.integration
def test_integration_upsert_entity() -> None:
    """Integration test: upsert an entity to a real Qdrant instance."""
    import os

    if not os.environ.get("LEGAL_RAG_INTEGRATION"):
        pytest.skip("Integration tests not enabled")

    from legal_rag.config import Settings

    settings = Settings.from_env(os.environ)
    adapter = QdrantAdapter.from_config(url=settings.qdrant_url)

    try:
        adapter.ensure_collection(vector_size=768)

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

        result = adapter.upsert_entity(
            entity=entity,
            dense_vector=[0.1] * 768,
            sparse_vector={0: 0.5, 10: 0.3},
            relations=[],
            source_version="v1.0",
        )

        assert result is True

        # Verify the entity was stored
        retrieved = adapter.client.retrieve(
            collection_name=adapter.collection_name,
            ids=[point_id(entity.uri)],
            with_payload=True,
        )
        assert len(retrieved) == 1
        assert retrieved[0].payload is not None
        assert retrieved[0].payload["uri"] == entity.uri
    finally:
        adapter.close()
