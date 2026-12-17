---
kind: map
target: legal-rag-ontology
status: draft
sources:
  - id: src-1
    kind: code
    ref: "repository @ 211439a, src/legal_rag/"
  - id: src-2
    kind: document
    ref: "Plans.md, 2026-12-12"
  - id: src-3
    kind: document
    ref: "spec.md, 2026-12-12"
last_verified: 2026-12-17
sensitivity: restricted
---

# Map: legal-rag-ontology

Raw map traced from the anchors below, for the reviewer to correct before pages are written.
A folder listing is not evidence that something was seen.

## Anchors

| Anchor | Kind | Identifier | Why it is an anchor |
|---|---|---|---|
| `python -m legal_rag ingest` | CLI | `src/legal_rag/cli.py:run_ingest` | User entry point for ontology ingestion |
| `python -m legal_rag query` | CLI | `src/legal_rag/cli.py:run_query` | User entry point for querying the ontology |

## Main flow

### Ingestion flow (from `ingest` anchor)

1. `cli.py:run_ingest` - Parse CLI arguments, orchestrate ingestion pipeline
2. `owl_validation.py:validate_ontology` - Validate ontology structure with HermiT reasoner
3. `owl_parser.py:parse_ontology` - Parse OWL/RDF file into entities and edges
4. `shacl_validation.py:validate_entities_with_shacl` - Validate extracted entities against SHACL shapes
5. `neo4j_adapter.py:Neo4jAdapter.upsert_entities` - Upsert entities to Neo4j
6. `neo4j_adapter.py:Neo4jAdapter.upsert_edges` - Upsert edges to Neo4j
7. `qdrant_adapter.py:QdrantAdapter.upsert_entity` - Upsert entities to Qdrant (placeholder - embedding not implemented)

### Query flow (from `query` anchor)

1. `cli.py:run_query` - Parse CLI arguments, orchestrate query pipeline
2. `hybrid_retriever.py:HybridRetriever.retrieve` - Hybrid search (dense + sparse) in Qdrant
3. `graph_expander.py:Neo4jGraphExpander.expand` - Graph expansion in Neo4j (2-hop traversal)
4. `context_assembly.py:assemble_context` - Assemble final context per spec §6
5. `z3_adapter.py:Z3Adapter` - Optional Z3 validation (Layer 2, placeholder)

## Components

Coverage is `reached`, `seen-but-not-reached`, or `unreadable`. A `seen-but-not-reached` row
is a name found while tracing from an anchor. It has no behavior prose. `unreadable` is a gap,
not a guess. The Source cell cites a source `id` from the front matter.

| Component | Coverage | How assigned | Resources | Evidence | Source |
|---|---|---|---|---|---|
| CLI (ingest) | reached | traced from anchor | `src/legal_rag/cli.py` | Function `run_ingest` calls validation, parsing, and upsert functions | src-1 |
| CLI (query) | reached | traced from anchor | `src/legal_rag/cli.py` | Function `run_query` calls retriever, expander, and context assembly | src-1 |
| OWL validation | reached | traced from ingest | `src/legal_rag/infrastructure/owl_validation.py` | Function `validate_ontology` uses HermiT reasoner via owlready2 | src-1 |
| OWL parser | reached | traced from ingest | `src/legal_rag/infrastructure/owl_parser.py` | Function `parse_ontology` uses rdflib to extract entities and edges | src-1 |
| SHACL validation | reached | traced from ingest | `src/legal_rag/infrastructure/shacl_validation.py` | Function `validate_entities_with_shacl` uses pyshacl | src-1 |
| Neo4j adapter | reached | traced from ingest | `src/legal_rag/infrastructure/neo4j_adapter.py` | Class `Neo4jAdapter` with upsert methods using MERGE | src-1 |
| Qdrant adapter | reached | traced from ingest | `src/legal_rag/infrastructure/qdrant_adapter.py` | Class `QdrantAdapter` with content hash for idempotency | src-1 |
| Hybrid retriever | reached | traced from query | `src/legal_rag/infrastructure/hybrid_retriever.py` | Class `HybridRetriever` combining dense and sparse search | src-1 |
| Graph expander | reached | traced from query | `src/legal_rag/infrastructure/graph_expander.py` | Class `Neo4jGraphExpander` with N-hop traversal | src-1 |
| Context assembly | reached | traced from query | `src/legal_rag/infrastructure/context_assembly.py` | Function `assemble_context` per spec §6 | src-1 |
| Z3 adapter | reached | traced from query | `src/legal_rag/infrastructure/z3_adapter.py` | Class `Z3Adapter` for logical validation (Layer 2) | src-1 |
| Entity serializer | seen-but-not-reached | found in code | `src/legal_rag/application/entity_serializer.py` | Function `serialize_entity` for embedding preparation | src-1 |
| Evaluation runner | seen-but-not-reached | found in code | `src/legal_rag/infrastructure/evaluation.py` | Function `run_evaluation` with recall@k and coverage metrics | src-1 |
| Domain entities | seen-but-not-reached | found in code | `src/legal_rag/domain/entities.py` | Dataclasses `OntologyEntity`, `Edge`, `Text` | src-1 |
| Configuration | seen-but-not-reached | found in code | `src/legal_rag/config.py` | Dataclass `Settings` with environment variables | src-1 |

## Questions for the reviewer

- Is the entity serializer used in the ingestion pipeline, or is it dead code? (seen-but-not-reached)
- Should the evaluation runner be traced as an anchor? (seen-but-not-reached)
- Are there any other entry points I missed?

## Unknowns

- Embedding generation is not implemented (Qdrant upsert is a placeholder)
- Z3 validation is a placeholder (not integrated with actual query results)
- No platform file exists for Python repository (noted in framework-feedback.md)
- **Conflicts:** None observed
