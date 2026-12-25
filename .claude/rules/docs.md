---
paths:
  - "README.md"
  - "TASKS.md"
  - "CHANGELOG.md"
  - "DECISIONS.md"
  - "CLAUDE.md"
  - "studio/README.md"
  - ".claude/**"
---

# Documents and tooling

- All documents are in English, in plain words, as short lists (rules 7 and 17).

## TASKS.md
- Columns: In Progress, To Do (in priority order), Backlog, After 1.0. The header explains the card format.
- A new card takes **Next free ID**, which is then raised. IDs are never used again. `depends on` names cards that still exist: when a
  card is finished, it is deleted and its ID is removed from the others.
- Every card says what "done" means. Larger than `S`: split it.

## CHANGELOG.md and version
- Newest first: `## [x.y.z] - YYYY-MM-DD` with Added, Changed, Fixed, Security, Removed. Written for people, card IDs in brackets.
- The version is in `pyproject.toml` (`uv version --bump patch` also updates `uv.lock`). PATCH for a task, MINOR for a new feature that
  players notice, 1.0.0 when the milestone is done.

## DECISIONS.md
- `D-NNN · date · decision`, why, and what else was possible.

## `.claude/`
- `rules/*.md`: `paths:` is required. A new feature or pitfall goes into the matching file, not into CLAUDE.md.
- `agents/*.md`: `model: inherit` and no `effort` (rule 13). Reviewers get only reading tools and Bash.
- `skills/<name>/SKILL.md`: `name` and `description`; the description says when to use it.
- Hooks: standard library only, fast, and their own failure never blocks work. Try one by piping JSON into it, then add a test.
- A command that only quotes a forbidden one (such as a force push) is stopped by the guard too: put such examples into a test file.
