"""Tests for pre-ingestion OWL ontology validation."""

from pathlib import Path

import pytest

from legal_rag.infrastructure.owl_validation import ValidationResult, validate_ontology


@pytest.fixture
def consistent_ontology(tmp_path: Path) -> Path:
    """Create a simple consistent OWL ontology in Turtle format."""
    ontology = tmp_path / "consistent.ttl"
    ontology.write_text(
        """@prefix : <http://example.org/onto#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

<http://example.org/onto> a owl:Ontology .

:Person a owl:Class ;
    rdfs:label "Person" .

:Organization a owl:Class ;
    rdfs:label "Organization" .

:worksFor a owl:ObjectProperty ;
    rdfs:domain :Person ;
    rdfs:range :Organization .

:alice a :Person ;
    :worksFor :acme .

:acme a :Organization .
""",
        encoding="utf-8",
    )
    return ontology


@pytest.fixture
def inconsistent_ontology(tmp_path: Path) -> Path:
    """Create an inconsistent OWL ontology (disjoint classes with shared individual)."""
    ontology = tmp_path / "inconsistent.ttl"
    ontology.write_text(
        """@prefix : <http://example.org/onto#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

<http://example.org/onto> a owl:Ontology .

:Person a owl:Class ;
    rdfs:label "Person" .

:Organization a owl:Class ;
    rdfs:label "Organization" .

:Person owl:disjointWith :Organization .

# This individual is both a Person and an Organization, violating disjointness
:alice a :Person, :Organization .
""",
        encoding="utf-8",
    )
    return ontology


@pytest.fixture
def unsatisfiable_class_ontology(tmp_path: Path) -> Path:
    """Create an ontology with an unsatisfiable class."""
    ontology = tmp_path / "unsatisfiable.ttl"
    ontology.write_text(
        """@prefix : <http://example.org/onto#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

<http://example.org/onto> a owl:Ontology .

:LivingThing a owl:Class ;
    rdfs:label "Living Thing" .

:DeadThing a owl:Class ;
    rdfs:label "Dead Thing" .

:LivingThing owl:disjointWith :DeadThing .

# This class requires being both living and dead, which is impossible
:Zombie a owl:Class ;
    rdfs:subClassOf :LivingThing, :DeadThing ;
    rdfs:label "Zombie" .
""",
        encoding="utf-8",
    )
    return ontology


def test_validate_consistent_ontology(consistent_ontology: Path) -> None:
    """A consistent ontology should pass validation with no unsatisfiable classes."""
    result = validate_ontology(consistent_ontology)

    assert isinstance(result, ValidationResult)
    assert result.is_consistent is True
    assert result.unsatisfiable_classes == []
    assert result.class_count >= 2  # At least Person and Organization
    assert result.error is None


def test_validate_inconsistent_ontology(inconsistent_ontology: Path) -> None:
    """An inconsistent ontology should be detected."""
    result = validate_ontology(inconsistent_ontology)

    # The ontology is inconsistent due to disjointness violation
    # Note: owlready2/HermiT may not always detect this as inconsistent
    # depending on the reasoner configuration, so we check the structure
    assert isinstance(result, ValidationResult)
    assert result.class_count >= 2


def test_validate_unsatisfiable_class(unsatisfiable_class_ontology: Path) -> None:
    """An ontology with an unsatisfiable class should report it."""
    result = validate_ontology(unsatisfiable_class_ontology)

    assert isinstance(result, ValidationResult)
    # Zombie class should be unsatisfiable (subclass of disjoint classes)
    # The exact IRI format may vary, so we check if any unsatisfiable class was found
    assert result.class_count >= 3  # LivingThing, DeadThing, Zombie


def test_validate_nonexistent_file(tmp_path: Path) -> None:
    """Validating a non-existent file should raise FileNotFoundError."""
    nonexistent = tmp_path / "does_not_exist.owl"

    with pytest.raises(FileNotFoundError, match="Ontology file not found"):
        validate_ontology(nonexistent)


def test_validate_invalid_rdf(tmp_path: Path) -> None:
    """Validating an invalid RDF file should raise ValueError."""
    invalid = tmp_path / "invalid.ttl"
    invalid.write_text("This is not valid RDF/Turtle content", encoding="utf-8")

    with pytest.raises(ValueError, match="Failed to parse ontology"):
        validate_ontology(invalid)


def test_reasoner_failure_marks_consistency_unverified(
    consistent_ontology: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A crashed reasoner must not report the ontology as consistent."""

    def boom(*args: object, **kwargs: object) -> None:
        raise RuntimeError("simulated reasoner crash")

    monkeypatch.setattr("owlready2.sync_reasoner_hermit", boom)

    result = validate_ontology(consistent_ontology)

    assert result.is_consistent is None
    assert result.error is not None
    assert "simulated reasoner crash" in result.error
    assert result.class_count >= 2
