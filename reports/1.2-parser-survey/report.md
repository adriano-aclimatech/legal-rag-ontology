# Task 1.2 spike report: OWL parser capability survey

Scope: how to turn an OWL ontology exported from Protégé into nodes and edges, proved on small
synthetic fixtures. **No real ontology was used or is referenced.** Every fixture uses invented
names under `http://example.org/`.

Reproduce from the repository root:

```bash
uv run --with rdflib python reports/1.2-parser-survey/survey.py
```

Raw output: `survey.out`. The script is throwaway spike code, excluded from lint and typing. The
fixtures are kept: Task 2.1 writes its tests against them.

## (a) Fixtures, one group of constructs each

All under `tests/fixtures/ontology/`. Each covers part of the construct list in spec §3.

| Fixture | Constructs |
|---|---|
| `basics.ttl` | classes, a class with two parents, object, datatype and annotation properties, a functional property, `subPropertyOf`, `inverseOf`, domain, range, individuals with object and datatype assertions |
| `restrictions.ttl` | `someValuesFrom`, `allValuesFrom`, `hasValue`, `minQualifiedCardinality` with `onClass`, `maxCardinality`, `cardinality` |
| `class_expressions.ttl` | restriction on an inverse property, union and intersection fillers, a restriction nested in a union, `subClassOf` a union, `equivalentClass` to an intersection |
| `annotations.ttl` | labels in three languages, a label without a language tag, `skos:prefLabel`, `skos:altLabel`, `rdfs:comment`, `skos:definition`, a custom annotation property, a class with no label, opaque IRIs with and without label, `owl:deprecated`, punning, two entities whose labels differ only in case |
| `imports_and_inferred.ttl` | unresolved `owl:imports`, a parent defined only in the missing import, a materialised (inferable) `subClassOf` |
| `rdfxml.owl` | RDF/XML serialisation, the Protégé default |

rdflib parses all six files, both Turtle and RDF/XML, with no special handling.

## (b) Flattening strategies

Each strategy adds to the one before it. "Base" edges are present in all of them: named
`subClassOf`, named `equivalentClass`, `rdf:type` of individuals, object-property assertions,
`subPropertyOf`, `inverseOf`, domain and range.

| Strategy | Adds | Edges over all fixtures | What it still loses |
|---|---|---|---|
| A | base only | 19 | every relation stated as a restriction |
| B | restrictions with a named filler (`some`, `all`, `hasValue`) | 23 | union and intersection fillers, inverse-property restrictions, qualified cardinalities |
| C | named members of union and intersection fillers | 27 | inverse-property restrictions, qualified cardinalities |
| D | inverse-property restrictions (reversed), qualified cardinality with `onClass` | 29 | only what cannot be an edge (below) |

Never an edge, under any strategy:

- **Unqualified cardinality** (`maxCardinality 1` on a property). This is a constraint with no
  target class, so it is stored as an attribute of the class node.
- **`subClassOf` a union** (`C ⊑ A ⊔ ∃p.B`). This is a disjunction, so an edge to any one member
  would be false. The restriction nested inside it is skipped with it.
- **`equivalentClass` to a union.** Same reason.
- **Datatype range** (`range xsd:date`). The target is a datatype, not a node, so it is stored as
  an attribute of the property.

**Recommendation: strategy D**, with the edge kind always recorded. The fixtures show B and C miss
inverse-property restrictions and qualified cardinalities entirely, and those are ordinary in
hand-built ontologies.

## (c) Inverse properties, unions and intersections

These are the soundness rules. A parser that ignores them produces edges that state something the
ontology does not.

