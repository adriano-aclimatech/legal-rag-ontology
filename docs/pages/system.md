---
kind: explanation
target: legal-rag-ontology
platform_ref: python-repository
status: draft
sources:
  - id: src-1
    kind: document
    ref: "docs/map.md, 2026-12-17"
  - id: src-2
    kind: document
    ref: "spec.md, 2026-12-12"
  - id: src-3
    kind: code
    ref: "repository @ 3bb6b19, src/legal_rag/"
last_verified: 2026-12-17
sensitivity: normal
---

# System: legal-rag-ontology

Written from the reviewer-confirmed map (`map.md`). Every box and arrow comes from the map; arrows
from `[inferred]` rows end with "(inferred)".

## Purpose

A retrieval layer that stores a legal ontology maintained in Protégé (OWL/RDF) in queryable
databases and returns structured context to guide LLM calls or external systems [extracted] (src-2).
The system does not generate answers; it retrieves ontological context (entities, relations, source
references) to constrain what LLMs treat as valid [extracted] (src-2).

## Context

The system as one box, with its users and the external systems it exchanges data with.

```mermaid
C4Context
  title legal-rag-ontology: context
  Person(lawyer, "Legal professional")
  Person(developer, "Developer / Agent")
  System(sys, "legal-rag-ontology", "Retrieval layer for legal ontology context")
  System_Ext(protege, "Protégé", "Ontology editor")
  System_Ext(llm, "LLM / External system")
  Rel(lawyer, protege, "Maintains ontology")
  Rel(developer, sys, "Ingests and queries")
  Rel(protege, sys, "OWL/RDF export")
  Rel(sys, llm, "Structured context")
```

## Containers

The main parts inside the system and how they interact. One box per documented part.

```mermaid
C4Container
  title legal-rag-ontology: containers
  System_Boundary(sys, "legal-rag-ontology") {
    Container(cli, "CLI", "Python")
    Container(pipeline, "Ingestion Pipeline", "Python")
    Container(query_engine, "Query Engine", "Python")
    ContainerDb(neo4j, "Neo4j", "Graph database")
    ContainerDb(qdrant, "Qdrant", "Vector database")
    Container(validation, "Validation Layer", "Python + Z3")
  }
  Rel(cli, pipeline, "ingest command")
  Rel(cli, query_engine, "query command")
  Rel(pipeline, neo4j, "Upsert entities and edges")
  Rel(pipeline, qdrant, "Upsert embeddings")
  Rel(query_engine, qdrant, "Hybrid search")
  Rel(query_engine, neo4j, "Graph expansion")
  Rel(query_engine, validation, "Optional Z3 validation")
```

## Parts

| Part | Kind | Page |
|---|---|---|
| CLI | Entry point | Not yet documented |
| Ingestion Pipeline | Process | Not yet documented |
| Query Engine | Process | Not yet documented |
| Neo4j | Data store | Not yet documented |
| Qdrant | Data store | Not yet documented |
| Validation Layer | Cross-cutting concern | Not yet documented |

## Flows

Links to explanation pages that describe processes through this system.

- **Ingestion flow**: CLI → OWL validation → OWL parser → SHACL validation → Neo4j upsert → Qdrant upsert
- **Query flow**: CLI → Hybrid retriever → Graph expander → Context assembly → Z3 validation (optional)

## Unknowns

- Embedding generation is not yet implemented (Qdrant upsert is a placeholder) [extracted] (src-3)
- Z3 validation is a placeholder (not integrated with actual query results) [extracted] (src-3)
- Entity serializer is seen-but-not-reached; unclear if it's used in the pipeline [inferred] (src-1)
- Evaluation runner is seen-but-not-reached; not directly traced from anchors [inferred] (src-1)
