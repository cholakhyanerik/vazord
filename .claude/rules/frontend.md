---
paths:
  - "src/vazord/static/js/**"
  - "src/vazord/static/css/**"
  - "src/vazord/templates/**"
---

# Browser code and design

## Code
- Plain ES modules without a build step; the game works from any folder and without internet, so paths are relative.
- No text, price or key of a character is written in JavaScript: everything comes from the page's JSON (`game_content()`).
- `runner.js` and `progress.js` know nothing about graphics or the page. Keep it so: they are tested without a browser.
- `main.js` owns the screens. The current one is `body[data-screen]`: menu, garage, run, pause, chance, over.
- Text from people (names in the leaderboard) goes in with `textContent`, never as HTML.

## Speed (rule 3)
- Objects on the street come from a `Pool`; nothing is created in the frame loop. Geometry is merged once per `Blueprint`.
- The run advances in steps of at most 1/120 s, or a fast runner passes through an obstacle.
- `Stage.watchSpeed` lowers the quality by itself. Phones load the `sd` pictures, computers `hd`.
- HUD text is written only when it changes (`put`).

## Pitfalls
- The field is not always the window: on a very wide screen `body` is narrower. Measure `#view`, not `innerWidth`; `position: fixed`
  is counted from `body`, because it has `contain: layout`. Its overflow is `clip`: `hidden` would scroll after the focus.
- The world bends in the vertex shader. Every new material on the street goes through `bendy()`, and its mesh needs
  `frustumCulled = false`: the usual visibility check does not know about the bend.
- Pictures of the city already hold their light: `MeshBasicMaterial` with `toneMapped: false`.
- `stage.js` replaces the body of `CustomToneMapping` in a three.js shader chunk; check it after every three.js update.
- The sun's direction in `stage.js` is the same as in `studio/stage.py`, or shadows disagree with the houses.
- Browsers allow sound only after a tap: `sound.wake()` is called from click handlers.
- `#debug` in the address stops the clock and gives `window.vazord` with `advance(dt)` for tests.
- `three.min.js` is generated: never edit it (recipe in `update-deps`).

## Design (rule 15)
- Colours are the tokens in `:root` of `style.css`: pomegranate for the main action, gold for drams, lime for sheets, ink for text.
- Titles use Unbounded, text uses Rubik, Armenian uses Noto Sans Armenian. Fonts are local files.
- One main button (`.go`) on a screen; gold is for paying or watching an ad. Buttons are at least 44 px high where space allows.
- Every screen works in portrait, landscape and on a low phone (the media queries at the end of `style.css`), from 320×568 and
  568×320 up. Armenian words are the longest: check them first.
- Icons without text have a translated `data-label`; focus is visible; `prefers-reduced-motion` is respected.
