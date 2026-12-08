# Contributing

For humans and AI agents. Read `spec.md`, `Plans.md` and `guides/` first.

## Before coding

No code without an approved plan. See `guides/development-process.md`.

## Branches

- `master` is the only stable branch. Nobody commits to it directly.
- Each task starts a branch from an up-to-date `master`: `<type>/<short-english-slug>`, where
  `<type>` is a Conventional Commits type. Examples: `feat/owl-parser`, `fix/restriction-edges`,
  `docs/process-guides`.
- Before opening a PR, merge or rebase `master` and resolve conflicts locally:

  ```bash
  git fetch origin
  git rebase origin/master
  ```

- Agents never merge their own PR, never push to `master`, and never force-push a shared branch.

## Commits

Conventional Commits, in English:

```text
<type>(<optional scope>): <imperative summary>

<optional body explaining why>

<optional footer: BREAKING CHANGE: ..., Refs: #123>
```

| Type | Use for |
|---|---|
| `feat` | new behavior |
| `fix` | bug fix |
| `docs` | documentation only |
| `test` | tests only |
| `refactor` | internal change, same behavior |
| `perf` | performance |
| `build` | dependencies, packaging |
| `ci` | workflows |
| `chore` | anything else |

A breaking change uses `!` after the type or a `BREAKING CHANGE:` footer.

## Pull requests

- Title: a Conventional Commit, in English. PRs are merged with a merge commit (not squash), so
  every commit on the branch must itself follow Conventional Commits; the release reads them all.
  Squash would break PRs stacked on the merged branch.
- Description: use the PR template. Never paste agent conversation; rewrite it as text a stranger
  would understand.
- Open the PR only after the independent review approved.
- CI must be green. Merge is always manual, by a human.

## Versioning and release

`python-semantic-release` derives versions and the changelog from Conventional Commits on `master`
(configured in Task 1.1). `fix` bumps patch, `feat` bumps minor, a breaking change bumps major
(minor while the version is below 1.0). The version is never edited by hand.

## Local checks before any commit

```bash
ruff check . && ruff format --check . && mypy . && pytest
```

Integration tests need Neo4j and Qdrant running (started by the owner); without them they are
skipped.
