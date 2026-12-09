# Legal Ontology RAG

A retrieval layer that stores a legal ontology maintained in Protégé in Neo4j and Qdrant and
returns structured context (entities, relations, source references) to guide LLM calls or other
systems. It does not generate answers. See `spec.md` for the contract and `Plans.md` for the plan.

Status: setup phase. No ingestion or query code exists yet.

## Setup

Requires [uv](https://docs.astral.sh/uv/) and Python 3.11 or newer (the project pins 3.13).

```bash
uv sync                  # creates .venv and installs dev tools
cp .env.example .env     # then edit; .env is git-ignored
```

## Checks

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run pytest
```

Integration tests need Neo4j and Qdrant running (started by you in another terminal). They are
skipped unless `LEGAL_RAG_INTEGRATION=1` is set.

## Commits and hooks

Commits follow Conventional Commits (`CONTRIBUTING.md`). `.pre-commit-config.yaml` defines the
local hooks; see its header for installing them or running them by hand.

## API docs

Generated from docstrings, never written by hand:

```bash
uv run pdoc legal_rag -o build/api
```

## Layout

```text
src/legal_rag/   domain, application, infrastructure layers and the config entry point
tests/           pytest tests, including the architecture test
tools/           small repository tools (commit message check)
guides/          process, coding standards, architecture
docs/            nabu documentation instance
```
