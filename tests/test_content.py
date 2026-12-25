"""Проверки содержимого: узоры, персонажи, места, надписи."""

import importlib
import json
from dataclasses import replace

import pytest

from vazord.app import game_content
from vazord.characters import STATES, all_characters, check
from vazord.export import STATIC
from vazord.garage import LEVELS, STATS, prices
from vazord.maps import CENTRE, all_maps
from vazord.obstacles import OBSTACLES
from vazord.patterns import PATTERNS, problems, routes_through
from vazord.places import all_places
from vazord.progress import ADS, MISSIONS, UPGRADE_PRICES, WORDS
from vazord.rules import RULES
from vazord.texts import LANGUAGES, missing


@pytest.mark.parametrize("pattern", PATTERNS, ids=lambda p: "/".join(p.rows))
def test_every_pattern_can_be_passed(pattern):
    assert problems(pattern.rows) == []
    assert pattern.routes


@pytest.mark.parametrize(
    "rows",
    [
        ("VVV",),  # стена поперёк дороги
        (".VV", "VV."),  # нужно перескочить две полосы
        ("M..", "...", "V.."),  # встречной маршрутке некуда уехать
        ("B..", "R.."),  # помост внутри троллейбуса
        ("B..", "L.."),  # препятствие впритык к троллейбусу
        ("L?.",),
    ],
)
def test_bad_patterns_are_caught(rows):
    assert problems(rows)


def test_roof_route_exists():
    assert (1, 1) in routes_through(("VRV", "VBV"))


def test_easy_patterns_come_first():
    assert sum(p.level == 0 for p in PATTERNS) >= 4
    assert {cell for p in PATTERNS for row in p.rows for cell in row} - {"."} <= {o.cell for o in OBSTACLES} | {"M"}


def test_first_character_is_free():
    first = all_characters()[0]
    assert first.key == "cat"
    assert first.price == 0
    assert {"run", "jump", "slide", "fall"} <= {state for bone in first.bones for state in bone.moves}


def test_roster_and_talents():
    roster = {c.key: c for c in all_characters()}
    assert list(roster) == ["cat", "coffee_machine", "cockroach"]
    assert roster["cockroach"].talent.lives == 1
    for character in roster.values():
        assert set(character.talent.text) == set(LANGUAGES)
        assert set(character.talent.bonus_time) <= set(RULES["bonusTime"])
        assert {"idle", "run", "jump", "slide", "fall"} <= {s for bone in character.bones for s in bone.moves}


def test_missions_are_complete():
    ids = [m.pack()["id"] for group in MISSIONS for m in group]
    assert len(ids) == len(set(ids))
    for group in MISSIONS:
        # иначе три задания одного дня могут совпасть по виду
        assert len({m.kind for m in group}) >= 3
        for mission in group:
            assert set(mission.text) == set(LANGUAGES)
            assert mission.kind == "reach" or all("{n}" in line for line in mission.text.values())


def test_reach_missions_match_the_map():
    lengths = {place.key: place.length for place in all_places()}
    starts, start = set(), 0.0
    for key in CENTRE:
        starts.add(start)
        start += lengths[key]
    reach = [m for group in MISSIONS for m in group if m.kind == "reach"]
    assert {m.goal for m in reach} <= starts
    assert {m.map for m in reach} == {"centre"}  # такие задания есть смысл давать только на бесплатной карте


def test_maps():
    maps = {item.key: item for item in all_maps()}
    assert maps["centre"].places == CENTRE
    assert sum(item.price == 0 for item in maps.values()) >= 2
    for item in maps.values():
        assert set(item.name) == set(item.about) == set(LANGUAGES)
        assert item.view or item.ararat, f"{item.key}: в конце улицы пусто"
        assert (STATIC / f"img/maps/{item.key}.jpg").exists(), f"{item.key}: нет картинки для меню"
        assert 1 <= item.speed <= 1.2  # на большей скорости ряды препятствий не проверялись
    # дороже карта — дороже и монеты на ней
    paid = sorted((item for item in maps.values() if item.price), key=lambda item: item.price)
    assert [item.coins for item in paid] == sorted(item.coins for item in paid)


def test_stats_get_better_with_every_level():
    for stat in STATS:
        assert len(stat.values) == LEVELS + 1
        assert len(set(stat.values)) == LEVELS + 1
        assert set(stat.name) == set(stat.show) == set(LANGUAGES)
        assert all("{n}" in line for line in stat.show.values())
    by_key = {stat.key: stat.values for stat in STATS}
    assert by_key["jump"][0] == RULES["jumpHeight"]
    assert by_key["agility"][0] == RULES["laneTime"]
    assert by_key["armor"][0] == RULES["stumbleTime"]


