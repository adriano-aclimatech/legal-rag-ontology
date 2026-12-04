# Guides

Process and standards adapted from the hackaton project's guidance, translated to Python for this
repository.

- `development-process.md`: plan gate, TDD, independent review, human merge
- `coding-standards.md`: Python tooling, naming, docstrings, tests
- `architecture.md`: layers and the dependency rule
- `templates/delivery-plan.md`: plan template

## What was carried over, translated or dropped

| Hackaton rule | Here | Status |
|---|---|---|
| Approved plan before any code, approval recorded | Same; `Plans.md` and the delivery-plan template | Carried over |
| Coordinator, executor, independent reviewer roles | Same | Carried over |
| Strict TDD, vertical slices | Same | Carried over |
| Reviewer in a fresh context sees only plan and diff, 2 fix cycles | Same | Carried over |
| Agents never merge or push to the main branch | Same, branch is `master` | Carried over |
| Conventional Commits, branch naming, PR rules, no pasted chat | Same; `CONTRIBUTING.md` | Carried over |
| Automated release from commits | `python-semantic-release` instead of `semantic-release` | Translated (Task 1.1) |
| Layered architecture with ports, enforced by a test | Same layers, adapted to this system; pytest test | Translated (Task 1.0) |
| Vitest | pytest | Translated |
| TSDoc on exported functions | Google-style docstrings, API docs by `pdoc` | Translated |
| TypeScript strictness | `mypy --strict`, `ruff` | Translated |
| husky and commitlint hooks | Local git hooks and pre-commit in Task 1.0 | Translated |
| Code in English, UI in Portuguese | Everything in English; only ontology content is Portuguese (no UI) | Changed |
| Product safety rules, brand identity, accessibility, responsive layout, PWA and storage decisions, ADRs 0001-0005 content | Specific to the other product | Dropped |
