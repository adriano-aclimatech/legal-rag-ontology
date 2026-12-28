"""OWL ontology parser using rdflib.

Parses OWL/RDF ontologies into domain entities and edges, following strategy D
from the 1.2 spike report. Handles:
- Named classes, individuals, properties
- Class hierarchies (subClassOf, equivalentClass)
- Restrictions (someValuesFrom, allValuesFrom, hasValue, cardinality)
- Inverse property restrictions
- Union and intersection fillers
- Blank nodes and RDF lists
- Multiple labels and languages
- Deprecated entities
- Punning (entity as both class and individual)
- Unresolved owl:imports
"""

import contextlib
from collections.abc import Iterator
from pathlib import Path
from typing import Literal as TypingLiteral

from rdflib import OWL, RDF, RDFS, BNode, Graph, Literal, URIRef
from rdflib.collection import Collection
from rdflib.namespace import SKOS
from rdflib.term import Node

from legal_rag.domain.entities import Edge, OntologyEntity, Text

EntityKind = TypingLiteral[
    "class",
    "individual",
    "object_property",
    "datatype_property",
    "annotation_property",
]

EdgeKind = TypingLiteral[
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

EdgeGroup = TypingLiteral["union", "intersection"]


def parse_ontology(ontology_path: Path) -> tuple[list[OntologyEntity], list[Edge]]:
    """Parse an OWL ontology file into entities and edges.

    Args:
        ontology_path: Path to the OWL/RDF file (Turtle, RDF/XML, etc.).

    Returns:
        A tuple of (entities, edges).

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If the file cannot be parsed.
    """
    if not ontology_path.exists():
        raise FileNotFoundError(f"Ontology file not found: {ontology_path}")

    graph = Graph()
    try:
        # Auto-detect format from extension
        suffix = ontology_path.suffix.lower()
        format_map = {
            ".ttl": "turtle",
            ".owl": "xml",
            ".rdf": "xml",
            ".xml": "xml",
            ".n3": "n3",
            ".nt": "nt",
        }
        fmt = format_map.get(suffix, "turtle")
        graph.parse(str(ontology_path), format=fmt)
    except Exception as e:
        raise ValueError(f"Failed to parse ontology: {e}") from e

    entities = list(_extract_entities(graph))
    edges = list(_extract_edges(graph))

    return entities, edges


def _is_vocabulary(uri: URIRef) -> bool:
    """True for RDF, RDFS, OWL and XSD terms. Those are not domain individuals."""
    return str(uri).startswith((str(RDF), str(RDFS), str(OWL), "http://www.w3.org/2001/XMLSchema#"))


def _extract_entities(graph: Graph) -> Iterator[OntologyEntity]:
    """Extract all entities from the ontology graph."""
    # Collect all URIs that are declared as classes, individuals, or properties
    entity_uris: set[URIRef] = set()

    # Classes
    for cls in graph.subjects(RDF.type, OWL.Class):
        if isinstance(cls, URIRef):
            entity_uris.add(cls)

    # Individuals
    for ind in graph.subjects(RDF.type, OWL.NamedIndividual):
        if isinstance(ind, URIRef):
            entity_uris.add(ind)
    # Individuals declared as such, or typed with a class from this ontology.
    for ind, _, obj in graph.triples((None, RDF.type, None)):
        if isinstance(ind, URIRef) and isinstance(obj, URIRef) and not _is_vocabulary(obj):
            entity_uris.add(ind)

    # Properties
    for prop_type in (OWL.ObjectProperty, OWL.DatatypeProperty, OWL.AnnotationProperty):
        for prop in graph.subjects(RDF.type, prop_type):
            if isinstance(prop, URIRef):
                entity_uris.add(prop)

    # Build entities
    for uri in entity_uris:
        yield _build_entity(graph, uri)


def _build_entity(graph: Graph, uri: URIRef) -> OntologyEntity:
    """Build an OntologyEntity from the graph."""
    # Determine kinds
    kinds: set[EntityKind] = set()
    if (uri, RDF.type, OWL.Class) in graph:
        kinds.add("class")
    if (uri, RDF.type, OWL.NamedIndividual) in graph:
        kinds.add("individual")
    for _, _, obj in graph.triples((uri, RDF.type, None)):
        if isinstance(obj, URIRef) and not _is_vocabulary(obj):
            kinds.add("individual")
    if (uri, RDF.type, OWL.ObjectProperty) in graph:
        kinds.add("object_property")
    if (uri, RDF.type, OWL.DatatypeProperty) in graph:
        kinds.add("datatype_property")
    if (uri, RDF.type, OWL.AnnotationProperty) in graph:
        kinds.add("annotation_property")

    # If no kinds detected, it's a stub (referenced but not declared)
    is_stub = len(kinds) == 0
    if is_stub:
        kinds.add("class")  # Default to class for stubs

    # Extract labels
    labels = []
    for _, _, obj in graph.triples((uri, RDFS.label, None)):
        if isinstance(obj, Literal):
            labels.append(Text(value=str(obj), language=obj.language))

    # Extract alt labels
    alt_labels = []
    for _, _, obj in graph.triples((uri, SKOS.altLabel, None)):
        if isinstance(obj, Literal):
            alt_labels.append(Text(value=str(obj), language=obj.language))

    # Extract descriptions (rdfs:comment, definitions, etc.)
    descriptions: dict[str, tuple[Text, ...]] = {}
    for pred in [RDFS.comment, SKOS.definition, SKOS.note, SKOS.scopeNote]:
        desc_texts = []
        for _, _, obj in graph.triples((uri, pred, None)):
            if isinstance(obj, Literal):
                desc_texts.append(Text(value=str(obj), language=obj.language))
        if desc_texts:
            descriptions[str(pred)] = tuple(desc_texts)

    # Check deprecated
    is_deprecated = (uri, OWL.deprecated, Literal(True)) in graph or (
        uri,
        OWL.deprecated,
        Literal("true"),
    ) in graph

    # Extract property characteristics
    is_functional = (uri, RDF.type, OWL.FunctionalProperty) in graph
    is_inverse_functional = (uri, RDF.type, OWL.InverseFunctionalProperty) in graph
    is_symmetric = (uri, RDF.type, OWL.SymmetricProperty) in graph
    is_asymmetric = (uri, RDF.type, OWL.AsymmetricProperty) in graph
    is_reflexive = (uri, RDF.type, OWL.ReflexiveProperty) in graph
    is_irreflexive = (uri, RDF.type, OWL.IrreflexiveProperty) in graph
    is_transitive = (uri, RDF.type, OWL.TransitiveProperty) in graph

    # Extract enumeration members (owl:oneOf)
    enumeration_members: list[str] = []
    for _, _, oneof_list in graph.triples((uri, OWL.oneOf, None)):
        # oneOf points to an RDF list
        try:
            from rdflib.collection import Collection

            members = list(Collection(graph, oneof_list))
            for member in members:
                if isinstance(member, (URIRef, Literal)):
                    enumeration_members.append(str(member))
        except Exception:
            pass

    # Extract complementOf
    complement_of: str | None = None
    for _, _, comp in graph.triples((uri, OWL.complementOf, None)):
        if isinstance(comp, URIRef):
            complement_of = str(comp)
            break

    # Extract hasKey
    key_properties: list[str] = []
    for _, _, key_list in graph.triples((uri, OWL.hasKey, None)):
        try:
            from rdflib.collection import Collection

            keys = list(Collection(graph, key_list))
            for key in keys:
                if isinstance(key, URIRef):
                    key_properties.append(str(key))
        except Exception:
            pass

    # Extract differentFrom
    different_from: list[str] = []
    for _, _, diff in graph.triples((uri, OWL.differentFrom, None)):
        if isinstance(diff, URIRef):
            different_from.append(str(diff))

    # Extract constraints (cardinality restrictions)
    constraints: list[tuple[str, str, int]] = []
    for _, _, restriction in graph.triples((uri, RDFS.subClassOf, None)):
        if isinstance(restriction, BNode):
            on_property = graph.value(restriction, OWL.onProperty)
            if on_property:
                for card_pred, card_kind in [
                    (OWL.cardinality, "exactly"),
                    (OWL.minCardinality, "min"),
                    (OWL.maxCardinality, "max"),
                    (OWL.qualifiedCardinality, "exactly"),
                    (OWL.minQualifiedCardinality, "min"),
                    (OWL.maxQualifiedCardinality, "max"),
                ]:
                    card_val = graph.value(restriction, card_pred)
                    if card_val is not None:
                        with contextlib.suppress(ValueError, TypeError):
                            constraints.append((str(on_property), card_kind, int(str(card_val))))

    return OntologyEntity(
        uri=str(uri),
        kinds=frozenset(kinds),
        labels=tuple(labels),
        alt_labels=tuple(alt_labels),
        descriptions=descriptions,
        is_deprecated=is_deprecated,
        is_stub=is_stub,
        constraints=tuple(constraints),
        is_functional=is_functional,
        is_inverse_functional=is_inverse_functional,
        is_symmetric=is_symmetric,
        is_asymmetric=is_asymmetric,
        is_reflexive=is_reflexive,
        is_irreflexive=is_irreflexive,
        is_transitive=is_transitive,
        enumeration_members=tuple(enumeration_members),
        complement_of=complement_of,
        key_properties=tuple(key_properties),
        different_from=tuple(different_from),
    )


def _extract_edges(graph: Graph) -> Iterator[Edge]:
    """Extract all edges from the ontology graph using strategy D."""
    # Base edges (strategy A)
    yield from _extract_base_edges(graph)

    # Restriction edges (strategies B, C, D)
    yield from _extract_restriction_edges(graph)


def _extract_base_edges(graph: Graph) -> Iterator[Edge]:
    """Extract base edges: subClassOf, equivalentClass, type, assertions, etc."""
    # subClassOf
    for s, _, o in graph.triples((None, RDFS.subClassOf, None)):
        if isinstance(s, URIRef) and isinstance(o, URIRef):
            yield Edge(
                source=str(s),
                predicate=str(RDFS.subClassOf),
                kind="sub_class_of",
                target=str(o),
            )

    # equivalentClass (decompose into two subClassOf edges)
    for s, _, o in graph.triples((None, OWL.equivalentClass, None)):
        if isinstance(s, URIRef) and isinstance(o, URIRef):
            yield Edge(
                source=str(s),
                predicate=str(RDFS.subClassOf),
                kind="sub_class_of",
                target=str(o),
            )
            yield Edge(
                source=str(o),
                predicate=str(RDFS.subClassOf),
                kind="sub_class_of",
                target=str(s),
            )

    # rdf:type (for individuals)
    for s, _, o in graph.triples((None, RDF.type, None)):
        if (
            isinstance(s, URIRef)
            and isinstance(o, URIRef)
            and o
            not in (
                OWL.Class,
                OWL.NamedIndividual,
                OWL.ObjectProperty,
                OWL.DatatypeProperty,
                OWL.AnnotationProperty,
            )
        ):
            yield Edge(source=str(s), predicate=str(RDF.type), kind="type", target=str(o))

    # Object property assertions
    for s, p, o in graph.triples((None, None, None)):
        if (
            isinstance(s, URIRef)
            and isinstance(p, URIRef)
            and isinstance(o, URIRef)
            and (p, RDF.type, OWL.ObjectProperty) in graph
        ):
            yield Edge(source=str(s), predicate=str(p), kind="assertion", target=str(o))

    # Datatype and annotation values. The lexical value rides on the edge.
    for s, p, o in graph.triples((None, None, None)):
        if not (isinstance(s, URIRef) and isinstance(p, URIRef) and isinstance(o, Literal)):
            continue
        if (p, RDF.type, OWL.DatatypeProperty) not in graph and (
            p,
            RDF.type,
            OWL.AnnotationProperty,
        ) not in graph:
            continue
        datatype = str(o.datatype) if o.datatype is not None else None
        yield Edge(
            source=str(s),
            predicate=str(p),
            kind="assertion",
            target=datatype or str(p),
            value=str(o),
            datatype=datatype,
        )

    # subPropertyOf
    for s, _, o in graph.triples((None, RDFS.subPropertyOf, None)):
        if isinstance(s, URIRef) and isinstance(o, URIRef):
            yield Edge(
                source=str(s),
                predicate=str(RDFS.subPropertyOf),
                kind="sub_property_of",
                target=str(o),
            )

    # inverseOf
    for s, _, o in graph.triples((None, OWL.inverseOf, None)):
        if isinstance(s, URIRef) and isinstance(o, URIRef):
            yield Edge(
                source=str(s), predicate=str(OWL.inverseOf), kind="inverse_of", target=str(o)
            )

    # domain and range
    for s, _, o in graph.triples((None, RDFS.domain, None)):
        if isinstance(s, URIRef) and isinstance(o, URIRef):
            yield Edge(source=str(s), predicate=str(RDFS.domain), kind="domain", target=str(o))
    for s, _, o in graph.triples((None, RDFS.range, None)):
        if isinstance(s, URIRef) and isinstance(o, URIRef):
            yield Edge(source=str(s), predicate=str(RDFS.range), kind="range", target=str(o))


def _extract_restriction_edges(graph: Graph) -> Iterator[Edge]:
    """Extract restriction edges using strategy D."""
    # Find all restrictions (subClassOf or equivalentClass pointing to a restriction)
    for cls, pred, restriction in graph.triples((None, None, None)):
        if pred not in (RDFS.subClassOf, OWL.equivalentClass):
            continue
        if not isinstance(cls, URIRef) or not isinstance(restriction, BNode):
            continue

        # Check if it's a restriction
        on_property = graph.value(restriction, OWL.onProperty)
        if not on_property:
            continue

        # Strategy D: handle different restriction types
        # someValuesFrom
        some_fillers = list(graph.objects(restriction, OWL.someValuesFrom))
        for filler in some_fillers:
            yield from _process_filler(graph, cls, on_property, filler, "some")

        # allValuesFrom
        all_fillers = list(graph.objects(restriction, OWL.allValuesFrom))
        for filler in all_fillers:
            yield from _process_filler(graph, cls, on_property, filler, "all")

        # hasValue
        has_values = list(graph.objects(restriction, OWL.hasValue))
        for value in has_values:
            if isinstance(value, URIRef):
                yield Edge(
                    source=str(cls),
                    predicate=str(on_property),
                    kind="has_value",
                    target=str(value),
                )

        # Qualified cardinality
        for card_pred in [
            OWL.qualifiedCardinality,
            OWL.minQualifiedCardinality,
            OWL.maxQualifiedCardinality,
        ]:
            card_val = graph.value(restriction, card_pred)
            on_class = graph.value(restriction, OWL.onClass)
            if card_val is not None and on_class and isinstance(on_class, URIRef):
                with contextlib.suppress(ValueError, TypeError):
                    yield Edge(
                        source=str(cls),
                        predicate=str(on_property),
                        kind="qualified_cardinality",
                        target=str(on_class),
                        cardinality=(str(card_pred), int(str(card_val))),
                    )


def _process_filler(
    graph: Graph,
    cls: URIRef,
    on_property: Node,
    filler: Node,
    base_kind: TypingLiteral["some", "all"],
) -> Iterator[Edge]:
    """Process a restriction filler, handling unions, intersections, and inverse properties."""
    # Named class filler
    if isinstance(filler, URIRef):
        yield Edge(
            source=str(cls),
            predicate=str(on_property),
            kind=base_kind,
            target=str(filler),
        )
        return

    # Blank node filler - could be union, intersection, or inverse
    if not isinstance(filler, BNode):
        return

    # Check for owl:inverseOf
    inverse_of = graph.value(filler, OWL.inverseOf)
    if inverse_of and isinstance(inverse_of, URIRef):
        inverse_kind: TypingLiteral["inverse_some", "inverse_all"] = (
            "inverse_some" if base_kind == "some" else "inverse_all"
        )
        # The inverse restriction means: some target has property to source
        # So we reverse the edge direction
        for s, _, _o in graph.triples((None, RDFS.subClassOf, filler)):
            if isinstance(s, URIRef):
                yield Edge(
                    source=str(inverse_of),
                    predicate=str(on_property),
                    kind=inverse_kind,
                    target=str(s),
                )
        return

    # Check for unionOf or intersectionOf
    for list_pred, group_str in [
        (OWL.unionOf, "union"),
        (OWL.intersectionOf, "intersection"),
    ]:
        list_node = graph.value(filler, list_pred)
        if list_node:
            try:
                members = list(Collection(graph, list_node))
                for member in members:
                    if isinstance(member, URIRef):
                        if base_kind in ("some", "all"):
                            member_kind: EdgeKind = f"{base_kind}_member"  # type: ignore[assignment]
                        else:
                            member_kind = base_kind
                        group: EdgeGroup = group_str  # type: ignore[assignment]
                        yield Edge(
                            source=str(cls),
                            predicate=str(on_property),
                            kind=member_kind,
                            target=str(member),
                            group=group,
                        )
            except Exception:
                pass
