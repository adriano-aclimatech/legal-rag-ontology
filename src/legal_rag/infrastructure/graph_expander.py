"""Graph expansion using Neo4j.

Expands retrieved entities by traversing N hops in the Neo4j graph.
Marks expanded items with origin='graph_expansion' and hop count.
"""

from typing import Any, Protocol

from neo4j import Driver, GraphDatabase


class GraphExpanderPort(Protocol):
    """Port for graph expansion operations."""

    def expand(
        self,
        seed_uris: list[str],
        max_hops: int = 2,
        predicates: list[str] | None = None,
    ) -> list[dict[str, Any]]:
        """Expand seed entities by traversing the graph.

        Args:
            seed_uris: List of entity URIs to expand from.
            max_hops: Maximum number of hops to traverse.
            predicates: Optional list of predicates to follow. If None, follows all.

        Returns:
            List of expanded entities with origin and hops metadata.
        """
        ...


class Neo4jGraphExpander:
    """Graph expander using Neo4j."""

    def __init__(self, driver: Driver) -> None:
        """Initialize the graph expander.

        Args:
            driver: Neo4j driver instance.
        """
        self.driver = driver

    @classmethod
    def from_config(cls, uri: str, user: str, password: str) -> "Neo4jGraphExpander":
        """Create a graph expander from configuration.

        Args:
            uri: Neo4j URI (e.g., bolt://localhost:7687).
            user: Neo4j username.
            password: Neo4j password.

        Returns:
            Neo4jGraphExpander instance.
        """
        driver = GraphDatabase.driver(uri, auth=(user, password))
        return cls(driver)

    def expand(
        self,
        seed_uris: list[str],
        max_hops: int = 2,
        predicates: list[str] | None = None,
    ) -> list[dict[str, Any]]:
        """Expand seed entities by traversing the graph.

        Args:
            seed_uris: List of entity URIs to expand from.
            max_hops: Maximum number of hops to traverse.
            predicates: Optional list of predicates to follow. If None, follows all.

        Returns:
            List of expanded entities with origin and hops metadata.
        """
        if not seed_uris:
            return []

        expanded = []
        seen_uris = set(seed_uris)

        with self.driver.session() as session:
            # Build predicate filter
            predicate_filter = ""
            if predicates:
                predicate_list = ", ".join([f"'{p}'" for p in predicates])
                predicate_filter = f"AND r.predicate IN [{predicate_list}]"

            # Traverse graph hop by hop
            current_level = seed_uris
            for hop in range(1, max_hops + 1):
                if not current_level:
                    break

                # Query for neighbors at this hop
                query = f"""
                    UNWIND $uris AS uri
                    MATCH (e:Entity {{uri: uri}})-[r:RELATIONSHIP]->(neighbor:Entity)
                    WHERE neighbor.uri IS NOT NULL
                    {predicate_filter}
                    RETURN DISTINCT neighbor.uri AS uri,
                           neighbor.label AS label,
                           neighbor.definition AS definition,
                           neighbor.entity_type AS entity_type,
                           r.predicate AS predicate,
                           r.kind AS kind
                """

                result = session.run(query, uris=current_level)
                next_level = []

                for record in result:
                    uri = record["uri"]
                    if uri and uri not in seen_uris:
                        seen_uris.add(uri)
                        next_level.append(uri)
                        expanded.append(
                            {
                                "uri": uri,
                                "label": record.get("label", ""),
                                "definition": record.get("definition", ""),
                                "entity_type": record.get("entity_type", []),
                                "origin": "graph_expansion",
                                "hops": hop,
                                "predicate": record.get("predicate", ""),
                                "kind": record.get("kind", ""),
                            }
                        )

                current_level = next_level

        return expanded

    def close(self) -> None:
        """Close the Neo4j driver."""
        self.driver.close()
