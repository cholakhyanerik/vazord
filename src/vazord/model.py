"""Мини-конструктор 3D-моделей.

Персонажи, монеты и бонусы — это списки простых деталей. Детали описываются здесь,
на Python, а браузер только собирает и рисует их. Город и препятствия устроены иначе:
они нарисованы заранее, см. папку studio.

Договорённости:
  * единица — метр, цвет — "#rrggbb";
  * x — вправо, y — вверх, z — вперёд (лицо персонажа смотрит на +z);
  * `x` и `z` — центр детали, `y` — её низ;
  * `turn` — поворот вокруг центра детали, в градусах (x, y, z).
"""

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Literal

type Shape = Literal["box", "ball", "tube"]
type Turn = tuple[float, float, float]
type Model = tuple[Part, ...]


@dataclass(frozen=True, slots=True)
class Part:
    shape: Shape
    size: tuple[float, float, float]
    at: tuple[float, float, float]
    color: str
    turn: Turn = (0, 0, 0)
    taper: float = 1.0  # для tube: радиус верха относительно низа, 0 — конус

    def pack(self) -> list:
        """Компактный вид для браузера."""
        return [self.shape, self.color, *(round(n, 3) for n in (*self.size, *self.at, *self.turn, self.taper))]


def box(w, h, d, x=0.0, y=0.0, z=0.0, color="#ffffff", turn: Turn = (0, 0, 0)) -> Part:
    return Part("box", (w, h, d), (x, y, z), color, turn)


def ball(w, h, d, x=0.0, y=0.0, z=0.0, color="#ffffff", turn: Turn = (0, 0, 0)) -> Part:
    return Part("ball", (w, h, d), (x, y, z), color, turn)


def tube(w, h, d, x=0.0, y=0.0, z=0.0, color="#ffffff", turn: Turn = (0, 0, 0), taper=1.0) -> Part:
    return Part("tube", (w, h, d), (x, y, z), color, turn, taper)


def pack(parts: Iterable[Part]) -> list[list]:
    return [p.pack() for p in parts]
