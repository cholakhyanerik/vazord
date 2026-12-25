---
paths:
  - "studio/**"
---

# Studio

- A separate uv project on Python 3.13, because Blender's `bpy` is published only for it. ruff of the game does not touch it.
- The game never needs it: finished pictures are in `src/vazord/static/city`. Do not run it just to work on the game: `uv run` here
  downloads about 2 GB.
- Baking one house takes minutes. Bake only what has changed: `uv run city.py <name>`, then `uv run finish.py <light> <name>`.
- The sun shines from one side: a house for the left side needs its own pair for the right.
- The sun's direction (`stage.py`) and the film curve (`finish.py`) are repeated in `static/js/stage.js`. Change both together.
- The mesh format is in `meshfile.py`; `scenery.js` reads it. Change both together.
- Each model gives `<name>.json` and pictures in `hd/` and `sd/` for each light it needs. A test finds missing and unused files.
- Signs are in Armenian. No real brands on facades.
