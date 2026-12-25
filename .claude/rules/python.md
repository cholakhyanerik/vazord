---
paths:
  - "**/*.py"
  - "pyproject.toml"
  - "uv.lock"
  - ".python-version"
---

# Python

- Python 3.15, the same as the system (rule 1). `studio/` is separate: see `studio.md`.
- Only uv: `uv add`, `uv sync`, `uv run`. Never `pip`, and never edit the dependency lists by hand.
- `uv_build` in `[build-system]` stays in the range of the installed uv, or offline builds fail.
- Data is `@dataclass(frozen=True, slots=True)`, types are `type X = ...` and `Literal`. No untyped dictionaries between modules.
- Content modules check themselves at import or start and raise a `ValueError` that names the file and the problem: a clear
  error at start beats an empty screen in the browser.
- What does not change during a run is computed once (`functools.cache`, module constants).
- Comments and docstrings are in Russian, as in the existing code; they say why, not what.
- ruff: line length 120, rules `E F I UP B SIM`. The hook formats every edited file.
- On Windows write files with the editing tools or with `newline="\n"`, never with PowerShell 5.1 redirection (it adds a BOM).
