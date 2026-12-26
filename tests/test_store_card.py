"""Карточка игры для Яндекс Игр: длина полей, название, повторы и числа, которые должны совпадать с игрой."""

import re
from itertools import combinations
from pathlib import Path

import pytest

from vazord.characters import all_characters
from vazord.maps import all_maps
from vazord.places import all_places
from vazord.texts import LANGUAGES, TEXTS

CARD = (Path(__file__).resolve().parents[1] / "store" / "yandex.md").read_text(encoding="utf-8")
BLOCK = re.compile(r"^### (\w+) · [^\n]+\n\n```text\n(.+?)\n```$", re.M | re.S)

# Сколько знаков разрешает консоль
LIMITS = {"name": (1, 50), "about": (100, 1000), "short": (1, 70), "how": (100, 1000), "search": (50, 160)}

# Слова, которые обманывают игрока (8.2.2) или не подходят к рейтингу 6+ (2.7)
REFUSED = re.compile(
    r"\b(free|best|top|wines?|church(es)?|mosques?"
    r"|бесплатн\w*|лучш\w*|топ|вин[оа]|винн\w*|церк\w*|мечет\w*"
    r"|անվճար\w*|լավագույն\w*|գին[իե]\w*|եկեղեց\w*|մզկիթ\w*)\b",
    re.I,
)
SAME_WORDS = 5  # столько одинаковых слов подряд в двух полях — уже повтор


def blocks(title: str) -> dict[str, str]:
    section = re.search(rf"^## {title}$(.+?)(?=^## |\Z)", CARD, re.M | re.S)
    assert section, f"в карточке нет раздела «{title}»"
    return dict(BLOCK.findall(section.group(1)))


COMMON = blocks("Common")
SENDING = blocks("Before moderation")
FIELDS = {lang: blocks(rf"\w+ \(`{lang}`\)") for lang in LANGUAGES}
EVERY = [(lang, field) for lang in LANGUAGES for field in LIMITS]


def runs_of_words(text: str) -> set[tuple[str, ...]]:
    words = re.findall(r"\w+", text.lower())
    return {tuple(words[i : i + SAME_WORDS]) for i in range(len(words) - SAME_WORDS + 1)}


@pytest.mark.parametrize("lang", LANGUAGES)
def test_every_language_has_every_field(lang):
    assert list(FIELDS[lang]) == list(LIMITS)
    assert FIELDS[lang]["name"] == TEXTS["title"][lang]


@pytest.mark.parametrize(("lang", "field"), EVERY)
def test_a_field_fits_the_console(lang, field):
    text = FIELDS[lang][field]
    least, most = LIMITS[field]
    assert least <= len(text) <= most, f"{lang}.{field}: {len(text)} знаков"
    assert text == text.strip() and text[0].isupper()
    assert not REFUSED.search(text)


@pytest.mark.parametrize("lang", LANGUAGES)
def test_texts_are_not_repeated(lang):
    for one, two in combinations(LIMITS, 2):
        assert not runs_of_words(FIELDS[lang][one]) & runs_of_words(FIELDS[lang][two]), f"{lang}: {one} и {two}"
    for field in ("short", "search"):
        assert TEXTS["title"][lang].lower() not in FIELDS[lang][field].lower()


@pytest.mark.parametrize("lang", LANGUAGES)
def test_text_for_search_engines(lang):
    text = FIELDS[lang]["search"]
    assert not set(text) & set("(=/\\+_\n")
    assert text.endswith((".", "!", "։"))


@pytest.mark.parametrize("lang", LANGUAGES)
def test_the_card_tells_the_truth(lang):
    """Новый персонаж или карта — повод обновить и карточку."""
    about = FIELDS[lang]["about"]
    assert [int(n) for n in re.findall(r"^• (\d+) ", about, re.M)] == [len(all_maps()), len(all_characters())]
    assert [c.name[lang] for c in all_characters() if c.name[lang] not in about] == []
    # названия карт длиннее («Каскад вечером»), поэтому сверяем места, из которых они сложены
    assert [p.name[lang] for p in all_places() if p.name[lang].casefold() not in about.casefold()] == []


def test_tags_and_keywords():
    tags = COMMON["tags"].split(", ")
    assert len(tags) == len(set(tags)) <= 20
    keywords = COMMON["keywords"]
    assert len(keywords) <= 100
    assert keywords == keywords.lower()
    assert not any(REFUSED.search(text) for text in COMMON.values())


def test_words_for_the_moderators():
    assert set(SENDING) == {"comment", "reason"}
    assert len(SENDING["comment"]) <= 2048
