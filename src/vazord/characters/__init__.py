"""Персонажи.

Один файл в этой папке — один персонаж. Чтобы добавить нового, положи рядом
`имя.py` с переменной `CHARACTER`. Больше ничего менять не нужно: он сам
появится в меню. Файлы, которые начинаются с `_`, игра пропускает.
"""

from dataclasses import dataclass, field
from functools import cache
from importlib import import_module
from pkgutil import iter_modules
from typing import Literal

from ..garage import LEVELS, STATS, prices
from ..model import Model, pack

type State = Literal["idle", "run", "jump", "slide", "fall"]
type Prop = Literal["x", "y", "z", "rx", "ry", "rz", "sx", "sy", "sz"]

STATES: tuple[State, ...] = ("idle", "run", "jump", "slide", "fall")


@dataclass(frozen=True, slots=True)
class Move:
    """Движение сустава: base + amp * sin(2π * (freq * шаг + phase)).

    x, y, z — сдвиг в метрах; rx, ry, rz — поворот в градусах;
    sx, sy, sz — добавка к масштабу (-0.3 значит «сжать на 30 %»).
    """

    prop: Prop
    base: float = 0.0
    amp: float = 0.0
    freq: float = 1.0
    phase: float = 0.0


@dataclass(frozen=True, slots=True)
class Bone:
    """Подвижная часть тела. `at` — точка сустава относительно родителя."""

    name: str
    at: tuple[float, float, float]
    parts: Model
    moves: dict[State, tuple[Move, ...]] = field(default_factory=dict)
    parent: str | None = None


@dataclass(frozen=True, slots=True)
class Talent:
    """Чем персонаж отличается в игре."""

    text: dict[str, str]
    bonus_time: dict[str, float] = field(default_factory=dict)  # бонус → во сколько раз дольше
    lives: int = 0  # сколько лобовых ударов прощается за забег
    slide: float = 1.0  # во сколько раз длиннее подкат


@dataclass(frozen=True, slots=True)
class Gear:
    """Снаряжение, которое появляется на персонаже, когда качество доросло до `level`.

    Вещь старшего уровня на том же суставе заменяет младшую.
    """

    stat: str  # ключ качества из vazord/garage.py
    level: int
    bone: str
    parts: Model


@dataclass(frozen=True, slots=True)
class Character:
    key: str
    name: dict[str, str]
    about: dict[str, str]
    bones: tuple[Bone, ...]
    talent: Talent
    price: int = 0  # сколько драмов собрать, чтобы открыть; 0 — доступен сразу
    order: int = 100  # место в меню
    gear: tuple[Gear, ...] = ()
    upkeep: float = 1.0  # во сколько раз дороже прокачка

    def pack(self) -> dict:
        return {
            "key": self.key,
            "name": self.name,
            "about": self.about,
            "price": self.price,
            "talent": {
                "text": self.talent.text,
                "bonusTime": self.talent.bonus_time,
                "lives": self.talent.lives,
                "slide": self.talent.slide,
            },
            "bones": [
                {
                    "name": b.name,
                    "at": b.at,
                    "parent": b.parent,
                    "parts": pack(b.parts),
                    "moves": {
                        state: [[m.prop, m.base, m.amp, m.freq, m.phase] for m in moves]
                        for state, moves in b.moves.items()
                    },
                }
                for b in self.bones
            ],
            "gear": [{"stat": g.stat, "level": g.level, "bone": g.bone, "parts": pack(g.parts)} for g in self.gear],
            "prices": prices(self.upkeep),
        }


def check(character: Character) -> None:
    """Понятная ошибка при запуске вместо пустого экрана в браузере."""
    seen: set[str] = set()
    for bone in character.bones:
        if bone.name in seen:
            raise ValueError(f"{character.key}: сустав «{bone.name}» описан дважды")
        if bone.parent is not None and bone.parent not in seen:
            raise ValueError(f"{character.key}: родитель «{bone.parent}» должен идти раньше, чем «{bone.name}»")
        if unknown := set(bone.moves) - set(STATES):
            raise ValueError(f"{character.key}: неизвестные состояния {sorted(unknown)}")
        seen.add(bone.name)
    for item in character.gear:
        if item.bone not in seen:
            raise ValueError(f"{character.key}: снаряжение висит на неизвестном суставе «{item.bone}»")
        if item.stat not in {stat.key for stat in STATS} or not 0 < item.level <= LEVELS:
            raise ValueError(f"{character.key}: снаряжение для «{item.stat}» уровня {item.level} никогда не появится")


@cache
def all_characters() -> tuple[Character, ...]:
    found = []
    for info in iter_modules(__path__):
        if info.name.startswith("_"):
            continue
        character = import_module(f"{__name__}.{info.name}").CHARACTER
        check(character)
        found.append(character)
    if not any(c.price == 0 for c in found):
        raise ValueError("Нужен хотя бы один бесплатный персонаж (price=0)")
    return tuple(sorted(found, key=lambda c: (c.order, c.key)))