| Construct | Edge emitted | Why it is sound |
|---|---|---|
| `C ⊑ ∃inverse(p).F` | `F -p-> C`, kind `inverse_some` | some F has `p` to C. The fixture output shows the reversal |
| `C ⊑ ∀p.(A ⊓ B)` | `C -p-> A` and `C -p-> B`, kind `all`, group `intersection` | all fillers are A and B |
| `C ⊑ ∃p.(A ⊓ B)` | the same with kind `some` | true for each member, but it no longer says one object is both |
| `C ⊑ ∃p.(A ⊔ B)` | `C -p-> A` and `C -p-> B`, kind `some`, group `union` | **only with the group recorded**: it means "A or B", not "an A and a B" |
| `C ⊑ ∀p.(A ⊔ B)` | the same with group `union` | the same caution |
| `C ≡ A ⊓ B` | `C subClassOf A`, `C subClassOf B` | follows from the equivalence. The survey first labelled these `equivalent_class`, which was wrong |
| `C ⊑ A ⊔ X` | none | a disjunction |

So every restriction edge must carry its kind (`some`, `all`, `has_value`,
`qualified_cardinality`) and, when it came from a filler expression, the group (`union` or
`intersection`). A consumer that reads only "C relates to A" will misread union edges.

The survey script does not implement the group flag. It labels every filler-member edge
`some_member` or `all_member` in (b), whatever the group. The kind plus group model in this table
is a requirement for Task 2.1, argued here and not yet demonstrated in code.

## (d) Asserted vs. inferred content (OD-2)

A file can contain inferences materialised by a reasoner. The fixture's inferable
`SignedAgreement ⊑ Agreement` edge is indistinguishable from an asserted one, and the survey can
only flag it as implied by another path. Recommendation for OD-2: **ingest what the file contains,
run no reasoner, and keep implied `subClassOf` edges.** They are true, and graph traversal does not
need them removed. Reasoning is a separate decision if retrieval quality later calls for it.

Related findings for the parser:

- **Unresolved `owl:imports`** is not an error. A `subClassOf` target defined only in the missing
  import is still a valid node, created as a stub with no label. Ingestion reports the count.
- **Punning** (an IRI that is both class and individual) must give one node with both kinds, not
  two nodes and not a failure.
- **Labels:** keep every label with its language. Labels that differ only in case or are equal
  map to different entities, so the URI is the only identity (OD-6 decides how retrieval shows
  them). An entity with no label is kept, and its local name is used only for display.
- **Deprecated entities** are kept with a flag. Whether to exclude them is OD-6.

## (e) Draft model and payload

The final code is written test-first in Task 2.1. This is the shape the survey supports.

```python
@dataclass(frozen=True)
class Text:
    value: str
    language: str | None

@dataclass(frozen=True)
class OntologyEntity:
    uri: str
    kinds: frozenset[Literal["class", "individual", "object_property",
                             "datatype_property", "annotation_property"]]  # several when punned
    labels: tuple[Text, ...]
    alt_labels: tuple[Text, ...]
    descriptions: dict[str, tuple[Text, ...]]  # predicate URI -> texts (comment, definition, custom)
    is_deprecated: bool
    is_stub: bool                              # referenced but not declared (e.g. missing import)
    constraints: tuple[tuple[str, str, int], ...]  # (property, cardinality kind, number)

@dataclass(frozen=True)
class Edge:
    source: str
    predicate: str          # property URI, or rdfs:subClassOf / rdf:type / ...
    kind: Literal["sub_class_of", "type", "assertion", "sub_property_of", "inverse_of",
                  "domain", "range", "some", "all", "has_value", "inverse_some",
                  "inverse_all", "qualified_cardinality"]
    target: str
    group: Literal["union", "intersection"] | None = None
    cardinality: tuple[str, int] | None = None
```

Payload consequences for spec §6:
- `relations[]` items need `kind` (already present) plus `group`.
- `entity_type` becomes a list, because of punning.
- `deprecated` and `stub` flags are added.

Task 1.5 updates spec §6.

## Decisions and follow-ups

- OD-2: ingest file content as-is, with no reasoner (above). Closes in Task 1.5.
- OD-6: deprecated entities and shared labels. Closes in Task 1.5.
- Task 2.1 must cover every row of the tables in (b) and (c) with a test on these fixtures.
- Datatype `pattern` facets and other datatype restrictions are not covered. They carry no relation
  between concepts, so Task 2.1 skips them and counts them in the ingestion report.
