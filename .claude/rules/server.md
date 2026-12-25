---
paths:
  - "src/vazord/app.py"
  - "src/vazord/scores.py"
  - "src/vazord/__init__.py"
---

# Server

- `GET /api/scores?map=` gives the ten best runs, `POST /api/scores` adds one. Both shapes are used by published pages: only add fields.
- Everything in a request is untrusted. `Run.parse` checks types, ranges, the character, the map and the physical limits (top speed,
  points per metre). A new field gets its own check and a line in `test_impossible_runs_are_refused`.
- SQL only with `?` parameters. A new column is added with a check of `pragma table_info`, as `map` was: old databases keep working.
- A request body is at most 4 KB. Names are cut to 16 characters and shown as plain text.
- The database is `data/vazord.db` (or `VAZORD_DB`) and never goes into git.
- The table stores a name, the numbers of the run and its time. No addresses, no accounts.
- `--host 0.0.0.0` is the default so that a phone in the same Wi-Fi can open the game. `--debug` starts Flask's debugger: never on a
  machine others can reach.
- The page is rendered by Jinja; content goes in through `tojson`, never through `safe`.
