---
paths:
  - "src/vazord/characters/**"
  - "src/vazord/places/**"
  - "src/vazord/maps.py"
  - "src/vazord/patterns.py"
  - "src/vazord/obstacles.py"
  - "src/vazord/garage.py"
  - "src/vazord/progress.py"
  - "src/vazord/rules.py"
  - "src/vazord/light.py"
  - "src/vazord/model.py"
---

# Game content

Recipes for a new character, place or map: the `add-content` skill.

## Never change silently (rule 4)
- Keys of characters, maps, stats, bonuses and mission ids are stored in players' saves and in the leaderboard. A renamed key
  loses what the player has bought. Rename only with a migration in `store.js`.
- The first map and at least one character cost 0. Raising a price never takes back what is already bought.

## Units and models (`model.py`)
- One unit is a metre; x right, y up, z forward (the face looks at +z). `x` and `z` are the centre of a part, `y` its bottom.
- Characters, coins and bonuses are parts (`box`, `ball`, `tube`) built in the browser. City and obstacles are baked in `studio/`.
- `Move` is `base + amp * sin(2π(freq * cycle + phase))`; every character needs all five states: idle, run, jump, slide, fall.
- `gear`: each of the four qualities shows on the character at two levels or more; a higher item replaces the lower one.

## Balance (`rules.py`, `garage.py`)
- The time in the air is the same at any jump height, so the rhythm of the rows never breaks.
- A map's `speed` stays between 1 and 1.2: faster rows have not been checked.
- A dearer map also pays more per coin; the test checks the order.

## Patterns (`patterns.py`)
- Three characters per row: `.` empty, `L` jump, `H` slide, `V` parked minibus, `M` oncoming, `B` trolleybus, `R` ramp + trolleybus.
- After `M` two empty cells; nothing right after a trolleybus; a ramp needs room in front. `pattern()` refuses an impassable one.

## Rewards (`progress.py`)
- Honest and known in advance: no random prizes, a missed day takes nothing away, the reward is named before the action.
- "Reach" missions belong to the free centre map, and their distance is the start of a place on it.
- Words use Armenian capitals only; the letters are single code points.

## Not in the game (D-013)
- Nothing about religion (churches, mosques, khachkars, crosses), politics, alcohol or tobacco: no building, sign, word or picture.
  Yandex Games refuses such a game. No brands either.

## Places
- Light on a building is baked for one side of the street, so `side` cannot be flipped. Landmarks on one side must not overlap.
- The order and the compass directions are real: Ararat is visible only when running south.
