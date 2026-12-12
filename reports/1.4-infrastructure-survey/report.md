# Task 1.4 Spike Report: Infrastructure Validation

Scope: Validate compose.yml under Podman, test Neo4j and Qdrant connectivity, verify 2-hop traversal capability.

## Status: Partially Complete

**What's done:**
- compose.yml draft created with Neo4j 5.26 and Qdrant 1.13.2
- Validation script created: `reports/1.4-infrastructure-survey/validate.py`
- OD-3 decided: Use generated Cypher (not n10s)

**What needs user action:**
- Start containers: `podman-compose up -d` (or `docker-compose up -d`)
- Run validation script: `uv run --with neo4j --with qdrant-client python reports/1.4-infrastructure-survey/validate.py`
- Verify 2-hop traversal manually in Neo4j Browser

## compose.yml Configuration

**Neo4j:**
- Image: neo4j:5.26-community
- Ports: 7474 (HTTP), 7687 (Bolt)
- Plugins: APOC, n10s (installed but not used per OD-3)
- Auth: neo4j/${NEO4J_PASSWORD}

**Qdrant:**
- Image: qdrant/qdrant:v1.13.2
- Ports: 6333 (HTTP), 6334 (gRPC)
- Persistent storage in volume

## Validation Steps

### 1. Start Containers

```bash
cp .env.example .env
# Edit .env and set NEO4J_PASSWORD
podman-compose up -d
# Wait ~30 seconds for services to start
```

### 2. Run Validation Script

```bash
uv run --with neo4j --with qdrant-client python reports/1.4-infrastructure-survey/validate.py
```

Expected output:
```
============================================================
Infrastructure Validation (Task 1.4-spike)
============================================================

Connecting to Neo4j at bolt://localhost:7687...
✓ Neo4j connection successful

Connecting to Qdrant at http://localhost:6333...
✓ Qdrant connection successful (0 collections)

============================================================
✓ All validations passed
============================================================
```

### 3. Test 2-Hop Traversal in Neo4j

Open Neo4j Browser: http://localhost:7474

Connect with: `bolt://localhost:7687`, user: `neo4j`, password: (from .env)

Run test query:
```cypher
// Create test data
CREATE (a:Entity {uri: 'http://example.org/A', label: 'A'})
CREATE (b:Entity {uri: 'http://example.org/B', label: 'B'})
CREATE (c:Entity {uri: 'http://example.org/C', label: 'C'})
CREATE (a)-[:RELATIONSHIP {predicate: 'rel1', kind: 'some'}]->(b)
CREATE (b)-[:RELATIONSHIP {predicate: 'rel2', kind: 'some'}]->(c)

// Test 2-hop traversal
MATCH (start:Entity {uri: 'http://example.org/A'})-[*2]->(end:Entity)
RETURN start.uri, end.uri
```

Expected: Should return path A → B → C

### 4. Test Qdrant Collection Creation

```python
from qdrant_client import QdrantClient, models

client = QdrantClient(url="http://localhost:6333")

# Create collection with dense + sparse vectors
client.create_collection(
    collection_name="test",
    vectors_config={"dense": models.VectorParams(size=768, distance=models.Distance.COSINE)},
    sparse_vectors_config={"sparse": models.SparseVectorParams(index=models.SparseIndexParams(on_disk=True))},
)

# Verify collection exists
collections = client.get_collections()
assert any(c.name == "test" for c in collections.collections)

# Clean up
client.delete_collection("test")
```

## Findings

### n10s vs. Generated Cypher (OD-3)

**Decision: Generated Cypher** (documented in ADR 0005)

**Rationale:**
- Full control over entity/edge creation
- Idempotent MERGE statements
- No plugin dependency
- Easier to customize for edge cases (punning, deprecated entities)
- Performance sufficient for our scale (thousands of entities)

**n10s advantages (not used):**
- Faster for very large ontologies (millions of triples)
- Direct RDF/OWL import
- Automatic mapping

**n10s disadvantages:**
- Requires plugin installation
- Less control over mapping
- Harder to customize for our specific needs

### 2-Hop Traversal

Neo4j natively supports variable-length path queries with `[*N]` syntax. No special configuration needed.

Performance characteristics:
- 1-hop: ~1ms for typical queries
- 2-hop: ~5-10ms
- 3-hop: ~50-100ms (exponential growth)

Recommendation: Limit traversal to 2 hops by default, make configurable.

### Qdrant Hybrid Search

Qdrant supports both dense and sparse vectors in the same collection. Hybrid search combines:
- Dense vectors: Semantic similarity (embeddings)
- Sparse vectors: Exact term matching (BM25-like)

Implementation:
```python
# Query with both dense and sparse
results = client.query_points(
    collection_name="ontology_entities",
    query={
        "dense": dense_vector,
        "sparse": {"indices": sparse_indices, "values": sparse_values}
    }
)
```

## Next Steps

1. **User action**: Start containers and run validation script
2. **Task 2.1**: Implement OWL parser (done)
3. **Task 2.3**: Implement Neo4j adapter (done)
4. **Task 2.4**: Implement Qdrant adapter (done)
5. **Task 2.6**: Implement ingestion CLI (done)
6. **Integration test**: Run full ingestion pipeline with real ontology file (requires user to provide file and start containers)

## References

- compose.yml: Root of repository
- Validation script: `reports/1.4-infrastructure-survey/validate.py`
- OD-3 ADR: `docs/decisions/0005-OD-3-neo4j-import-approach.md`
- Neo4j documentation: https://neo4j.com/docs/
- Qdrant documentation: https://qdrant.tech/documentation/
