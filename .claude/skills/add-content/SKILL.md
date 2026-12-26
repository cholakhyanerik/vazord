---
name: add-content
description: Recipe for a new character, a new part of Yerevan or a new map in Vazord. Use when asked to add or redesign one of them.
---

# Add content

Read `.claude/rules/content.md` and `i18n.md` first. All names and texts are in hy, ru and en.

## A character
1. Copy `characters/cat.py` or `_snake.py` to `characters/<key>.py`. A file whose name starts with `_` is skipped by the game.
2. Build the body from `box`, `ball` and `tube` and hang the parts on `Bone`s; a parent stands before its children.
3. Describe `Move`s for idle, run, jump, slide and fall.
4. Give a `talent`, a `price`, an `order` in the menu and `upkeep` (how much dearer the upgrades are).
5. Give `gear` for all four qualities at two levels or more. Ready pieces are in `_gear.py`.
6. The new key goes into the roster in `tests/test_content.py`, the README table and `store/yandex.md`. No JavaScript is needed.

## A place
1. The buildings must exist in `static/city` (`studio/`, see `studio.md`).
2. `places/<key>.py` with `PLACE`: blocks for both sides, landmarks that do not overlap, props, parked cars.
3. Add it to `all_places()` in `places/__init__.py`.

## A map
1. A `Map` in `maps.py`: places, what is seen ahead, light, price, `coins`, `speed` (1 to 1.2), first level.
2. A menu picture `static/img/maps/<key>.jpg`, 640×320.
3. Every picture for its light in `hd` and `sd`: the test names what is missing or unused.
4. The number of maps and the new name in `store/yandex.md`.

## Then
Run the tests, look at it in a real browser on a wide screen and on a phone-sized one, in all three languages. Finish with `finish-task`.
