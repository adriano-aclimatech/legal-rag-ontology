# Legal Ontology RAG — Plans.md

Contract: `spec.md` (takes precedence) · Plan v3

Scope: ingest a Protégé ontology file into Neo4j + Qdrant and retrieve structured context per
query (hybrid search + graph expansion). No answer generation, no entity extraction or review,
no HTTP/UI (spec §8).

**Plan approval:** approved by Adriano Lima on 2026-12-04 ("start working"), recorded here by the
agent on the owner's instruction. This is the delivery-plan gate from
`guides/development-process.md`. Later scope changes need a new approval line.

Conventions:
- Language: everything in English (code, commits, docs, ADRs, PRs). Only ontology content stays
  Portuguese.
- Git: default branch `master`. Feature branches and PRs; no agent merges or pushes to `master`.
  Remote `origin` is configured (GitHub, aclima identity). Conventional Commits, enforced by a hook.
- Process per task: failing test first (TDD), independent review in a fresh context against this
  plan and the diff, then human merge. Full text in `guides/development-process.md` (Task 0.2).
- Containers: Podman. The user starts and stops Neo4j and Qdrant in another terminal; the agent
  does NOT run `podman` or compose. Integration tests assume both are running (addresses via
  env) and are marked `@pytest.mark.integration`.
- `compose.yml` at the root is an unvalidated draft (Task 1.4 validates it).
- Input: any OWL/RDF ontology from Protégé (spec §3). The system must not depend on one specific
  ontology. A real file is only ever used locally by the owner: it is never committed or quoted
  (`*.owl` is git-ignored), and its path comes from env (`ONTOLOGY_FILE`). All tests use small
  synthetic fixtures.
- Task statuses: `cc:TODO`, `cc:DONE`.

---

## Phase 0: Governance and Documentation Scaffold

Purpose: Settle how work is done and documented before any application code exists.

