"""Tests for OWL-faithful ingestion: property characteristics."""

from pathlib import Path

import pytest

from legal_rag.infrastructure.owl_parser import parse_ontology


@pytest.fixture
def ontology_with_property_characteristics(tmp_path: Path) -> Path:
    """Create an ontology with property characteristics."""
    ontology = tmp_path / "characteristics.ttl"
    ontology.write_text(
        """@prefix : <http://example.org/onto#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

<http://example.org/onto> a owl:Ontology .

:hasDefendant a owl:ObjectProperty, owl:FunctionalProperty ;
    rdfs:label "has defendant" .

:locatedIn a owl:ObjectProperty, owl:TransitiveProperty ;
    rdfs:label "located in" .

:marriedTo a owl:ObjectProperty, owl:SymmetricProperty ;
    rdfs:label "married to" .

:hasSSN a owl:DatatypeProperty, owl:InverseFunctionalProperty ;
    rdfs:label "has SSN" .
""",
        encoding="utf-8",
    )
    return ontology


def test_parse_functional_property(ontology_with_property_characteristics: Path) -> None:
    """FunctionalProperty declaration must be captured."""
    entities, _ = parse_ontology(ontology_with_property_characteristics)
    has_defendant = next(e for e in entities if "hasDefendant" in e.uri)
    assert "object_property" in has_defendant.kinds
    # The entity should have a flag or property indicating it's functional
    # This will fail initially — RED
    assert hasattr(has_defendant, "is_functional")
    assert has_defendant.is_functional is True


def test_parse_transitive_property(ontology_with_property_characteristics: Path) -> None:
    """TransitiveProperty declaration must be captured."""
    entities, _ = parse_ontology(ontology_with_property_characteristics)
    located_in = next(e for e in entities if "locatedIn" in e.uri)
    assert hasattr(located_in, "is_transitive")
    assert located_in.is_transitive is True


def test_parse_symmetric_property(ontology_with_property_characteristics: Path) -> None:
    """SymmetricProperty declaration must be captured."""
    entities, _ = parse_ontology(ontology_with_property_characteristics)
    married_to = next(e for e in entities if "marriedTo" in e.uri)
    assert hasattr(married_to, "is_symmetric")
    assert married_to.is_symmetric is True


def test_parse_inverse_functional_property(ontology_with_property_characteristics: Path) -> None:
    """InverseFunctionalProperty declaration must be captured."""
    entities, _ = parse_ontology(ontology_with_property_characteristics)
    has_ssn = next(e for e in entities if "hasSSN" in e.uri)
    assert hasattr(has_ssn, "is_inverse_functional")
    assert has_ssn.is_inverse_functional is True


@pytest.fixture
def ontology_with_enumeration(tmp_path: Path) -> Path:
    """Create an ontology with an enumeration class."""
    ontology = tmp_path / "enumeration.ttl"
    ontology.write_text(
        """@prefix : <http://example.org/onto#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

<http://example.org/onto> a owl:Ontology .

:CaseStatus a owl:Class ;
    rdfs:label "case status" ;
    owl:oneOf (:Open :Closed :Pending) .

:Open a owl:NamedIndividual ;
    rdfs:label "open" .

:Closed a owl:NamedIndividual ;
    rdfs:label "closed" .

:Pending a owl:NamedIndividual ;
    rdfs:label "pending" .
""",
        encoding="utf-8",
    )
    return ontology


def test_parse_enumeration_class(ontology_with_enumeration: Path) -> None:
    """owl:oneOf enumeration members must be captured."""
    entities, _ = parse_ontology(ontology_with_enumeration)
    case_status = next(e for e in entities if "CaseStatus" in e.uri)
    assert len(case_status.enumeration_members) == 3
    assert "http://example.org/onto#Open" in case_status.enumeration_members
    assert "http://example.org/onto#Closed" in case_status.enumeration_members
    assert "http://example.org/onto#Pending" in case_status.enumeration_members


@pytest.fixture
def ontology_with_complement_and_key(tmp_path: Path) -> Path:
    """Create an ontology with complementOf and hasKey."""
    ontology = tmp_path / "complement_key.ttl"
    ontology.write_text(
        """@prefix : <http://example.org/onto#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

<http://example.org/onto> a owl:Ontology .

:LivingThing a owl:Class ;
    rdfs:label "living thing" .

:NonLivingThing a owl:Class ;
    rdfs:label "non-living thing" ;
    owl:complementOf :LivingThing .

:Person a owl:Class ;
    rdfs:label "person" ;
    owl:hasKey (:ssn) .

:ssn a owl:DatatypeProperty ;
    rdfs:label "SSN" .

:alice a :Person ;
    owl:differentFrom :bob .

:bob a :Person ;
    rdfs:label "Bob" .
""",
        encoding="utf-8",
    )
    return ontology


def test_parse_complement_of(ontology_with_complement_and_key: Path) -> None:
    """owl:complementOf must be captured."""
    entities, _ = parse_ontology(ontology_with_complement_and_key)
    non_living = next(e for e in entities if "NonLivingThing" in e.uri)
    assert non_living.complement_of == "http://example.org/onto#LivingThing"


def test_parse_has_key(ontology_with_complement_and_key: Path) -> None:
    """owl:hasKey must be captured."""
    entities, _ = parse_ontology(ontology_with_complement_and_key)
    person = next(e for e in entities if "Person" in e.uri and "NonLiving" not in e.uri)
    assert len(person.key_properties) == 1
    assert "http://example.org/onto#ssn" in person.key_properties


def test_parse_different_from(ontology_with_complement_and_key: Path) -> None:
    """owl:differentFrom must be captured."""
    entities, _ = parse_ontology(ontology_with_complement_and_key)
    alice = next(e for e in entities if "alice" in e.uri)
    assert len(alice.different_from) == 1
    assert "http://example.org/onto#bob" in alice.different_from
