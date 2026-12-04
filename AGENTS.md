# Instructions for AI agents

Read before changing this repository.

1. `spec.md` is the contract; `Plans.md` is the approved task list. Work only on tasks whose plan
   is approved, one task per branch.
2. Follow `guides/development-process.md`: strict TDD, independent review in a fresh context, human
   merge. Never push to or merge into `master`.
3. Follow `guides/coding-standards.md` and `guides/architecture.md`. The architecture test must
   stay green and must not be weakened.
4. Everything is in English. Only ontology content stays Portuguese.
5. Do not run `podman` or compose; the owner runs Neo4j and Qdrant.
6. Never commit the ontology file, `.env`, or credentials. Tests use small fixtures.
7. Documentation of the system lives in `docs/` as a nabu instance; follow `docs/AGENTS.md` there
   (created in Task 0.3). Governance documents stay outside `docs/`.
8. Commits follow Conventional Commits; see `CONTRIBUTING.md`.
