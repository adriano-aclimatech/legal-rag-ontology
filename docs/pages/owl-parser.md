---
kind: explanation
target: OWL parser
platform_ref: python-repository
status: draft
sources:
  - id: src-1
    kind: code
    ref: "repository @ cd48343, src/legal_rag/infrastructure/owl_parser.py"
  - id: src-2
    kind: document
    ref: "reports/1.2-parser-survey/report.md, 2026-12-12"
last_verified: 2026-12-17
sensitivity: normal
---

# OWL Parser

## What it does

Parses OWL/RDF ontology files into domain entities and edges using rdflib, following strategy D from the parser capability survey [extracted] (src-2). Handles named classes, individuals, properties, class hierarchies, restrictions (existential, universal, hasValue, cardinality), inverse property restrictions, union and intersection fillers, blank nodes, RDF lists, multiple labels and languages, deprecated entities, punning, and unresolved owl:imports [extracted] (src-1).

## Interactions

| From | Relation | To | Evidence | Source |
|---|---|---|---|---|
| CLI (ingest) | calls | OWL parser | `cli.py:run_ingest` calls `parse_ontology` | src-1 |
| OWL parser | uses | rdflib | `owl_parser.py` imports `Graph` from rdflib | src-1 |
| OWL parser | produces | OntologyEntity | Returns `list[OntologyEntity]` | src-1 |
| OWL parser | produces | Edge | Returns `list[Edge]` | src-1 |
| OWL parser | extracts | labels | Extracts `rdfs:label` and `skos:altLabel` with language tags | src-1 |
| OWL parser | extracts | descriptions | Extracts `rdfs:comment`, `skos:definition`, `skos:note`, `skos:scopeNote` | src-1 |
| OWL parser | extracts | restrictions | Extracts `owl:someValuesFrom`, `owl:allValuesFrom`, `owl:hasValue`, qualified cardinality | src-1 |
| OWL parser | handles | punning | Entities can have multiple kinds (class + individual) | src-1 |
| OWL parser | handles | stubs | Referenced but undeclared entities marked with `is_stub=True` | src-1 |

## Diagram

```mermaid
flowchart LR
  CLI[CLI ingest] -->|calls| Parser[OWL parser]
  Parser -->|uses| RDFLib[rdflib]
  Parser -->|produces| Entities[OntologyEntity list]
  Parser -->|produces| Edges[Edge list]
  RDFLib -->|parses| OWLFile[OWL/RDF file]
```

## Steps

1. CLI calls `parse_ontology(ontology_path)` with path to OWL/RDF file
2. Parser auto-detects format from file extension (Turtle, RDF/XML, N3, NTriples)
3. Parser loads file into rdflib Graph
4. Parser extracts all entity URIs (classes, individuals, properties)
5. For each entity, parser builds `OntologyEntity` with:
   - URI and kinds (can be multiple for punning)
   - Labels with language tags
   - Alternative labels
   - Descriptions keyed by predicate URI
   - Deprecated flag
   - Stub flag (if referenced but not declared)
   - Cardinality constraints
6. Parser extracts all edges using strategy D:
   - Base edges: subClassOf, equivalentClass, type, assertions, subPropertyOf, inverseOf, domain, range
   - Restriction edges: someValuesFrom, allValuesFrom, hasValue, qualified cardinality
   - Inverse property restrictions (reversed edges)
   - Union and intersection fillers with group tracking
7. Parser returns `(entities, edges)` tuple

## Unknowns

- Performance on very large ontologies (>100k triples) not tested [inferred]
- Memory usage not profiled [inferred]
- Error handling for malformed OWL files not fully specified [inferred]
