"""Task 1.2 survey: extract edges from the synthetic fixtures and compare flattening strategies.

Throwaway spike code (excluded from lint and typing). Run from the repository root:
    uv run --with rdflib python reports/1.2-parser-survey/survey.py
"""

import collections
from pathlib import Path

from rdflib import OWL, RDF, RDFS, BNode, Graph, Literal, URIRef
from rdflib.collection import Collection
from rdflib.namespace import SKOS

FIXTURES = Path(__file__).resolve().parents[2] / "tests" / "fixtures" / "ontology"

BASE = {
    "sub_class_of",
    "equivalent_class",
    "type",
    "assertion",
    "sub_property_of",
    "inverse_of",
    "domain",
    "range",
}
STRATEGIES = {
    "A taxonomy and property axioms only": BASE,
    "B + restrictions with a named filler": BASE | {"some", "all", "has_value"},
    "C + members of union/intersection fillers": BASE
    | {"some", "all", "has_value", "some_member", "all_member"},
    "D + inverse-property restrictions and qualified cardinality": BASE
    | {
        "some",
        "all",
        "has_value",
        "some_member",
        "all_member",
        "inverse_some",
        "inverse_all",
        "qualified_cardinality",
    },
}
CARDINALITY = (OWL.cardinality, OWL.minCardinality, OWL.maxCardinality)
QUALIFIED = (OWL.qualifiedCardinality, OWL.minQualifiedCardinality, OWL.maxQualifiedCardinality)


def local(term):
    return str(term).rsplit("#", 1)[-1].rsplit("/", 1)[-1]


def named_members(g, node):
    for q in (OWL.unionOf, OWL.intersectionOf):
        lst = g.value(node, q)
        if lst is not None:
            return [m for m in Collection(g, lst) if isinstance(m, URIRef)]
    return []


def extract(g):
    """Return (edges, notes). An edge is (source, predicate, kind, target, extra)."""
    edges, notes = [], collections.Counter()
    obj_props = set(g.subjects(RDF.type, OWL.ObjectProperty))
    for pred, kind in (
        (RDFS.subClassOf, "sub_class_of"),
        (OWL.equivalentClass, "equivalent_class"),
        (RDFS.subPropertyOf, "sub_property_of"),
        (OWL.inverseOf, "inverse_of"),
        (RDFS.domain, "domain"),
        (RDFS.range, "range"),
    ):
        for s, o in g.subject_objects(pred):
            if isinstance(s, URIRef) and isinstance(o, URIRef):
                edges.append((s, pred, kind, o, None))
            elif pred == OWL.equivalentClass and isinstance(o, BNode):
                notes["equivalentClass to an anonymous expression"] += 1
                if (o, OWL.intersectionOf, None) in g:
                    # C == (A and B) implies C subClassOf A and C subClassOf B.
                    edges += [
                        (s, RDFS.subClassOf, "sub_class_of", m, "from equivalent intersection")
                        for m in named_members(g, o)
                    ]
                else:
                    notes["equivalentClass to a union or other expression (no sound edge)"] += 1
    for s, o in g.subject_objects(RDFS.subClassOf):
        if isinstance(s, URIRef) and isinstance(o, BNode) and (o, OWL.unionOf, None) in g:
            notes["subClassOf a union (a disjunction; no sound edge)"] += 1
    for s, o in g.subject_objects(RDF.type):
        if isinstance(s, URIRef) and isinstance(o, URIRef) and not str(o).startswith(str(OWL)):
            edges.append((s, RDF.type, "type", o, None))
    for s, p, o in g:
        if p in obj_props and isinstance(s, URIRef) and isinstance(o, URIRef):
            edges.append((s, p, "assertion", o, None))
    for r in g.subjects(RDF.type, OWL.Restriction):
        carriers = [s for s in g.subjects(RDFS.subClassOf, r) if isinstance(s, URIRef)]
        if not carriers:
            notes["restriction not attached to a named class (inside an expression)"] += 1
            continue
        on_prop = g.value(r, OWL.onProperty)
        inverse_of = g.value(on_prop, OWL.inverseOf) if isinstance(on_prop, BNode) else None
        for pred, kind in ((OWL.someValuesFrom, "some"), (OWL.allValuesFrom, "all")):
            filler = g.value(r, pred)
            if filler is None:
                continue
            targets = [filler] if isinstance(filler, URIRef) else named_members(g, filler)
            member = not isinstance(filler, URIRef)
            for c in carriers:
                for t in targets:
                    if inverse_of is not None:
                        edges.append((t, inverse_of, f"inverse_{kind}", c, None))
                    else:
                        edges.append((c, on_prop, f"{kind}_member" if member else kind, t, None))
        value = g.value(r, OWL.hasValue)
        if isinstance(value, URIRef):
            edges += [(c, on_prop, "has_value", value, None) for c in carriers]
        on_class = g.value(r, OWL.onClass)
        for q in QUALIFIED:
            n = g.value(r, q)
            if n is not None and isinstance(on_class, URIRef):
                edges += [
                    (c, on_prop, "qualified_cardinality", on_class, f"{local(q)}={n}")
                    for c in carriers
                ]
        for q in CARDINALITY:
            if g.value(r, q) is not None:
                notes["unqualified cardinality (a constraint on the class, not an edge)"] += 1
    return edges, notes