def test_every_character_shows_its_upgrades():
    for character in all_characters():
        for stat in STATS:
            levels = {item.level for item in character.gear if item.stat == stat.key}
            assert len(levels) >= 2, f"{character.key}: качество {stat.key} не видно на персонаже"
        cost = prices(character.upkeep)
        assert len(cost) == LEVELS
        assert list(cost) == sorted(set(cost))


def test_gear_on_a_missing_bone_is_caught():
    cat = all_characters()[0]
    with pytest.raises(ValueError, match="суставе"):
        check(replace(cat, gear=(replace(cat.gear[0], bone="wing"),)))


def test_words_are_armenian_capitals():
    for word in WORDS:
        assert all("Ա" <= letter <= "Ֆ" for letter in word.letters)
        assert set(word.meaning) == set(LANGUAGES)


def test_prices_grow():
    assert list(UPGRADE_PRICES) == sorted(UPGRADE_PRICES)


def test_ads_can_be_switched_off(monkeypatch):
    assert game_content(online=True, ads="off")["progress"]["ads"]["mode"] == "off"
    monkeypatch.setenv("VAZORD_ADS", "off")
    assert game_content(online=True)["progress"]["ads"]["mode"] == "off"
    assert ADS["mode"] == "demo"
    with pytest.raises(ValueError):
        game_content(online=True, ads="video")


def test_snake_template_still_works():
    snake = importlib.import_module("vazord.characters._snake").CHARACTER
    check(snake)
    assert snake.key not in {c.key for c in all_characters()}
    assert set(snake.name) == set(LANGUAGES)


def test_names_in_all_languages():
    assert missing() == []
    for thing in (*all_characters(), *all_places()):
        assert set(thing.name) == set(LANGUAGES)


def test_landmarks_fit_and_do_not_overlap():
    for place in all_places():
        for side in (-1, 1):
            end = 0.0
            for mark in (m for m in place.landmarks if m.side == side):
                start = mark.at * place.length
                assert start >= end, f"{place.key}: места на стороне {side} налезают друг на друга"
                end = start + mark.width
            assert end <= place.length


def test_content_is_plain_json():
    content = json.loads(json.dumps(game_content(online=True)))
    assert [p["key"] for p in content["places"]] == [p.key for p in all_places()]
    assert content["maps"][0]["price"] == 0
    for character in content["characters"]:
        assert all(set(bone["moves"]) <= set(STATES) for bone in character["bones"])


def city_files(map_: dict, content: dict) -> set[str]:
    """Все снимки и модели, которые попросит браузер для этой карты."""
    tail = "" if map_["light"] == "day" else f"_{map_['light']}"
    files, solid, trees = {f"sky_{map_['light']}.webp"}, {o["key"] for o in content["obstacles"]}, set()
    if map_["ararat"]:
        files.add(f"ararat_{map_['light']}.webp")
    if map_["view"]:
        files.add(f"view_{map_['view']}_{map_['light']}.webp")
    for place in content["places"]:
        if place["key"] not in map_["places"]:
            continue
        solid |= {b["model"] for b in (*place["blocks"], *place["landmarks"]) if b["model"] not in map_["skip"]}
        solid |= {f"{car}_{side}" for car in place["cars"] for side in "lr"}
        for prop in (*place["left"], *place["right"]):
            (trees if prop["tree"] else solid).add(prop["model"])
        files |= {f"ground/{name}.webp" for name in (place["road"], place["walk"], "kerb", "basalt")}
    files |= {f"{name}.json" for name in solid | trees} | {f"leaves{tail}.webp"}
    return files | {f"{size}/{name}{tail}.webp" for name in solid for size in ("hd", "sd")}


def test_every_map_has_its_pictures():
    content = game_content(online=False)
    needed = set().union(*(city_files(item, content) for item in content["maps"]))
    missing = sorted(name for name in needed if not (STATIC / "city" / name).exists())
    assert not missing
    # лишнего в игре тоже нет: иначе загрузка растёт незаметно
    have = {p.relative_to(STATIC / "city").as_posix() for p in (STATIC / "city").rglob("*") if p.is_file()}
    assert sorted(have - needed) == []


def test_houses_stand_on_both_sides():
    for place in all_places():
        assert {block.side for block in place.blocks} == {-1, 1}
        for mark in place.landmarks:
            assert mark.at * place.length + mark.width < place.length


def test_light_of_every_map_is_known():
    content = game_content(online=False)
    assert {item["light"] for item in content["maps"]} == set(content["lights"])
