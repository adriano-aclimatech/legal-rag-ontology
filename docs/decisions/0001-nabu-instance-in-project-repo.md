---
kind: decision
target: Where the nabu documentation instance lives
status: draft
decision_status: accepted
sources:
  - id: src-1
    kind: reviewer
    ref: "reviewer, 2026-12-04"
  - id: src-2
    kind: document
    ref: "nabu README, section Using nabu in a project, tag v0.1.0"
last_verified: 2026-12-04
sensitivity: normal
---

# 0001: Keep the nabu instance in `docs/` of the project repository

## Context

nabu defines an instance as its own git repository with nabu as a submodule [extracted] (src-2).
This project is also a test case for nabu on a Python repository, and the owner wanted the
documentation next to the code [confirmed] (src-1).

## Options considered

- A separate documentation repository, as nabu intends.
- A `docs/` folder inside the project repository with `_nabu` as a submodule.

## Decision

Chosen option: "a `docs/` folder inside the project repository" [confirmed] (src-1), because
the reviewer chose it over the separate repository when both were offered.

## Consequences

- Good, because code and documentation change in one pull request [inferred].
- Bad, because it deviates from nabu's own definition of an instance, so any problem it causes is
  a framework finding; it is tracked in `framework-feedback.md` [extracted] (src-2).
- Bad, because nabu's checker reads every `.md` under the instance, so governance documents must
  live outside `docs/` [inferred].

## Unknowns

- The reviewer's reason for preferring the in-repo layout was not stated beyond the choice.