def entity_report(g):
    entities = {s for s in g.subjects(RDF.type, None) if isinstance(s, URIRef)} - set(
        g.subjects(RDF.type, OWL.Ontology)
    )
    labels = {e: list(g.objects(e, RDFS.label)) for e in entities}
    by_text = collections.defaultdict(set)
    for e, ls in labels.items():
        for lb in ls:
            by_text[str(lb).strip().casefold()].add(e)
    return {
        "entities": len(entities),
        "without rdfs:label": sum(1 for ls in labels.values() if not ls),
        "with labels in >1 language": sum(
            1 for ls in labels.values() if len({lb.language for lb in ls}) > 1
        ),
        "labels without language tag": sum(
            1 for ls in labels.values() for lb in ls if lb.language is None
        ),
        "with comment / skos:definition / custom text": sum(
            1
            for e in entities
            if any(
                isinstance(o, Literal) and o.datatype is None
                for p, o in g.predicate_objects(e)
                if p not in (RDFS.label, SKOS.prefLabel, SKOS.altLabel)
            )
        ),
        "deprecated": sum(1 for e in entities if (e, OWL.deprecated, None) in g),
        "punned (class and individual)": sum(
            1
            for e in entities
            if (e, RDF.type, OWL.Class) in g and (e, RDF.type, OWL.NamedIndividual) in g
        ),
        "label texts shared by >1 entity": sum(1 for v in by_text.values() if len(v) > 1),
        "owl:imports": len(list(g.objects(None, OWL.imports))),
    }


def redundant_sub_class_edges(g):
    parents = collections.defaultdict(set)
    for s, o in g.subject_objects(RDFS.subClassOf):
        if isinstance(s, URIRef) and isinstance(o, URIRef):
            parents[s].add(o)

    def ancestors(c, seen):
        for p in parents.get(c, ()):
            if p not in seen:
                seen.add(p)
                ancestors(p, seen)
        return seen

    return sum(
        1
        for s, ps in parents.items()
        for o in ps
        if any(o in ancestors(x, set()) for x in ps - {o})
    )


def main():
    totals = collections.Counter()
    for path in sorted(FIXTURES.iterdir()):
        g = Graph()
        g.parse(path, format="xml" if path.suffix == ".owl" else "turtle")
        edges, notes = extract(g)
        kinds = collections.Counter(kind for _, _, kind, _, _ in edges)
        totals.update(kinds)
        print(f"\n## {path.name} ({len(g)} triples)")
        print("edge kinds:", dict(sorted(kinds.items())))
        for name, allowed in STRATEGIES.items():
            print(f"  {name}: {sum(v for k, v in kinds.items() if k in allowed)} edges")
        for note, n in notes.items():
            print(f"  not an edge: {note}: {n}")
        for k, v in entity_report(g).items():
            if v:
                print(f"  {k}: {v}")
        red = redundant_sub_class_edges(g)
        if red:
            print(f"  subClassOf edges implied by another path: {red}")
        for s, p, kind, o, extra in edges:
            if kind not in BASE or extra:
                print(
                    f"    {kind}: {local(s)} -{local(p)}-> {local(o)}"
                    + (f" [{extra}]" if extra else "")
                )
    print("\n## all fixtures, edge kinds:", dict(sorted(totals.items())))


if __name__ == "__main__":
    main()