| Task | Content | DoD | Depends | Status |
|---|---|---|---|---|
| 0.1 | `[lane:fast]` `[tdd:skip:config-only]` Create the git repository with `master` as default branch | `git symbolic-ref --short HEAD` prints `master`; no remote configured | - | cc:DONE |
| 0.2 | `[lane:gate]` `[tdd:skip:docs-only]` Adapt the hackaton process to this Python project: `guides/development-process.md`, `guides/coding-standards.md` (Python: ruff, strict mypy, Google-style docstrings, naming, English only), `guides/architecture.md` (layers and dependency rule, spec D6), `CONTRIBUTING.md` (branches, Conventional Commits, PRs), PR template, delivery-plan template, root `AGENTS.md` for developer agents | Files exist; a grep for allergy-app terms (Dose Certa, Dexie, Tesseract, React, Vitest, PWA, TSDoc) finds nothing; each rule is either carried over, translated to Python, or listed as dropped in a short note; user approves | 0.1 | cc:DONE (#25) |
| 0.3 | `[lane:gate]` `[tdd:skip:docs-only]` Set up the nabu instance in `docs/`: `_nabu` submodule pinned to tag `v0.1.0` from the GitHub remote, `docs/AGENTS.md` for writer agents (follows `_nabu/actions.md`), `docs/framework-feedback.md` seeded with the known gap (no platform file for a Python repository, only `foundry.md`) and the deviation (instance inside the project repo, not its own repo), ADR 0001 for that deviation via `record-decision` | `git -C docs/_nabu describe --tags` prints `v0.1.0`; `node docs/_nabu/scripts/check.mjs` passes on the empty instance; governance docs live outside `docs/` (nabu checks every `.md` under the instance) | 0.2 | cc:DONE (#26) |

---

## Phase 1: Foundation and Spikes

Purpose: Remove technical uncertainty before building. Each spike produces a report that closes open decisions in spec.md.

| Task | Content | DoD | Depends | Status |
|---|---|---|---|---|
| 1.0 | `[lane:fast]` `[tdd:skip:config-only]` Python project: `pyproject.toml`, `ruff`, strict `mypy`, `pytest` with an `integration` marker, env-based config, layer folders from `guides/architecture.md`, an architecture test that fails on inward-rule violations, pre-commit hooks (ruff, mypy, Conventional Commit check), `pdoc` for API docs | `ruff check .`, `mypy .` and `pytest` pass on the empty project; a commit with a non-conforming message is rejected by the hook (shown); the architecture test fails when a forbidden import is added (shown, then removed); README with setup | 0.2 | cc:DONE (#27) |
| 1.1 | `[lane:gate]` `[tdd:skip:config-only]` Release automation with `python-semantic-release`: Conventional Commits drive version and changelog, branch set to `master`, GitHub Actions `ci.yml`, `release.yml` and `pr-title-lint.yml` written | `semantic-release version --print` (dry run, no push) works locally; changelog generation shown on a local test commit then reverted; workflows are reported as validated only after they have run green on GitHub | 1.0 | cc:DONE (#28) |
| 1.2-spike | `[spike]` `[lane:gate]` `[tdd:skip:spike]` Parser capability survey: with rdflib, build small hand-written fixtures for every construct listed in spec §3 and compare strategies for turning restrictions and blank nodes into edges | Report (no real ontology content): (a) fixture list, one per construct; (b) table of flattening strategies with what each keeps or loses per construct; (c) how inverse-property restrictions, unions and intersections are handled; (d) whether to ingest asserted content only (OD-2); (e) draft `domain/entities.py` and payload (spec §6) | 1.0 | cc:DONE (#31) |
| 1.3-spike | `[spike]` `[lane:gate]` `[tdd:skip:spike]` PT-BR embeddings: compare multilingual-e5-large, maritalk-embedding and text-embedding-3-large on about 50 term pairs supplied by the owner (correct vs. incorrect), kept out of git | Report (no term lists): similarity on correct vs. incorrect pairs, latency, cost, whether data leaves the machine; recommendation (OD-1) | 1.2-spike | cc:DONE (#64) |
| 1.4-spike | `[spike]` `[lane:gate]` `[tdd:skip:spike]` Infrastructure: validate `compose.yml` under Podman (the user starts it), import the ontology into Neo4j (n10s and generated Cypher), create the Qdrant dense + sparse collection, 2-hop traversal | Report: (a) n10s vs. generated Cypher, what each preserves, in particular restrictions (OD-3); (b) 2-hop Cypher returns the expected result; (c) Qdrant hybrid search works; (d) `compose.yml` adjusted (pinned versions, credentials from env) | 1.2-spike | cc:DONE (#88) |
| 1.5 | `[lane:gate]` `[tdd:skip:decision]` Close OD-1, OD-2, OD-3 from the spike reports and record them as ADRs through nabu `record-decision` | `docs/decisions/` has one ADR per decision, each citing its spike report; spec.md §4, §6 and §9 updated; `node docs/_nabu/scripts/check.mjs` passes | 1.2, 1.3, 1.4 | cc:DONE (#87) |
| 1.6-spike | `[spike]` `[lane:gate]` `[tdd:skip:spike]` Formal verification feasibility: can Lean 4 or Z3 validate downstream reasoning (LLM premises, queries) against an OWL ontology's type system? Survey LegalLean, L4M, and similar frameworks. Test translating a small OWL fixture to Lean dependent types and Z3 constraints. | Report: (a) what exists (LegalLean, L4M, Yale prototype, ARc); (b) OWL → Lean/Z3 translation feasibility; (c) what can be validated (type correctness, logical validity, completeness); (d) what cannot (semantic correctness, domain-specific rules); (e) recommendation: build, defer, or drop | 1.2-spike | cc:TODO |

---

## Phase 2: Ingestion (ontology file → Neo4j + Qdrant)

Purpose: A repeatable pipeline that turns the ontology file into a graph and a vector index. The core of the project.

| Task | Content | DoD | Depends | Status |
|---|---|---|---|---|
| 2.0 | `[lane:gate]` `[tdd:required]` Pre-ingestion validation: run OWL reasoner (HermiT via owlready2) on the ontology file before parsing. Report consistency, unsatisfiable classes, and classification. Fail ingestion if inconsistent; warn on unsatisfiable classes. | `pytest tests/test_owl_validation.py` PASSES on synthetic fixtures (consistent ontology passes, inconsistent ontology fails with clear error, unsatisfiable classes are reported); CLI prints validation report before parsing | 1.5 | cc:TODO |
| 2.1 | `[lane:gate]` `[tdd:required]` rdflib parser → domain entities (`OntologyEntity`) and edges, following the spike's chosen strategy, with class restrictions flattened into edges (spec rule 7) | `pytest tests/test_owl_parser.py` PASSES on synthetic fixtures; covers every construct listed in spec §3, including blank nodes, existential and universal restrictions, inverse-property restrictions, opaque IRIs, an entity with no label or definition | 2.0 | cc:TODO |
| 2.2 | `[lane:gate]` `[tdd:required]` Serializer: entity → embeddable text (label, definition annotations, parents, relations) | `pytest tests/test_entity_serializer.py` PASSES; covers a class without a definition, multiple parents, a functional property; output is deterministic | 2.1 | cc:TODO |
| 2.3 | `[lane:gate]` `[tdd:required]` Neo4j upsert (approach from OD-3), idempotent by URI | `pytest -m integration tests/test_neo4j_upsert.py` PASSES; re-ingestion creates no duplicates; relations are navigable edges; restriction edges keep their kind; 2-hop returns the expected result | 2.1 | cc:TODO |
| 2.4 | `[lane:gate]` `[tdd:required]` Embedding + Qdrant upsert (dense + sparse), payload per spec §6, idempotent by content hash | `pytest -m integration tests/test_qdrant_upsert.py` PASSES; dense and sparse vectors present; only changed entities are re-embedded; payload references the Neo4j node key | 2.2, 2.3 | cc:TODO |
| 2.5 | `[lane:gate]` `[tdd:required]` Post-extraction validation: SHACL check on extracted entities before upsert. Validate that entities conform to ontology constraints (cardinality, value types, required properties). Report violations; fail ingestion on critical violations. | `pytest tests/test_shacl_validation.py` PASSES on synthetic fixtures (valid entities pass, invalid entities fail with clear error); validation runs after parsing, before upsert | 2.1 | cc:TODO |
| 2.6 | `[lane:gate]` `[tdd:required]` CLI: `python -m legal_rag ingest --file <ontology> [--dry-run] [--force]` | `--dry-run` prints counts without writing; `--force` re-embeds everything; progress and errors on output; ingests into both databases; ingesting a fixture ontology completes; validation reports are printed | 2.4, 2.5 | cc:TODO |
| 2.7 | `[lane:fast]` `[tdd:required]` CLI environment bootstrap: `main()` loads the nearest `.env` into the process environment via python-dotenv before handling a command; exported variables keep precedence; `config.py` keeps reading the environment only | `pytest tests/test_cli_env.py` PASSES (dotenv file read from cwd; existing vars not overridden; no file is a no-op; `main()` runs the bootstrap); full suite, `ruff`, `mypy` green | 1.0 | cc:IN_PROGRESS |
| 2.8 | `[lane:fast]` `[tdd:required]` Honest reasoner gate: when HermiT cannot run (e.g. SWRL built-ins), `validate_ontology` returns `is_consistent=None` and the CLI prints an explicit `WARNING: consistency NOT verified` instead of silently claiming success; `is_consistent=False` still aborts ingestion | `pytest tests/test_owl_validation.py::test_reasoner_failure_marks_consistency_unverified` PASSES (monkeypatched reasoner crash → `is_consistent is None`, error set); `pytest tests/test_cli.py::test_run_ingest_unverified_consistency_warns_and_continues` PASSES (dry-run ingest prints "NOT verified", rc 0, no ERROR); existing consistent/inconsistent fixtures unchanged; full suite, `ruff`, `mypy` green | 2.0 | cc:IN_PROGRESS |
| 2.9 | `[lane:fast]` `[tdd:required]` Entity name property: `upsert_entity` sets `e.name` to the first `rdfs:label` value or IRI local part, so Neo4j Browser can caption nodes without JSON-parsing `e.labels` | `pytest tests/test_neo4j_adapter.py` PASSES (merge query includes `e.name = $name`, label-derived name, IRI-fragment fallback); full suite, `ruff`, `mypy` green | 2.3 | cc:DONE (#111) |
| 2.10 | `[lane:gate]` `[tdd:required]` OWL-faithful ingestion: Neo4j schema preserves property characteristics (Functional/Transitive/Symmetric/etc.), class expressions (complementOf, oneOf), hasKey, DifferentFrom/AllDifferent, and restriction structure so the graph can round-trip back to Protégé OWL | Round-trip test: parse OWL → ingest to Neo4j → export to OWL → compare with original (modulo formatting); property characteristics persisted as node flags; complement/enumeration/hasKey/DifferentFrom captured; all existing tests pass; full suite, `ruff`, `mypy` green | 2.1 | cc:TODO |

**Added 2026-12-26:** Task 2.7 approved by Adriano Lima in chat ("do it") after the ingest CLI failed with
`NEO4J_PASSWORD is required` despite a populated `.env`, because nothing bridged the file into the environment.

**Added 2026-12-27:** Task 2.8 approved by Adriano Lima in chat ("obviously you need to fix the code") after
inspecting the Neo4j data and the silent `is_consistent=True` on a crashed reasoner.

---

## Phase 3: Query (context retrieval)

Purpose: Given a query, return structured context (spec §6, query output). No generation.

| Task | Content | DoD | Depends | Status |
|---|---|---|---|---|
| 3.0 | `[lane:gate]` `[tdd:skip:eval]` Evaluation set: 30-50 queries with the expected entity URIs and relations, confirmed by the user | `eval/queries.jsonl` (query, expected_uris, optional expected_relations); user confirmed each item | 2.5 | cc:DONE (#92) |
| 3.1 | `[lane:gate]` `[tdd:required]` Hybrid retriever: query → Qdrant (dense + sparse) → top-k with separate scores; optional filters on `entity_type` and `types` | `pytest tests/test_hybrid_retriever.py` PASSES; recall@k over 3.0 measured and recorded as the baseline (no invented threshold) | 3.0 | cc:TODO |
| 3.2 | `[lane:gate]` `[tdd:required]` Graph expansion: from the top-k, expand N hops in Neo4j (N and predicates configurable) | `pytest -m integration tests/test_graph_expansion.py` PASSES; expanded items marked `origin: graph_expansion` with `hops`; no cycles or duplicates; coverage of expected relations over 3.0 measured | 3.1 | cc:TODO |
| 3.3 | `[lane:gate]` `[tdd:skip:decision]` Reranker decision (OD-4): compare hybrid vs. hybrid + expansion vs. + reranker on 3.0; record as an ADR | ADR with a metrics table and the decision; if yes, it becomes task 3.3b with TDD | 3.2 | cc:DONE (#90) |
| 3.4 | `[lane:gate]` `[tdd:required]` Context assembly: `retrieve(query) -> dict` per the spec §6 contract, plus a thin CLI `python -m legal_rag query "..." [--json]` | `pytest tests/test_retrieve_contract.py` PASSES (schema validated; every entity has a URI and `source_version`); CLI prints the JSON; no LLM call anywhere | 3.2 | cc:TODO |

---

## Phase 4: Evaluation

| Task | Content | DoD | Depends | Status |
|---|---|---|---|---|
| 4.1 | `[lane:gate]` `[tdd:required]` Evaluation runner: `python -m legal_rag eval` computes entity recall@k and relation coverage over `eval/queries.jsonl` | `pytest tests/test_evaluation.py` PASSES; writes `eval/results.json` | 3.4 | cc:TODO |
| 4.2 | `[lane:gate]` `[tdd:skip:eval]` Comparison: Qdrant only vs. + graph (and + reranker, if present). Justifies the cost of Neo4j. | `eval/comparison_report.md` with tables; acceptable quality thresholds proposed from the real numbers and approved by the user | 4.1 | cc:DONE (#97) |

---

## Phase 5: Documentation with nabu (test case)

Purpose: Document the system with the nabu method and judge whether the framework helps on a Python repository. Decisions are already recorded as ADRs as they are made (Tasks 0.3, 1.5, 3.3, 4.2 and any later structural decision).

| Task | Content | DoD | Depends | Status |
|---|---|---|---|---|
| 5.1 | `[lane:gate]` `[tdd:skip:docs-only]` nabu `map`, anchors: the `ingest` CLI and the `query` CLI / `retrieve` function. The user corrects the raw map before anything else is written. | `docs/map.md` exists with coverage states; the reviewer's corrections are recorded; `node docs/_nabu/scripts/check.mjs` passes | 3.4 | cc:DONE (#99) |
| 5.2 | `[lane:gate]` `[tdd:skip:docs-only]` nabu `document`: system page (C4 context and container) from the confirmed map | One page ≤ 150 lines; every claim labelled; `check.mjs` passes | 5.1 | cc:DONE (#100) |
| 5.3 | `[lane:gate]` `[tdd:skip:docs-only]` nabu `document`: one page per confirmed component (for example parser, Neo4j adapter, Qdrant adapter, retriever, graph expansion, context assembly); API reference comes from the generator (`pdoc`), not from hand copying | Each page ≤ 150 lines and records the `pdoc` command; no function-level prose; `check.mjs` passes | 5.2 | cc:DONE (#101) |
| 5.4 | `[lane:gate]` `[tdd:skip:eval]` Framework assessment: summarize `docs/framework-feedback.md` into a short report: reviewer corrections per page, number of `[inferred]` claims, unknowns, gaps found, and a recommendation on a Python-repository platform file | `docs/framework-feedback.md` complete; report states whether nabu helped, with the numbers; the user's verdict recorded | 5.3 | cc:DONE (#102) |

---

## Phase 6: Formal Verification Layer (modular architecture)

Purpose: Layered validation architecture for downstream reasoning. Each layer is independent and can be added/removed without breaking others.

| Task | Content | DoD | Depends | Status |
|---|---|---|---|---|
| 6.0 | `[lane:gate]` `[tdd:skip:decision]` Architecture decision: modular layered validation (SHACL → Z3 → Lean). Layer 1 (SHACL) is done (Task 2.5). Layer 2 (Z3) builds now. Layer 3 (Lean) adds when needed. Record as ADR. | ADR in `docs/decisions/` documenting the modular architecture, interfaces between layers, and decision to build Z3 now, Lean later | 1.6-spike | cc:DONE (#66) |
| 6.1 | `[lane:gate]` `[tdd:required]` Layer 2: Z3/SMT integration. Generate Z3 constraints from OWL ontology. Validate LLM outputs against Z3 constraints. Return validation result with satisfiability status and unsatisfiability cores. | `pytest tests/test_z3_validation.py` PASSES on synthetic fixtures; constraint generator covers conditional constraints, cross-field validation, arithmetic constraints; validator returns satisfiability status and unsat cores | 6.0, 2.5 | cc:TODO |
| 6.2 | `[lane:gate]` `[tdd:required]` Layer 2: Z3 integration with query pipeline. Wire Z3 validation into the query pipeline. Optional flag `--validate-logic` enables Z3 validation; without it, behavior is unchanged. Performance overhead measured and recorded. | `pytest -m integration tests/test_z3_integration.py` PASSES; validation runs on query results when flag is set; performance overhead < 20% on benchmark queries | 6.1, 3.4 | cc:DONE (#98) |
| 6.3 | `[lane:gate]` `[tdd:skip:decision]` Layer 3 decision: evaluate whether dependent type constraints (Lean) are needed. Identify specific constraints that require dependent types. If yes, design Lean type system and integration. If no, close Layer 3. | Decision document: either (a) list of dependent type constraints + Lean type design, or (b) rationale for why Z3 is sufficient | 6.2 | cc:DONE (#91) |
| 6.4 | `[lane:gate]` `[tdd:required]` Layer 3: Lean integration (conditional on 6.3). Generate Lean types from OWL ontology. Validate LLM outputs against Lean types. Return proof certificates. Only if 6.3 decides Lean is needed. | `pytest tests/test_lean_validation.py` PASSES on synthetic fixtures; type generator covers dependent types; validator returns proof certificates | 6.3 | cc:NOT_NEEDED |

---

## Open Decisions

| ID | Decision | Closes in |
|----|----------|-----------|

Closed: Neo4j from phase 1 (spec D3); OD-5 (the ontology file is not tracked, path via env); OD-1 (PT-BR embedding model, ADR 0003); OD-2 (inferred vs. asserted, ADR 0004); OD-3 (Neo4j import approach, ADR 0005); OD-6 (deprecated entities and shared labels, ADR 0006); OD-7 (formal verification architecture, ADR 0002); OD-4 (reranker for legal ontology retrieval, ADR 0007).

---

## Risk Notes

- **Wrong ontology mapping**: if the parser drops restrictions, blank nodes or imports, the graph is incomplete without warning. Mitigation: the spike 1.2 survey and fixture tests per construct in 2.1.
- **Inconsistent ontology input**: real ontologies may have logical inconsistencies (contradictory axioms, unsatisfiable classes). Mitigation: Task 2.0 validates the ontology before ingestion and reports issues.
- **Extracted data violating constraints**: parsed entities may not conform to ontology constraints (wrong cardinality, missing required properties). Mitigation: Task 2.5 validates extracted data with SHACL before upsert.
- **Work-in-progress input**: real ontologies change and have gaps (unlabeled classes, opaque IRIs, deprecated entities). Ingestion must tolerate gaps and report them instead of failing.
- **Embedding drift**: changing the model forces re-embedding everything; the content hash (2.4) only covers file changes, not model changes. The model name goes in the payload or the collection name.
- **Quality without a baseline**: thresholds are set only after measurement (3.1, 4.2), never before.
- **Legal data at a remote service**: if the embedding model is remote, the ontology leaves the machine. Explicit decision in OD-1.
- **Unvalidated CI**: workflows from Task 1.1 are reported as unvalidated until they have actually run on GitHub.
- **Formal verification feasibility**: the 1.6-spike will determine whether Lean/Z3 validation of downstream reasoning is feasible. If not feasible, Phase 6 is deferred or dropped (OD-7).
