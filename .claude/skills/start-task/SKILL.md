---
name: start-task
description: Begin work in Vazord - check Python and dependencies, take a card from TASKS.md, read the matching rules, plan. Use at the start of a session, for "continue", "next task", or when a VZ-number is named.
---

# Start a task

1. **Read the session report** (`[vazord] …`). A failed CI run, a vulnerable package or work left uncommitted comes first.
2. **Rules 1 and 2.** If the report names an old Python, uv, package or three.js, run `update-deps` and ship it as its own commit.
3. **Take a card** from `TASKS.md`: the one the owner named, or the first in To Do whose dependencies are done. Skip `owner` cards that wait
   only for the owner. Move the card to In Progress. Larger than `S`: split it first.
4. **Read** the code and the matching `.claude/rules/*.md`. Look for an earlier choice in `DECISIONS.md`.
5. **Do it** in small steps with tests. Old behaviour keeps working (rule 4).
6. **A bug on the way** is fixed now, with a test (rule 6). A new idea becomes a card.
7. **Something is unclear:** choose the most sensible option, write a line in `DECISIONS.md`, go on (rule 12).
8. When everything in the card is true, run `finish-task`.
