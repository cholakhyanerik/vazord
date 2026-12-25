---
name: finish-task
description: Close a finished task in Vazord - checks, review, TASKS, version, CHANGELOG, README, rules, commit, push, clean-up (rules 4 to 11 and 17). Use as soon as a card is done, without being asked.
---

# Finish a task

1. **Checks.** `uv run ruff format .`, `uv run ruff check .`, `uv run pytest -q`. A change on the screen is also seen in a real browser: start
   the game on a free port, open it, look, stop the server.
2. **Review.** The `code-reviewer` agent for anything non-trivial; `security-auditor` when the server, builds, saves, ads, CI or hosting changed;
   `translator` when texts changed. Fix what holds up, then repeat step 1.
3. **TASKS.md.** Delete the finished card and its ID in `depends on`. Improve the cards you touched. Add new ones for ideas found.
4. **Version.** `uv version --bump patch` (or `minor`, see `docs.md`).
5. **CHANGELOG.md.** A section for the new version, in words a player or developer understands.
6. **README.md.** Only when features, commands or setup changed. Short lists.
7. **CLAUDE.md and rules.** A new pitfall or contract goes into the matching `.claude/rules/*.md`; CLAUDE.md only for the rules and the architecture.
8. **DECISIONS.md.** What you decided on your own.
9. **Commit and push,** without asking. Look at `git status --short` first: nothing unexpected. Message: `type(scope): summary (VZ-n)` in English, with
   the attribution line of the session. One push per task (rule 11).
10. **CI.** If the push started a run, look at it once: `gh run watch --exit-status`. A failure is fixed now.
11. **Clean up.** The `cleanup` skill; `git status` is empty.
12. **Report** to the owner in their language: what changed, the version, what comes next.
