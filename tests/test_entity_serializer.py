"""Tests for the entity serializer."""

from legal_rag.application.entity_serializer import serialize_entity
from legal_rag.domain.entities import Edge, OntologyEntity, Text


def test_serialize_minimal_entity() -> None:
    """Test serializing a minimal entity with just URI and kind."""
    entity = OntologyEntity(
        uri="http://example.org/Person",
        kinds=frozenset({"class"}),
        labels=(),
        alt_labels=(),
        descriptions={},
        is_deprecated=False,
        is_stub=False,
        constraints=(),
    )

    result = serialize_entity(entity)

    assert "Entity: http://example.org/Person" in result
    assert "Type: class" in result


def test_serialize_entity_with_labels() -> None:
    """Test serializing an entity with labels in multiple languages."""
    entity = OntologyEntity(
        uri="http://example.org/Person",
        kinds=frozenset({"class"}),
        labels=(
            Text(value="Person", language="en"),
            Text(value="Pessoa", language="pt"),
        ),
        alt_labels=(Text(value="Individual", language="en"),),
        descriptions={},
        is_deprecated=False,
        is_stub=False,
        constraints=(),
    )

    result = serialize_entity(entity)

    assert "Labels: Person (en); Pessoa (pt)" in result
    assert "Alternative labels: Individual (en)" in result


def test_serialize_entity_with_descriptions() -> None:
    """Test serializing an entity with descriptions."""
    entity = OntologyEntity(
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

    result = serialize_entity(entity)

    assert "comment: A human being (en)" in result


def test_serialize_entity_with_parents() -> None:
    """Test serializing an entity with parent classes."""
    entity = OntologyEntity(
        uri="http://example.org/Student",
        kinds=frozenset({"class"}),
        labels=(Text(value="Student", language="en"),),
        alt_labels=(),
        descriptions={},
        is_deprecated=False,
        is_stub=False,
        constraints=(),
    )

    result = serialize_entity(entity, parents=["Person", "Agent"])

    assert "Parent classes: Agent, Person" in result


def test_serialize_entity_with_relations() -> None:
    """Test serializing an entity with relations."""
    entity = OntologyEntity(
        uri="http://example.org/Person",
        kinds=frozenset({"class"}),
        labels=(Text(value="Person", language="en"),),
        alt_labels=(),
        descriptions={},
        is_deprecated=False,
        is_stub=False,
        constraints=(),
    )

    relations = [
        Edge(
            source="http://example.org/Person",
            predicate="http://example.org/hasName",
            kind="some",
            target="http://example.org/Name",
        ),
        Edge(
            source="http://example.org/Person",
            predicate="http://example.org/hasAge",
            kind="some",
            target="http://example.org/Age",
        ),
    ]

    result = serialize_entity(entity, relations=relations)

    assert "Relations:" in result
    assert "hasAge" in result
    assert "hasName" in result


def test_serialize_entity_with_constraints() -> None:
    """Test serializing an entity with cardinality constraints."""
    entity = OntologyEntity(
        uri="http://example.org/Person",
        kinds=frozenset({"class"}),
        labels=(Text(value="Person", language="en"),),
        alt_labels=(),
        descriptions={},
        is_deprecated=False,
        is_stub=False,
        constraints=(("http://example.org/hasName", "exactly", 1),),
    )

    result = serialize_entity(entity)

    assert "Constraints: hasName exactly 1" in result


def test_serialize_deprecated_entity() -> None:
    """Test serializing a deprecated entity."""
    entity = OntologyEntity(
        uri="http://example.org/OldClass",
        kinds=frozenset({"class"}),
        labels=(Text(value="Old Class", language="en"),),
        alt_labels=(),
        descriptions={},
        is_deprecated=True,
        is_stub=False,
        constraints=(),
    )

    result = serialize_entity(entity)

    assert "Deprecated: true" in result


def test_serialize_stub_entity() -> None:
    """Test serializing a stub entity."""
    entity = OntologyEntity(
        uri="http://example.org/Unknown",
        kinds=frozenset({"class"}),
        labels=(),
        alt_labels=(),
        descriptions={},
        is_deprecated=False,
        is_stub=True,
        constraints=(),
    )

    result = serialize_entity(entity)

    assert "Stub: true" in result


def test_serialize_multiple_kinds() -> None:
    """Test serializing an entity with multiple kinds (punning)."""
    entity = OntologyEntity(
        uri="http://example.org/Both",
        kinds=frozenset({"class", "individual"}),
        labels=(Text(value="Both", language="en"),),
        alt_labels=(),
        descriptions={},
        is_deprecated=False,
        is_stub=False,
        constraints=(),
    )

    result = serialize_entity(entity)

    assert "Type: class, individual" in result


def test_serialize_deterministic() -> None:
    """Test that serialization is deterministic."""
    entity = OntologyEntity(
        uri="http://example.org/Person",
        kinds=frozenset({"class"}),
        labels=(
            Text(value="Person", language="en"),
            Text(value="Pessoa", language="pt"),
        ),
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

    result1 = serialize_entity(entity)
    result2 = serialize_entity(entity)

    assert result1 == result2
