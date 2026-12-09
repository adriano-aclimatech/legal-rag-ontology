# Legal Ontology RAG — Spec

Status: draft v3 · Precedence: this file > Plans.md

---

## 1. Purpose

A retrieval layer that stores a legal ontology maintained in Protégé (an `.owl` or `.ttl`
export) in queryable databases and returns **structured context** to guide LLM calls or
external systems.

The system **does not generate answers**. Given a query, it returns entities, relations and
source references from the ontology. The consumer (an LLM, a pipeline, another system) decides
what to do with the context.

**Why:** LLMs doing legal work invent premises that make no sense. Retrieved ontological
context (concepts, conditions, requirements, consequences and how they relate) constrains what
the LLM treats as valid.

**Consumers:** any system that needs ontological legal context. No specific consumer is known
to this repository, and none should be referenced in it.

---

## 2. Flows

Ingestion (offline, repeatable):
```
ontology file (Protégé export, source of truth) → parser → Neo4j (graph) + Qdrant (dense + sparse)
```

Query:
```
query → Qdrant hybrid search → Neo4j graph expansion → [optional rerank] →
structured context (JSON)
```

---

## 3. Input assumptions

The system ingests any OWL/RDF ontology exported from Protégé (RDF/XML or Turtle). **No particular
ontology is part of this contract.** Nothing in this repository may depend on the content,
vocabulary, namespaces, foundational framework, size or quality of a specific ontology; those differ
between users and change over time. A real ontology is used only locally by its owner for manual
runs. It is never committed and never quoted in code, tests, specs, reports or docs.

Ingestion must handle these OWL constructs, which any real export can contain. Tests prove each one
on small hand-written fixtures:

- named classes, individuals, object, datatype and annotation properties, and class hierarchies
- class restrictions (existential, universal, `hasValue`, cardinality, qualified cardinality) that
  carry relations between concepts and must become graph edges
- restrictions on an inverse property expression, and unions and intersections as fillers
- blank nodes and RDF lists
- several labels per entity, several languages, entities with no label or definition, opaque IRIs
- deprecated entities, entities used as both class and individual (punning), labels shared by
  several entities
- unresolved `owl:imports`, and files that may or may not contain inferred axioms

---

## 4. Architecture Decisions

### D1 — Vector store: Qdrant (self-hosted)
Native hybrid search (dense + sparse/BM25). Exact terms (article numbers, defined terms) matter
in the legal domain, and data stays local.

### D2 — Parser: rdflib (Python)
Canonical RDF/OWL parser. Converts Protégé entities into embeddable documents and into
graph nodes and edges. Must flatten class restrictions into edges.

### D3 — Graph: Neo4j from phase 1 (CLOSED)
Required for multi-hop traversal (requirements, conditions, consequences), which Qdrant payloads
cannot represent. Import via neosemantics (n10s) or generated Cypher; decided in OD-3.

### D4 — Embeddings: to be decided (OD-1)
Candidates: multilingual-e5-large, maritalk-embedding, text-embedding-3-large. Chosen by a
spike over terms supplied by the owner (kept out of git).

### D5 — Reranker: optional
Added only if evaluation (Task 3.0) shows a gain over hybrid search plus graph expansion.

### D6 — Code structure: layered with ports and adapters
`domain` (pure rules and types) ← `application` (use cases, ports) ← `infrastructure`
(rdflib, Neo4j, Qdrant, embedding adapters). Dependencies point inward only, enforced by an
automated test. Details in `guides/architecture.md` (Task 0.2).

---

## 5. Product Rules

1. **No generation.** The system only retrieves. No generative LLM calls.
2. **Every returned item is traceable.** Each entity carries its URI and the source version.
3. **The ontology file is the source of truth.** Neo4j and Qdrant are derived and rebuildable.
4. **Idempotent ingestion.** Re-ingesting the same file duplicates nothing; only what changed
   (content hash per URI) is reprocessed.
5. **Data stays local.** No ontology data leaves the machine unless the chosen embedding model is
   remote (an explicit decision in OD-1).
6. **No assumed categories.** The payload uses the types and hierarchies the ontology actually
   contains (found in Task 1.2), not a fixed framework chosen beforehand.
7. **Restrictions are edges.** Existential and universal class restrictions become graph edges,
   keeping the restriction kind. A graph without them is considered broken.

---

## 6. Data Contracts

### Qdrant payload (per entity)
```json
{
  "uri": "https://example.org/onto#SomeClass",
  "label": "...",
  "definition": "...",
  "entity_type": "class | individual | object_property | datatype_property",
  "types": ["rdf:type URIs"],
  "parents": ["rdfs:subClassOf URIs"],
  "relations": [{"predicate": "uri", "kind": "some | all | assertion", "target": "uri"}],
  "source_version": "ontology IRI + file content hash (final choice in Task 1.5)",
  "content_hash": "sha256",
  "neo4j_ref": "node key (the URI)"
}
```
Final fields are set after Task 1.2.

### Query output (main contract)
```json
{
  "query": "...",
  "entities": [
    {
      "uri": "...", "label": "...", "definition": "...",
      "entity_type": "class",
      "score": 0.83,
      "origin": "hybrid | graph_expansion",
      "source_version": "..."
    }
  ],
  "relations": [
    {"source": "uri", "predicate": "uri", "kind": "some", "target": "uri", "hops": 1}
  ]
}
```

---

## 7. Development and Documentation

- Development process, coding standards and architecture rules live in `guides/` and
  `CONTRIBUTING.md`, adapted from the hackaton guidance (Task 0.2).
- Documentation of the system itself is a [nabu](https://github.com/acardosolima/nabu) instance
  in `docs/`, with nabu as a submodule pinned to a release tag. This project doubles as a test
  case for nabu on a Python repository; gaps go to `docs/framework-feedback.md`.
- nabu is a documentation tool only. It plays no role at runtime.

---

## 8. Non-Goals (v1)

- Answer generation by an LLM
- HTTP API, UI or chat. Validation uses existing tools (Neo4j Browser, cypher-shell, the Qdrant
  dashboard, DBeaver, etc.) and the project CLI.
- LLM entity extraction, review queue, TTL patch generation (ontology curation happens outside
  this project, in Protégé)
- Ingestion or chunking of legal documents (the corpus is the ontology)
- Integration with any specific external system
- Multi-tenant, fine-tuning

---

## 9. Open Decisions

| ID | Decision | Closes in |
|----|----------|-----------|
| OD-1 | PT-BR embedding model | Task 1.5 |
| OD-2 | Inferred vs. asserted triples (ingest asserted only, or both?) | Task 1.5, after spike 1.2 |
| OD-3 | Neo4j import: n10s vs. generated Cypher | Task 1.5, after spike 1.4 |
| OD-4 | Is a reranker needed? | Task 3.3 (driven by evaluation) |
| OD-6 | Deprecated entities and entities with shared labels: exclude, flag, or filter at query time | Task 1.5 |

Closed: OD-5. The ontology file is not tracked in this repository; its path comes from env.
