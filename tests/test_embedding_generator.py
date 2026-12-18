"""Tests for embedding generation."""

import pytest

from legal_rag.domain.entities import OntologyEntity, Text
from legal_rag.infrastructure.embedding_generator import EmbeddingGenerator


@pytest.fixture
def sample_entity() -> OntologyEntity:
    """Create a sample ontology entity for testing."""
    return OntologyEntity(
        uri="http://example.org/Person",
        kinds=frozenset({"class"}),
        labels=(Text(value="Person", language="en"),),
        alt_labels=(),
        descriptions={
            "http://www.w3.org/2000/01/rdf-schema#comment": (
                Text(value="A human being", language="en"),
            )
        },
        is_deprecated=False,
        is_stub=False,
        constraints=(),
    )


@pytest.fixture
def embedding_generator() -> EmbeddingGenerator:
    """Create an embedding generator instance."""
    return EmbeddingGenerator()


def test_generate_dense_embedding(
    embedding_generator: EmbeddingGenerator, sample_entity: OntologyEntity
) -> None:
    """Test that dense embedding is generated with correct dimensions."""
    dense_vector = embedding_generator.generate_dense(sample_entity)

    assert isinstance(dense_vector, list)
    assert len(dense_vector) == 768  # legal-bertimbau-large-sts dimension
    assert all(isinstance(x, float) for x in dense_vector)


def test_generate_sparse_embedding(
    embedding_generator: EmbeddingGenerator, sample_entity: OntologyEntity
) -> None:
    """Test that sparse embedding is generated."""
    sparse_vector = embedding_generator.generate_sparse(sample_entity)

    assert isinstance(sparse_vector, dict)
    assert len(sparse_vector) > 0
    assert all(isinstance(k, int) for k in sparse_vector)
    assert all(isinstance(v, float) for v in sparse_vector.values())


def test_generate_embeddings_batch(
    embedding_generator: EmbeddingGenerator, sample_entity: OntologyEntity
) -> None:
    """Test batch embedding generation."""
    entities = [sample_entity, sample_entity]
    dense_vectors, sparse_vectors = embedding_generator.generate_batch(entities)

    assert len(dense_vectors) == 2
    assert len(sparse_vectors) == 2
    assert all(len(v) == 768 for v in dense_vectors)
    assert all(len(v) > 0 for v in sparse_vectors)


def test_embedding_caching(
    embedding_generator: EmbeddingGenerator, sample_entity: OntologyEntity
) -> None:
    """Test that embeddings are cached."""
    # Generate twice
    dense1 = embedding_generator.generate_dense(sample_entity)
    dense2 = embedding_generator.generate_dense(sample_entity)

    # Should be the same object (cached)
    assert dense1 is dense2


def test_different_entities_different_embeddings(embedding_generator: EmbeddingGenerator) -> None:
    """Test that different entities produce different embeddings."""
    entity1 = OntologyEntity(
        uri="http://example.org/Person",
        kinds=frozenset({"class"}),
        labels=(Text(value="Person", language="en"),),
        alt_labels=(),
        descriptions={},
        is_deprecated=False,
        is_stub=False,
        constraints=(),
    )

    entity2 = OntologyEntity(
        uri="http://example.org/Organization",
        kinds=frozenset({"class"}),
        labels=(Text(value="Organization", language="en"),),
        alt_labels=(),
        descriptions={},
        is_deprecated=False,
        is_stub=False,
        constraints=(),
    )

    dense1 = embedding_generator.generate_dense(entity1)
    dense2 = embedding_generator.generate_dense(entity2)

    # Should be different
    assert dense1 != dense2
