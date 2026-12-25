---
name: cleanup
description: Remove caches and temporary files from the Vazord folder after a push (rule 10). Use at the end of every task.
---

# Clean up

1. `uv run --no-project python .claude/skills/cleanup/cleanup.py --dry-run` shows the list, without the flag it deletes.
   It removes only known junk (`__pycache__`, test and lint caches, `*.tmp`, `*.log`) and never enters `.git`, `.venv`, `data` or `dist`.
2. Delete what you made yourself outside the repo: scratch files, downloaded packages, screenshots. Stop the servers you started.
3. A file you did not create and do not recognise is not junk: look at it, and leave it if it may matter to the owner.
4. `git status --short` is empty.
