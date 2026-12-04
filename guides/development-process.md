# Development process

Every change follows this flow. No step is optional. It applies to humans and AI agents alike.

## Roles

- **Owner (human)**: approves the plan before any code is written and merges the PR. The only
  person who may approve scope or merge into `master`.
- **Coordinator agent**: splits the approved plan into small tasks and makes sure each has a
  verifiable acceptance criterion before it is implemented.
- **Executor agent(s)**: implement one task at a time with strict TDD (red, green, refactor).
  Never write production code without a failing test first.
- **Independent reviewer agent**: runs in a fresh context with no access to the implementation
  chat. Receives only the approved plan, the diff, and the repository. Compares what was built
  against what was approved, not against what the conversation seemed to ask for.

## Flow

1. **Plan (human gate).** `Plans.md` holds the approved plan; a task that needs more detail gets
   a delivery plan from `guides/templates/delivery-plan.md`. Approval (name and date) is recorded
   in the document or on the issue. No agent implements without it.
2. **Break down.** Small vertical slices: one end-to-end behavior per slice, one branch and one
   PR per task. Do not write all tests first and all code after.
3. **Implement with TDD.** Write one failing test, run it and confirm it fails for the right
   reason, write minimal code, run it green, run the full suite, refactor. A bug first gets a
   test that reproduces it.
4. **Self-check before review.** Run `ruff check .`, `ruff format --check .`, `mypy .` and
   `pytest`. Scan the diff for secrets and injection risks. Do not proceed on any failure.
5. **Independent review.** The reviewer checks: scope and acceptance criteria match the plan
   (nothing missing, no extras); dependency rule respected (`guides/architecture.md`); tests exist
   for new behavior and pass; no secrets and no pasted chat in the PR text; standards followed
   (`guides/coding-standards.md`). Verdict is approve or reject with a numbered list of problems.
   At most 2 automatic fix cycles, then escalate to the owner.
6. **Pull request.** Opened only after approval. The branch must be up to date with `master` and
   conflict-free. Use the PR template.
7. **Merge (human) and release (automatic).** An agent never merges and never pushes to `master`.
   After the owner merges, the release workflow versions from Conventional Commits.

## Containers and external services

Neo4j and Qdrant run under Podman, started and stopped by the owner in a separate terminal. Agents
do not run `podman` or compose. Integration tests (`@pytest.mark.integration`) assume both services
are already up, with addresses from environment variables, and are skipped otherwise.

## Data handling

The ontology file is work in progress, may contain sensitive legal material, and is never committed
(see `.gitignore`). Tests use small hand-written fixtures. Real-file runs happen locally.

## Language

Everything is English: code, comments, docs, commits, branches, PR text. Only ontology content
(labels and definitions inside the ontology file) stays in Portuguese.
