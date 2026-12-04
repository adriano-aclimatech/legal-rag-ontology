# Framework feedback

Gaps found while using nabu on this project, to propose back to nabu. Each entry: what happened,
what was missing, proposed change. Reviewed again in Task 5.4.

## 1. No platform file for a Python repository

- **Found:** setup, Task 0.3, nabu `v0.1.0`.
- **What happened:** `platforms/` only holds `foundry.md`. This project is a plain Python
  repository with no platform.
- **Impact so far:** rules for reading a Python repo (which generator to run, what counts as an
  anchor, how to cite `repository @ commit, path`) are written only in `docs/AGENTS.md`.
- **Proposal:** add a `platforms/python-repository.md` once pages exist and the rules have been
  needed twice. Do not add it before then (nabu's "promote on second use").

## 2. Instance placed inside the project repository

- **Found:** setup, Task 0.3.
- **What happened:** nabu defines an instance as its own git repository with nabu as a
  submodule. Here the instance is `docs/` inside the project repository, by the owner's choice
  (see ADR 0001).
- **Risks to watch:** `check.mjs` runs on every `.md` under the instance, so governance documents
  must stay outside `docs/`; the submodule pointer shares history with code commits, so release
  automation sees docs commits.
- **Proposal:** record whether this deviation caused real problems in Task 5.4 and, if it worked,
  state in nabu's README that an in-repo instance is allowed.
