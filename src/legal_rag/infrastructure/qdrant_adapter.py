"""Qdrant adapter for upserting entity embeddings.

Provides idempotent upsert operations for the Qdrant vector database.
Uses content hash to detect changes and avoid re-embedding unchanged entities.
Supports both dense and sparse vectors for hybrid search.
"""

import hashlib
import uuid
from typing import Protocol

from qdrant_client import QdrantClient, models

from legal_rag.domain.entities import Edge, OntologyEntity


class QdrantPort(Protocol):
    """Port for Qdrant operations."""

    def upsert_entity(
        self,
        entity: OntologyEntity,
        dense_vector: list[float],
        sparse_vector: dict[int, float],
        relations: list[Edge],
        source_version: str,
    ) -> bool:
        """Upsert an entity embedding. Returns True if entity was updated."""
        ...

    def upsert_entities(
        self,
        entities_with_vectors: list[
            tuple[OntologyEntity, list[float], dict[int, float], list[Edge], str]
        ],
    ) -> int:
        """Upsert multiple entities. Returns count of updated entities."""
        ...


def point_id(uri: str) -> str:
    """Stable Qdrant point id for an entity URI.

    Qdrant accepts only an unsigned integer or a UUID, not an IRI.
    """
    return str(uuid.uuid5(uuid.NAMESPACE_URL, uri))


def compute_content_hash(entity: OntologyEntity, relations: list[Edge]) -> str:
    """Compute a content hash for an entity and its relations.

    The hash changes when the entity or its relations change, allowing
    detection of entities that need re-embedding.

    Args:
        entity: The entity to hash.
        relations: List of edges where this entity is the source.

    Returns:
        SHA-256 hex digest.
    """
    # Serialize entity to a deterministic string
    parts = [
        entity.uri,
        ",".join(sorted(entity.kinds)),
        ";".join(
            f"{lbl.value}:{lbl.language}" for lbl in sorted(entity.labels, key=lambda x: x.value)
        ),
        ";".join(
            f"{lbl.value}:{lbl.language}"
            for lbl in sorted(entity.alt_labels, key=lambda x: x.value)
        ),
    ]

    # Add descriptions
    for pred in sorted(entity.descriptions.keys()):
        texts = entity.descriptions[pred]
        parts.append(
            f"{pred}:"
            + ";".join(f"{t.value}:{t.language}" for t in sorted(texts, key=lambda x: x.value))
        )

    # Add relations
    for edge in sorted(relations, key=lambda e: (e.predicate, e.target)):
        parts.append(f"{edge.predicate}:{edge.kind}:{edge.target}")

    # Add constraints
    for prop, kind, count in sorted(entity.constraints):
        parts.append(f"{prop}:{kind}:{count}")

    # Add flags
    parts.append(f"deprecated:{entity.is_deprecated}")
    parts.append(f"stub:{entity.is_stub}")

    content = "|".join(parts)
    return hashlib.sha256(content.encode()).hexdigest()


class QdrantAdapter:
    """Qdrant adapter implementing the QdrantPort."""

    def __init__(self, client: QdrantClient, collection_name: str = "ontology_entities") -> None:
        """Initialize the adapter with a Qdrant client.

        Args:
            client: A Qdrant client instance.
            collection_name: Name of the collection to use.
        """
        self.client = client
        self.collection_name = collection_name

    @classmethod
    def from_config(cls, url: str, collection_name: str = "ontology_entities") -> "QdrantAdapter":
        """Create an adapter from connection configuration.

        Args:
            url: Qdrant URL (e.g., http://localhost:6333).
            collection_name: Name of the collection to use.

        Returns:
            A QdrantAdapter instance.
        """
        client = QdrantClient(url=url)
        return cls(client, collection_name)

    def ensure_collection(self, vector_size: int) -> None:
        """Ensure the collection exists with the correct configuration.

        Creates the collection with both dense and sparse vectors if it doesn't exist.

        Args:
            vector_size: Dimension of the dense vectors.
        """
        collections = self.client.get_collections().collections
        if not any(c.name == self.collection_name for c in collections):
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config={
                    "dense": models.VectorParams(size=vector_size, distance=models.Distance.COSINE)
                },
                sparse_vectors_config={
                    "sparse": models.SparseVectorParams(
                        index=models.SparseIndexParams(on_disk=True)
                    )
                },
            )

    def upsert_entity(
        self,
        entity: OntologyEntity,
        dense_vector: list[float],
        sparse_vector: dict[int, float],
        relations: list[Edge],
        source_version: str,
    ) -> bool:
        """Upsert an entity embedding. Returns True if entity was updated.

        Uses content hash to detect changes. Only updates if the hash has changed.

        Args:
            entity: The entity to upsert.
            dense_vector: Dense embedding vector.
            sparse_vector: Sparse embedding vector (index -> value).
            relations: List of edges where this entity is the source.
            source_version: Version identifier for the source ontology.

        Returns:
            True if the entity was updated, False if unchanged.
        """
        content_hash = compute_content_hash(entity, relations)

        # Check if entity exists with same hash
        try:
            existing = self.client.retrieve(
                collection_name=self.collection_name,
                ids=[point_id(entity.uri)],
                with_payload=True,
            )
            if (
                existing
                and existing[0].payload
                and existing[0].payload.get("content_hash") == content_hash
            ):
                return False  # No change
        except Exception:
            pass  # Entity doesn't exist yet

        # Build payload per spec §6
        payload = {
            "uri": entity.uri,
            "label": entity.labels[0].value if entity.labels else "",
            "definition": next(
                (
                    t.value
                    for t in entity.descriptions.get(
                        "http://www.w3.org/2000/01/rdf-schema#comment", ()
                    )
                ),
                "",
            ),
            "entity_type": list(entity.kinds),
            "types": [],  # Would come from rdf:type edges
            "parents": [],  # Would come from subClassOf edges
            "relations": [
                {"predicate": e.predicate, "kind": e.kind, "target": e.target} for e in relations
            ],
            "source_version": source_version,
            "content_hash": content_hash,
            "neo4j_ref": entity.uri,  # URI is the Neo4j node key
        }

        # Upsert to Qdrant
        self.client.upsert(
            collection_name=self.collection_name,
            points=[
                models.PointStruct(
                    id=point_id(entity.uri),
                    vector={
                        "dense": dense_vector,
                        "sparse": models.SparseVector(
                            indices=list(sparse_vector.keys()), values=list(sparse_vector.values())
                        ),
                    },
                    payload=payload,
                )
            ],
        )

        return True

    def upsert_entities(
        self,
        entities_with_vectors: list[
            tuple[OntologyEntity, list[float], dict[int, float], list[Edge], str]
        ],
    ) -> int:
        """Upsert multiple entities. Returns count of updated entities.

        Args:
            entities_with_vectors: List of tuples containing entity, dense_vector,
                sparse_vector, relations, and source_version.

        Returns:
            Number of entities that were updated.
        """
        updated = 0
        for entity, dense, sparse, relations, version in entities_with_vectors:
            if self.upsert_entity(entity, dense, sparse, relations, version):
                updated += 1
        return updated

    def close(self) -> None:
        """Close the Qdrant client."""
        self.client.close()
