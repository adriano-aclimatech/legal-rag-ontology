# Writer agents: documentation instance

This directory is a [nabu](https://github.com/acardosolima/nabu) instance documenting the legal
ontology RAG system. nabu is pinned as the `_nabu` submodule at tag `v0.1.0`; never edit it here.

Before any documentation task, read in this order:

1. `_nabu/README.md`
2. `_nabu/spec.md`
3. `_nabu/actions.md` (the four actions and the safety rules)
4. `_nabu/platforms/`: there is no platform file for a Python repository yet. Follow `actions.md`
   and the rules below, and record each gap in `framework-feedback.md`.

## Instance rules

- One action on one target per task, then stop and report.
- The system source is the Python repository one level up (`../`). Pin every code claim to
  `repository @ commit, path`. Code internals come from `pdoc`, not from hand copying.
- The ontology file is not tracked and may hold sensitive legal material. Never put ontology
  content, entity labels or definitions into a page. Only structure and names of the system's own
  components belong here.
- Only the reviewer sets `status: reviewed` or the `[confirmed]` label.
- Run `node _nabu/scripts/check.mjs <changed files>` from this directory before reporting.
  Install its tools once with `npm --prefix _nabu ci`.
- Governance documents (`../guides/`, `../CONTRIBUTING.md`, `../AGENTS.md`, `../spec.md`,
  `../Plans.md`) live outside this directory and are not documented here.

## Layout

```text
docs/
  _nabu/                  # submodule, pinned to a release tag
  AGENTS.md               # this file
  map.md                  # raw map traced from the anchors (Task 5.1)
  pages/                  # reference, explanation and system pages
  decisions/              # ADRs
  framework-feedback.md   # gaps found while documenting, proposed back to nabu
```
