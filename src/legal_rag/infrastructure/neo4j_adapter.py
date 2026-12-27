"""Neo4j adapter for upserting ontology entities and edges.

Provides idempotent upsert operations for the Neo4j graph database.
Uses MERGE to ensure no duplicates on re-ingestion.
"""

import json
from typing import Protocol

from neo4j import Driver, GraphDatabase

from legal_rag.domain.entities import Edge, OntologyEntity, Text


class Neo4jPort(Protocol):
    """Port for Neo4j operations."""

    def upsert_entity(self, entity: OntologyEntity) -> None:
        """Upsert an entity into Neo4j."""
        ...

    def upsert_edge(self, edge: Edge) -> None:
        """Upsert an edge into Neo4j."""
        ...

    def upsert_entities(self, entities: list[OntologyEntity]) -> None:
        """Upsert multiple entities."""
        ...

    def upsert_edges(self, edges: list[Edge]) -> None:
        """Upsert multiple edges."""
        ...


def _texts(texts: tuple[Text, ...]) -> str:
    """Encode multilingual texts as a JSON string. Neo4j cannot store maps."""
    return json.dumps([{"value": text.value, "language": text.language} for text in texts])


def _descriptions(descriptions: dict[str, tuple[Text, ...]]) -> str:
    """Encode descriptions as a JSON string."""
    return json.dumps(
        {
            predicate: [{"value": text.value, "language": text.language} for text in texts]
            for predicate, texts in descriptions.items()
        }
    )


def _constraints(constraints: tuple[tuple[str, str, int], ...]) -> str:
    """Encode cardinality constraints as a JSON string."""
    return json.dumps(
        [{"property": prop, "kind": kind, "count": count} for prop, kind, count in constraints]
    )


def _enumeration_members(members: tuple[str, ...]) -> str:
    """Encode enumeration members as a JSON string."""
    return json.dumps(list(members))


def _key_properties(props: tuple[str, ...]) -> str:
    """Encode key properties as a JSON string."""
    return json.dumps(list(props))


def _different_from(uris: tuple[str, ...]) -> str:
    """Encode differentFrom URIs as a JSON string."""
    return json.dumps(list(uris))


def _entity_name(entity: OntologyEntity) -> str:
    """Return a human-readable name for the entity.

    Uses the first rdfs:label if present, otherwise falls back to the IRI local part
    (the fragment after '#' or the segment after the last '/').
    """
    if entity.labels:
        return entity.labels[0].value
    # Fall back to IRI fragment
    uri = entity.uri
    if "#" in uri:
        return uri.rsplit("#", 1)[1]
    return uri.rsplit("/", 1)[-1]


class Neo4jAdapter:
    """Neo4j adapter implementing the Neo4jPort."""

    def __init__(self, driver: Driver) -> None:
        """Initialize the adapter with a Neo4j driver.

        Args:
            driver: A Neo4j driver instance.
        """
        self.driver = driver

    @classmethod
    def from_config(cls, uri: str, user: str, password: str) -> "Neo4jAdapter":
        """Create an adapter from connection configuration.

        Args:
            uri: Neo4j URI (e.g., bolt://localhost:7687).
            user: Neo4j username.
            password: Neo4j password.

        Returns:
            A Neo4jAdapter instance.
        """
        driver = GraphDatabase.driver(uri, auth=(user, password))
        return cls(driver)

    def close(self) -> None:
        """Close the Neo4j driver."""
        self.driver.close()

    def upsert_entity(self, entity: OntologyEntity) -> None:
        """Upsert an entity into Neo4j.

        Uses MERGE to ensure idempotency. The entity is identified by its URI.

        Args:
            entity: The entity to upsert.
        """
        with self.driver.session() as session:
            session.run(
                """
                MERGE (e:Entity {uri: $uri})
                SET e.kinds = $kinds,
                    e.name = $name,
                    e.labels = $labels,
                    e.alt_labels = $alt_labels,
                    e.descriptions = $descriptions,
                    e.is_deprecated = $is_deprecated,
                    e.is_stub = $is_stub,
                    e.constraints = $constraints,
                    e.is_functional = $is_functional,
                    e.is_inverse_functional = $is_inverse_functional,
                    e.is_symmetric = $is_symmetric,
                    e.is_asymmetric = $is_asymmetric,
                    e.is_reflexive = $is_reflexive,
                    e.is_irreflexive = $is_irreflexive,
                    e.is_transitive = $is_transitive,
                    e.enumeration_members = $enumeration_members,
                    e.complement_of = $complement_of,
                    e.key_properties = $key_properties,
                    e.different_from = $different_from
                """,
                uri=entity.uri,
                name=_entity_name(entity),
                kinds=list(entity.kinds),
                labels=_texts(entity.labels),
                alt_labels=_texts(entity.alt_labels),
                descriptions=_descriptions(entity.descriptions),
                is_deprecated=entity.is_deprecated,
                is_stub=entity.is_stub,
                constraints=_constraints(entity.constraints),
                is_functional=entity.is_functional,
                is_inverse_functional=entity.is_inverse_functional,
                is_symmetric=entity.is_symmetric,
                is_asymmetric=entity.is_asymmetric,
                is_reflexive=entity.is_reflexive,
                is_irreflexive=entity.is_irreflexive,
                is_transitive=entity.is_transitive,
                enumeration_members=_enumeration_members(entity.enumeration_members),
                complement_of=entity.complement_of,
                key_properties=_key_properties(entity.key_properties),
                different_from=_different_from(entity.different_from),
            )

    def upsert_edge(self, edge: Edge) -> None:
        """Upsert an edge into Neo4j.

        Uses MERGE to ensure idempotency. The edge is identified by
        source URI, predicate, kind, and target URI.

        Args:
            edge: The edge to upsert.
        """
        with self.driver.session() as session:
            session.run(
                """
                MERGE (source:Entity {uri: $source_uri})
                MERGE (target:Entity {uri: $target_uri})
                MERGE (source)-[r:RELATIONSHIP {
                    predicate: $predicate,
                    kind: $kind
                }]->(target)
                SET r.group = $group,
                    r.cardinality = $cardinality,
                    r.value = $value,
                    r.datatype = $datatype
                """,
                source_uri=edge.source,
                target_uri=edge.target,
                predicate=edge.predicate,
                kind=edge.kind,
                group=edge.group,
                cardinality=(
                    json.dumps([edge.cardinality[0], edge.cardinality[1]])
                    if edge.cardinality is not None
                    else None
                ),
                value=edge.value,
                datatype=edge.datatype,
            )

    def upsert_entities(self, entities: list[OntologyEntity]) -> None:
        """Upsert multiple entities.

        Args:
            entities: List of entities to upsert.
        """
        for entity in entities:
            self.upsert_entity(entity)

    def upsert_edges(self, edges: list[Edge]) -> None:
        """Upsert multiple edges.

        Args:
            edges: List of edges to upsert.
        """
        for edge in edges:
            self.upsert_edge(edge)
