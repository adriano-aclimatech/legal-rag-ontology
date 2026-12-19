"""Tests for the OWL parser."""

from pathlib import Path

import pytest

from legal_rag.domain.entities import Edge, OntologyEntity
from legal_rag.infrastructure.owl_parser import parse_ontology

FIXTURES_DIR = Path(__file__).parent / "fixtures" / "ontology"


def test_parse_basics_fixture() -> None:
    """Test parsing the basics.ttl fixture."""
    entities, edges = parse_ontology(FIXTURES_DIR / "basics.ttl")

    # Should have classes and individuals
    assert len(entities) > 0
    assert any(e.kinds == frozenset({"class"}) for e in entities)

    # Should have subClassOf edges
    assert any(e.kind == "sub_class_of" for e in edges)


def test_parse_restrictions_fixture() -> None:
    """Test parsing the restrictions.ttl fixture."""
    entities, edges = parse_ontology(FIXTURES_DIR / "restrictions.ttl")

    # Should have restriction edges
    restriction_kinds = {"some", "all", "has_value", "qualified_cardinality"}
    assert any(e.kind in restriction_kinds for e in edges)


def test_parse_class_expressions_fixture() -> None:
    """Test parsing the class_expressions.ttl fixture."""
    entities, edges = parse_ontology(FIXTURES_DIR / "class_expressions.ttl")

    # Should have union/intersection edges
    assert any(e.group in ("union", "intersection") for e in edges)


def test_parse_annotations_fixture() -> None:
    """Test parsing the annotations.ttl fixture."""
    entities, edges = parse_ontology(FIXTURES_DIR / "annotations.ttl")

    # Should have entities with labels
    assert any(len(e.labels) > 0 for e in entities)

    # Should have deprecated entities
    assert any(e.is_deprecated for e in entities)


def test_parse_imports_and_inferred_fixture() -> None:
    """Test parsing the imports_and_inferred.ttl fixture."""
    entities, edges = parse_ontology(FIXTURES_DIR / "imports_and_inferred.ttl")

    # Should parse without errors
    assert len(entities) > 0
    assert len(edges) > 0


def test_parse_rdfxml_fixture() -> None:
    """Test parsing the rdfxml.owl fixture."""
    entities, edges = parse_ontology(FIXTURES_DIR / "rdfxml.owl")

    # Should parse RDF/XML format
    assert len(entities) > 0
    assert len(edges) > 0


def test_parse_nonexistent_file() -> None:
    """Test that parsing a nonexistent file raises FileNotFoundError."""
    with pytest.raises(FileNotFoundError, match="Ontology file not found"):
        parse_ontology(Path("/nonexistent/file.ttl"))


def test_parse_invalid_file(tmp_path: Path) -> None:
    """Test that parsing an invalid file raises ValueError."""
    invalid_file = tmp_path / "invalid.ttl"
    invalid_file.write_text("This is not valid Turtle syntax")

    with pytest.raises(ValueError, match="Failed to parse ontology"):
        parse_ontology(invalid_file)


def test_entity_structure() -> None:
    """Test that entities have the expected structure."""
    entities, _ = parse_ontology(FIXTURES_DIR / "basics.ttl")

    for entity in entities:
        assert isinstance(entity, OntologyEntity)
        assert isinstance(entity.uri, str)
        assert isinstance(entity.kinds, frozenset)
        assert isinstance(entity.labels, tuple)
        assert isinstance(entity.alt_labels, tuple)
        assert isinstance(entity.descriptions, dict)
        assert isinstance(entity.is_deprecated, bool)
        assert isinstance(entity.is_stub, bool)
        assert isinstance(entity.constraints, tuple)


def test_edge_structure() -> None:
    """Test that edges have the expected structure."""
    _, edges = parse_ontology(FIXTURES_DIR / "basics.ttl")

    for edge in edges:
        assert isinstance(edge, Edge)
        assert isinstance(edge.source, str)
        assert isinstance(edge.predicate, str)
        assert isinstance(edge.kind, str)
        assert isinstance(edge.target, str)
        assert edge.group is None or isinstance(edge.group, str)
        assert edge.cardinality is None or isinstance(edge.cardinality, tuple)


def test_functional_property_is_not_an_individual() -> None:
    """owl:FunctionalProperty is a property characteristic, not a domain individual."""
    entities, _ = parse_ontology(FIXTURES_DIR / "basics.ttl")
    has_main_party = next(e for e in entities if e.uri.endswith("hasMainParty"))
    assert "object_property" in has_main_party.kinds
    assert "individual" not in has_main_party.kinds


def test_literal_assertions_are_kept() -> None:
    """A date and an annotation on an individual must survive parsing."""
    _, edges = parse_ontology(FIXTURES_DIR / "basics.ttl")
    literals = {
        (e.predicate.rsplit("#", 1)[-1], e.value, e.datatype)
        for e in edges
        if e.value is not None and e.source.endswith("agreement1")
    }
    assert ("signedOn", "2020-01-01", "http://www.w3.org/2001/XMLSchema#date") in literals
    assert ("internalNote", "draft", None) in literals or any(
        name == "internalNote" and value == "draft" for name, value, _datatype in literals
    )
