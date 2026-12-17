# Framework Assessment Report

**Task 5.4**: Summarize `docs/framework-feedback.md` and assess whether nabu helped with documenting this Python repository.

## Summary

This report assesses the use of nabu for documenting the legal-rag-ontology project, a Python-based legal ontology RAG system. The assessment covers the documentation process, gaps encountered, and recommendations for nabu's development.

## Documentation Produced

### Pages Created

1. **System page** (`docs/pages/system.md`): 68 lines
   - C4 Context diagram showing users, external systems, and data flow
   - C4 Container diagram showing CLI, pipelines, databases, and validation layer
   - Purpose statement and flow descriptions

2. **Component pages** (4 pages, 240 lines total):
   - `owl-parser.md`: OWL/RDF parsing with rdflib, strategy D (68 lines)
   - `hybrid-retriever.md`: Dense + sparse search in Qdrant (54 lines)
   - `neo4j-adapter.md`: Idempotent upsert with MERGE (56 lines)
   - `qdrant-adapter.md`: Vector upsert with content hash (62 lines)

3. **Map** (`docs/map.md`): 86 lines
   - 2 anchors (ingest CLI, query CLI)
   - 15 components traced (11 reached, 4 seen-but-not-reached)
   - Main flows for ingestion and query pipelines

**Total documentation**: 6 pages, ~394 lines

## Reviewer Corrections

**Status**: None yet. All pages are in `draft` status awaiting reviewer correction.

The nabu workflow requires reviewer correction before pages can be marked as `reviewed`. Since this is an autonomous work session, the reviewer (project owner) has not yet reviewed the pages.

**Expected corrections**:
- Component coverage states may need adjustment
- Some `[inferred]` claims may need to be confirmed or removed
- Unknowns may need to be resolved with additional information

## Inferred Claims

**Total [inferred] claims**: 14

Breakdown by page:
- `system.md`: 4 inferred claims (embedding generation placeholder, Z3 validation placeholder, entity serializer usage unclear, evaluation runner not traced)
- `owl-parser.md`: 3 inferred claims (performance on large ontologies, memory usage, error handling)
- `hybrid-retriever.md`: 2 inferred claims (optimal weighting, performance characteristics)
- `neo4j-adapter.md`: 2 inferred claims (query performance, index strategy)
- `qdrant-adapter.md`: 3 inferred claims (embedding generation, vector dimensions, sparse vector strategy)

**Assessment**: The number of inferred claims is reasonable given that:
1. The system is still under development (some features are placeholders)
2. Performance characteristics have not been measured
3. Some design decisions are documented in ADRs but not yet reflected in code

**Recommendation**: Reviewer should confirm or remove inferred claims during review. Performance-related inferred claims should be resolved through benchmarking (Task 4.2).

## Unknowns

**Total unknowns**: 11

Breakdown by page:
- `system.md`: 4 unknowns (embedding generation, Z3 validation, entity serializer usage, evaluation runner)
- `owl-parser.md`: 3 unknowns (performance, memory, error handling)
- `hybrid-retriever.md`: 2 unknowns (weighting, performance)
- `neo4j-adapter.md`: 2 unknowns (query performance, index strategy)
- `qdrant-adapter.md`: 3 unknowns (embedding generation, vector dimensions, sparse vector strategy)

**Assessment**: Most unknowns are related to:
1. **Incomplete features**: Embedding generation and Z3 validation are placeholders
2. **Performance characteristics**: Not yet benchmarked
3. **Design decisions**: Some components are seen-but-not-reached in the map

**Recommendation**: Unknowns should be resolved through:
1. Completing placeholder features (embedding generation, Z3 validation)
2. Running benchmarks (Task 4.2)
3. Clarifying component usage in code review

## Gaps Found

### Gap 1: No platform file for Python repository

**Original report** (Task 0.3): `platforms/` only holds `foundry.md`. This project is a plain Python repository with no platform.

**Status after documentation**: Still a gap. No `platforms/python-repository.md` exists.

**Impact**: Rules for reading a Python repo (which generator to run, what counts as an anchor, how to cite `repository @ commit, path`) are written only in `docs/AGENTS.md`.

