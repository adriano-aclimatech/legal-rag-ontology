"""Neo4j adapter for upserting ontology entities and edges.

Provides idempotent upsert operations for the Neo4j graph database.
Uses MERGE to ensure no duplicates on re-ingestion.
"""

from typing import Protocol

from neo4j import Driver, GraphDatabase  # type: ignore[import-not-found]

from legal_rag.domain.entities import Edge, OntologyEntity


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
                    e.labels = $labels,
                    e.alt_labels = $alt_labels,
                    e.descriptions = $descriptions,
                    e.is_deprecated = $is_deprecated,
                    e.is_stub = $is_stub,
                    e.constraints = $constraints
                """,
                uri=entity.uri,
                kinds=list(entity.kinds),
                labels=[
                    {"value": label.value, "language": label.language} for label in entity.labels
                ],
                alt_labels=[
                    {"value": alt.value, "language": alt.language} for alt in entity.alt_labels
                ],
                descriptions={
                    pred: [{"value": text.value, "language": text.language} for text in texts]
                    for pred, texts in entity.descriptions.items()
                },
                is_deprecated=entity.is_deprecated,
                is_stub=entity.is_stub,
                constraints=[
                    {"property": prop, "kind": kind, "count": count}
                    for prop, kind, count in entity.constraints
                ],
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
                MATCH (source:Entity {uri: $source_uri})
                MATCH (target:Entity {uri: $target_uri})
                MERGE (source)-[r:RELATIONSHIP {
                    predicate: $predicate,
                    kind: $kind
                }]->(target)
                SET r.group = $group,
                    r.cardinality = $cardinality
                """,
                source_uri=edge.source,
                target_uri=edge.target,
                predicate=edge.predicate,
                kind=edge.kind,
                group=edge.group,
                cardinality=edge.cardinality,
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
