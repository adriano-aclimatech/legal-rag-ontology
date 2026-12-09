# Coding standards (Python)

## Language

All identifiers, comments, docstrings, commit messages, branch names and PR text are in English.
Ontology content is data, not code: Portuguese strings appearing as fixtures or values are fine,
Portuguese identifiers are not.

## Tooling

| Tool | Rule |
|---|---|
| `ruff check` | Lint and import sorting; must be clean |
| `ruff format` | Formatting; must be clean |
| `mypy --strict` | Full type annotations on all code in `src/` and `tests/` |
| `pytest` | Test runner; `integration` marker for tests needing Neo4j or Qdrant |

Python 3.11 or newer. Configuration lives in `pyproject.toml` (Task 1.0), which turns on mypy's
strict mode, so a plain `mypy .` is already strict.

## Naming

- Modules, functions, variables: `snake_case`. Classes and types: `PascalCase`. Constants:
  `UPPER_SNAKE_CASE`.
- No obscure abbreviations (`entity`, not `ent`). Well-known domain terms are fine (`uri`, `rdf`,
  `owl`, `ttl`).
- Booleans read as questions: `is_valid`, `has_label`, `should_embed`.
- Test files: `tests/test_<module>.py`, mirroring the package layout. Test names describe behavior
  (`test_reingesting_same_file_creates_no_duplicates`), not implementation.

## Types and errors

- Domain types are immutable dataclasses (`frozen=True`) or `typing.Protocol` ports.
- No bare `except:`; catch specific exceptions. Domain and application raise typed exceptions
  carrying a code; they do not format user-facing messages.
- No `Any` unless unavoidable, with a comment saying why.

## Docstrings

Every public function and class in `domain`, `application` and `infrastructure` has a
Google-style docstring describing the contract (arguments, return value, raised errors), not the
implementation. API docs are generated with `pdoc`; do not hand-copy them into documentation.

Comments explain why, not what.

## Tests

- One test module per module under `src/legal_rag/`.
- Real code over mocks; use in-memory fakes of ports for application tests.
- No new function in `domain`, `application` or `infrastructure` without a test.
- `tests/test_architecture.py` guards the dependency rule. Never disable or weaken it to make a
  change pass.
- Tests never read an ontology file from outside the repository; use synthetic fixtures under `tests/fixtures/`.

## Commits

Conventional Commits, in English. See `CONTRIBUTING.md`.
