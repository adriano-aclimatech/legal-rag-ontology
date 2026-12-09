# Architecture

## Context

A batch ingestion pipeline plus a query function. No server, no UI. A layered structure with ports
and adapters keeps the rules testable without Neo4j, Qdrant or an embedding service, and lets those
be swapped (see `spec.md` D6).

## Layers

```text
infrastructure  →  application  →  domain
```

- **domain** (`src/legal_rag/domain/`): entities, edges, query result types and pure rules. No I/O,
  no third-party libraries beyond the standard library.
- **application** (`src/legal_rag/application/`): use cases (ingest, retrieve) and **ports**
  (`typing.Protocol` interfaces: ontology reader, graph store, vector store, embedder). Knows only
  `domain`. Tested with in-memory fakes.
- **infrastructure** (`src/legal_rag/infrastructure/`): adapters implementing the ports: rdflib
  parser, Neo4j, Qdrant, embedding models. The only place that imports `rdflib`, `neo4j`,
  `qdrant_client` or embedding libraries.
- **entry points** (`src/legal_rag/cli.py`, `__main__.py`, `composition.py`): parse arguments and
  wire adapters to ports. No business rules.

## Dependency rule

1. `domain` imports nothing from the project.
2. `application` imports only `domain`. Never `infrastructure`.
3. `infrastructure` may import `application` (to implement ports) and `domain`.
4. Entry points may import any layer.
5. No lower layer imports a higher one.
6. Third-party I/O libraries are imported only in `infrastructure`.

`tests/test_architecture.py` (Task 1.0) enforces this by scanning imports, and fails on violation.
A violation is also a reason for the reviewer to reject.

## Adding code

- Rule without I/O: `domain`, with a test beside it in `tests/`.
- Orchestration: `application`, using ports only.
- New external capability: declare a port in `application/ports.py`, implement it in
  `infrastructure/<name>/`, wire it in `composition.py`.

## Changing this document

Change it only together with an ADR in `docs/decisions/` recording why.
