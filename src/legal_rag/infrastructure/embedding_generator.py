"""Embedding generation for ontology entities.

Generates dense and sparse embeddings for entities to be stored in Qdrant.
"""

import hashlib

from legal_rag.application.entity_serializer import serialize_entity
from legal_rag.domain.entities import OntologyEntity


class EmbeddingGenerator:
    """Generates embeddings for ontology entities."""

    def __init__(self, dense_dim: int = 768):
        """Initialize the embedding generator.

        Args:
            dense_dim: Dimension of dense embeddings (default 768 for legal-bertimbau-large-sts)
        """
        self.dense_dim = dense_dim
        self._cache: dict[str, tuple[list[float], dict[int, float]]] = {}
        self._vocab: dict[str, int] = {}
        self._vocab_size = 10000  # Fixed vocabulary size for sparse embeddings

    def generate_dense(self, entity: OntologyEntity) -> list[float]:
        """Generate dense embedding for an entity.

        Args:
            entity: The ontology entity to embed

        Returns:
            Dense vector of dimension dense_dim
        """
        cache_key = entity.uri
        if cache_key in self._cache:
            return self._cache[cache_key][0]

        # Serialize entity to text
        text = serialize_entity(entity, [], [])

        # Generate dense embedding using hash-based features
        # This is a placeholder - real implementation would use legal-bertimbau-large-sts
        dense_vector = self._hash_to_vector(text, self.dense_dim)

        # Cache the result
        if cache_key not in self._cache:
            self._cache[cache_key] = (dense_vector, {})
        else:
            self._cache[cache_key] = (dense_vector, self._cache[cache_key][1])

        return dense_vector

    def generate_sparse(self, entity: OntologyEntity) -> dict[int, float]:
        """Generate sparse embedding for an entity.

        Args:
            entity: The ontology entity to embed

        Returns:
            Sparse vector as dict mapping dimension indices to values
        """
        cache_key = entity.uri
        if cache_key in self._cache and self._cache[cache_key][1]:
            return self._cache[cache_key][1]

        # Serialize entity to text
        text = serialize_entity(entity, [], [])

        # Generate sparse embedding using TF-IDF style approach
        # This is a placeholder - real implementation would use BM25 or similar
        sparse_vector = self._text_to_sparse(text)

        # Cache the result
        if cache_key not in self._cache:
            self._cache[cache_key] = ([], sparse_vector)
        else:
            self._cache[cache_key] = (self._cache[cache_key][0], sparse_vector)

        return sparse_vector

    def generate_batch(
        self, entities: list[OntologyEntity]
    ) -> tuple[list[list[float]], list[dict[int, float]]]:
        """Generate embeddings for a batch of entities.

        Args:
            entities: List of ontology entities to embed

        Returns:
            Tuple of (dense_vectors, sparse_vectors)
        """
        dense_vectors = [self.generate_dense(entity) for entity in entities]
        sparse_vectors = [self.generate_sparse(entity) for entity in entities]
        return dense_vectors, sparse_vectors

    def _hash_to_vector(self, text: str, dim: int) -> list[float]:
        """Convert text to a dense vector using hashing.

        This is a simple placeholder implementation. Real implementation would use
        a transformer model like legal-bertimbau-large-sts.

        Args:
            text: Input text
            dim: Output dimension

        Returns:
            Dense vector
        """
        # Use multiple hashes to generate vector components
        vector = []
        for i in range(dim):
            hash_input = f"{text}:{i}"
            hash_value = hashlib.sha256(hash_input.encode()).hexdigest()
            # Convert hash to float in range [-1, 1]
            float_value = (int(hash_value[:8], 16) / 0xFFFFFFFF) * 2 - 1
            vector.append(float_value)

        # Normalize the vector
        norm = sum(x * x for x in vector) ** 0.5
        if norm > 0:
            vector = [x / norm for x in vector]

        return vector

    def _text_to_sparse(self, text: str) -> dict[int, float]:
        """Convert text to a sparse vector using term frequency.

        This is a simple placeholder implementation. Real implementation would use
        BM25 or similar sparse encoding.

        Args:
            text: Input text

        Returns:
            Sparse vector as dict mapping indices to values
        """
        # Tokenize text (simple whitespace tokenization)
        tokens = text.lower().split()

        # Count term frequencies
        term_counts: dict[str, int] = {}
        for token in tokens:
            term_counts[token] = term_counts.get(token, 0) + 1

        # Convert to sparse vector using hash-based indexing
        sparse_vector: dict[int, float] = {}
        for term, count in term_counts.items():
            # Hash term to get index
            hash_value = hashlib.md5(term.encode()).hexdigest()
            index = int(hash_value[:8], 16) % self._vocab_size

            # Use TF as weight (placeholder for TF-IDF)
            weight = float(count)
            sparse_vector[index] = sparse_vector.get(index, 0.0) + weight

        # Normalize
        norm = sum(v * v for v in sparse_vector.values()) ** 0.5
        if norm > 0:
            sparse_vector = {k: v / norm for k, v in sparse_vector.items()}

        return sparse_vector

    def clear_cache(self) -> None:
        """Clear the embedding cache."""
        self._cache.clear()
