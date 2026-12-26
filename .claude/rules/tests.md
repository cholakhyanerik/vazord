---
paths:
  - "tests/**"
---

# Tests

- `test_content.py` content and balance · `test_web.py` server, score checks, builds · `test_hooks.py` the hooks ·
  `test_repo_rules.py` CLAUDE.md, rules, agents, board, versions · `test_js.py` the browser code: syntax, texts, `tests/js` ·
  `test_store_card.py` the store card.
- `tests/js/<module>.test.js` tests a module without graphics on Node's own runner (22.15 or newer), with no packages. pytest runs them;
  alone: `node --test tests/js/store.test.js`. `browser.js` has fake storages, `gameContent()` with the real content, and `open()`: one
  call is one visit, with fresh copies of the modules.
- New behaviour gets a test; a fixed bug gets a test that fails without the fix.
- Tests use `tmp_path` and never touch `data/`, the network or the real private patterns.
- Prefer checks that hold for every item (all maps, all characters) over checks of one number.
- The whole run takes a few seconds. Keep it so: the Stop hook runs it at the end of a turn.
- A test that needs a browser is local only and is not part of `uv run pytest`.
- Texts that look like secrets are put together from pieces, so that the guard hook does not stop the commit.
