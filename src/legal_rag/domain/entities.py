"""Domain entities for the legal ontology RAG system.

This module defines the core data structures used throughout the system:
- OntologyEntity: represents a class, individual, or property in the ontology
- Edge: represents a relationship between entities
- Text: represents a multilingual text value
"""

from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class Text:
    """A multilingual text value.

    Attributes:
        value: The text content.
        language: The language tag (e.g., 'en', 'pt'), or None if untagged.
    """

    value: str
    language: str | None


@dataclass(frozen=True)
class OntologyEntity:
    """An entity in the ontology (class, individual, or property).

    Attributes:
        uri: The unique identifier for this entity.
        kinds: The type(s) of this entity (can be multiple if punned).
        labels: All labels for this entity, with language tags.
        alt_labels: Alternative labels (skos:altLabel).
        descriptions: Descriptions keyed by predicate URI (rdfs:comment, definitions, etc.).
        is_deprecated: Whether this entity is marked as deprecated.
        is_stub: Whether this entity is a stub (referenced but not declared).
        constraints: Cardinality constraints as (property_uri, kind, count) tuples.
        is_functional: Whether this is an owl:FunctionalProperty.
        is_inverse_functional: Whether this is an owl:InverseFunctionalProperty.
        is_symmetric: Whether this is an owl:SymmetricProperty.
        is_asymmetric: Whether this is an owl:AsymmetricProperty.
        is_reflexive: Whether this is an owl:ReflexiveProperty.
        is_irreflexive: Whether this is an owl:IrreflexiveProperty.
        is_transitive: Whether this is an owl:TransitiveProperty.
    """

    uri: str
    kinds: frozenset[
        Literal[
            "class",
            "individual",
            "object_property",
            "datatype_property",
            "annotation_property",
        ]
    ]
    labels: tuple[Text, ...]
    alt_labels: tuple[Text, ...]
    descriptions: dict[str, tuple[Text, ...]]
    is_deprecated: bool
    is_stub: bool
    constraints: tuple[tuple[str, str, int], ...]
    is_functional: bool = False
    is_inverse_functional: bool = False
    is_symmetric: bool = False
    is_asymmetric: bool = False
    is_reflexive: bool = False
    is_irreflexive: bool = False
    is_transitive: bool = False
    enumeration_members: tuple[str, ...] = ()
    complement_of: str | None = None
    key_properties: tuple[str, ...] = ()
    different_from: tuple[str, ...] = ()


@dataclass(frozen=True)
class Edge:
    """A relationship between two entities in the ontology.

    Attributes:
        source: The URI of the source entity.
        predicate: The property URI (or rdfs:subClassOf, rdf:type, etc.).
        kind: The type of relationship.
        target: The URI of the target entity.
        group: For union/intersection fillers, indicates which group.
        cardinality: For qualified cardinality restrictions, (property_uri, count).
        value: Lexical value of a literal assertion, if this edge carries one.
        datatype: Datatype URI of that literal, if any.
    """

    source: str
    predicate: str
    kind: Literal[
        "sub_class_of",
        "type",
        "assertion",
        "sub_property_of",
        "inverse_of",
        "domain",
        "range",
        "some",
        "all",
        "has_value",
        "inverse_some",
        "inverse_all",
        "qualified_cardinality",
    ]
    target: str
    group: Literal["union", "intersection"] | None = None
    cardinality: tuple[str, int] | None = None
    value: str | None = None
    datatype: str | None = None