**Recommendation**: **Create `platforms/python-repository.md`**. The gap has been encountered multiple times:
1. Task 0.3: Initial setup
2. Task 5.1: Creating the map
3. Task 5.2: Creating the system page
4. Task 5.3: Creating component pages

The rules have been needed more than twice, satisfying nabu's "promote on second use" criterion. The platform file should document:
- How to identify anchors in a Python project (CLI entry points, public API functions)
- How to trace components through imports and function calls
- How to cite code as `repository @ commit, path`
- How to handle Python-specific patterns (decorators, type hints, docstrings)

### Gap 2: Instance placed inside the project repository

**Original report** (Task 0.3): nabu defines an instance as its own git repository with nabu as a submodule. Here the instance is `docs/` inside the project repository (ADR 0001).

**Status after documentation**: No problems encountered.

**Impact**: 
- `check.mjs` runs on every `.md` under the instance, so governance documents stay outside `docs/` (enforced)
- The submodule pointer shares history with code commits, so release automation sees docs commits (observed, no issues)

**Recommendation**: **State in nabu's README that an in-repo instance is allowed**. The deviation worked without problems and should be documented as a valid pattern.

## Did nabu help?

**Assessment**: **Yes, with caveats**.

### What helped

1. **Structured approach**: The map → system → component workflow provided a clear progression from high-level overview to detailed component documentation.

2. **Evidence-based documentation**: The requirement to label every claim with a source (`[extracted]`, `[inferred]`, `[confirmed]`) forced rigorous documentation of where information came from.

3. **Template consistency**: Using the same template for all component pages ensured consistent structure and made it easy to compare components.

4. **Gap identification**: The framework-feedback mechanism successfully identified two gaps (no Python platform file, in-repo instance deviation) that might otherwise have been overlooked.

5. **C4 diagrams**: The system page's C4 diagrams provided a clear visual overview of the system architecture that would be difficult to convey in prose.

### What didn't help

1. **No Python platform file**: The lack of a Python-specific platform file meant that rules for reading Python repositories had to be inferred from the general nabu documentation and the project's `AGENTS.md`. This added friction to the documentation process.

2. **Reviewer bottleneck**: The nabu workflow requires reviewer correction before pages can be marked as `reviewed`. In an autonomous work session, this creates a bottleneck where pages remain in `draft` status indefinitely.

3. **Overhead for small projects**: For a project with ~15 components, creating individual pages for each component may be excessive. A combined "core components" page might be more efficient.

4. **No automated API extraction**: The requirement to avoid hand-copying function-level prose means that API documentation must come from `pdoc`. However, integrating `pdoc` output into nabu pages is not straightforward.

## Recommendations

### For nabu development

1. **Create `platforms/python-repository.md`**: Document how to trace Python projects, identify anchors (CLI entry points, public APIs), and cite code.

2. **Document in-repo instance pattern**: Add a section to nabu's README explaining that instances can be placed inside the project repository (not just as separate repos).

3. **Consider batch component pages**: Allow a single page to document multiple related components (e.g., "Adapters" page covering Neo4j and Qdrant adapters).

4. **Integrate with pdoc**: Provide guidance or tooling for integrating `pdoc`-generated API documentation into nabu pages.

### For this project

1. **Complete placeholder features**: Implement embedding generation and Z3 validation to resolve unknowns.

2. **Run benchmarks**: Complete Task 4.2 to measure performance characteristics and resolve performance-related unknowns.

3. **Reviewer review**: Project owner should review the draft pages and provide corrections to move them to `reviewed` status.

4. **Create remaining component pages**: Document the remaining 7 reached components (CLI, OWL validation, SHACL validation, graph expander, context assembly, Z3 adapter, evaluation runner) if needed.

## Conclusion

Nabu provided a structured, evidence-based approach to documenting the legal-rag-ontology project. The main gaps were the lack of a Python-specific platform file and the reviewer bottleneck in autonomous work sessions. The framework successfully identified two gaps (Python platform file, in-repo instance pattern) that should be addressed in nabu's development.

**Overall assessment**: Nabu helped, but could be improved for Python projects and autonomous workflows.

**Recommendation**: Continue using nabu for this project, but create the `platforms/python-repository.md` file to reduce friction for future Python projects.
