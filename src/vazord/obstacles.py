"""Препятствия, монеты и бонусы.

rule говорит, как пройти препятствие:
  low  — перепрыгнуть, high — проскользнуть под ним,
  wall — обойти (сверху можно бежать, если туда попасть), ramp — заезд наверх.
`top` и `bottom` — границы по высоте, `length` — вдоль дороги, в метрах.
Сами модели нарисованы в studio/things.py, здесь их размеры для игры.
Передний край модели — z = 0, назад она уходит в минус.
"""

from dataclasses import dataclass
from typing import Literal

from .model import Part, ball, box, tube

type Rule = Literal["low", "high", "wall", "ramp"]

BUS_TOP = 2.7


@dataclass(frozen=True, slots=True)
class Obstacle:
    key: str
    cell: str  # буква в узорах дороги, см. patterns.py
    rule: Rule
    top: float
    length: float
    bottom: float = 0.0

    def pack(self) -> dict:
        return {
            "key": self.key,
            "cell": self.cell,
            "rule": self.rule,
            "top": self.top,
            "bottom": self.bottom,
            "length": self.length,
        }


OBSTACLES = (
    Obstacle("pulpulak", "L", "low", 0.95, 0.9),
    Obstacle("melons", "L", "low", 0.95, 0.9),
    Obstacle("roadworks", "L", "low", 0.95, 0.6),
    Obstacle("laundry", "H", "high", 2.7, 0.4, bottom=1.1),
    Obstacle("vine", "H", "high", 2.7, 1.1, bottom=1.1),
    Obstacle("marshrutka", "V", "wall", 2.25, 5.5),
    Obstacle("trolleybus", "B", "wall", BUS_TOP, 12.0),
    Obstacle("scaffold", "R", "ramp", BUS_TOP, 6.0),
)

GOLD, GOLD_DARK = "#ffc933", "#d08a12"


def coin() -> tuple[Part, ...]:
    """Монета со знаком драма ֏. Знак выбит с двух сторон, чтобы сзади не читался зеркально."""
    parts = [
        tube(0.62, 0.09, 0.62, 0, -0.045, 0, GOLD, (90, 0, 0)),
        tube(0.5, 0.1, 0.5, 0, -0.05, 0, "#ffdf73", (90, 0, 0)),
    ]
    # штрихи знака: x, y (низ), ширина, высота, наклон
    strokes = (
        (0.055, -0.17, 0.05, 0.28, 0),  # длинная правая ножка
        (0.03, 0.095, 0.05, 0.07, 40),  # дуга сверху
        (-0.035, 0.125, 0.09, 0.045, 0),
        (-0.095, 0.085, 0.05, 0.08, -35),
        (-0.115, 0.0, 0.05, 0.1, 0),  # короткая левая ножка
        (0.06, -0.035, 0.22, 0.035, 0),  # две черты
        (0.06, -0.1, 0.22, 0.035, 0),
    )
    for face in (1, -1):
        parts += [
            box(w, h, 0.02, x * face, y, 0.052 * face, GOLD_DARK, (0, 0, turn * face)) for x, y, w, h, turn in strokes
        ]
    return tuple(parts)


COIN = coin()

POWERUPS = {
    # притягивает монеты
    "magnet": (
        box(0.2, 0.42, 0.18, -0.24, -0.3, 0, "#e0342f"),
        box(0.2, 0.42, 0.18, 0.24, -0.3, 0, "#e0342f"),
        box(0.2, 0.16, 0.185, -0.24, -0.42, 0, "#f1f3f5"),
        box(0.2, 0.16, 0.185, 0.24, -0.42, 0, "#f1f3f5"),
        box(0.36, 0.2, 0.18, 0, 0.18, 0, "#e0342f"),
        box(0.24, 0.2, 0.18, -0.2, 0.12, 0, "#e0342f", (0, 0, 42)),
        box(0.24, 0.2, 0.18, 0.2, 0.12, 0, "#e0342f", (0, 0, -42)),
    ),
    # джезва с кофе: очки ×2
    "coffee": (
        tube(0.56, 0.4, 0.56, 0, -0.36, 0, "#b8682f", taper=0.68),
        tube(0.4, 0.14, 0.4, 0, 0.03, 0, "#d98a48", taper=1.22),
        tube(0.44, 0.04, 0.44, 0, 0.14, 0, "#3b2015"),
        box(0.62, 0.07, 0.09, 0.42, 0.1, 0, "#4a2c1c", (0, 0, 18)),
        ball(0.12, 0.2, 0.12, -0.05, 0.24, 0, "#ffffff"),
        ball(0.09, 0.16, 0.09, 0.06, 0.4, 0, "#ffffff"),
    ),
    # лаваш-самолёт: спасает от одного столкновения
    "lavash": (
        box(1.0, 0.05, 0.62, 0, -0.02, 0, "#f3dcae", (20, 0, 0)),
        ball(0.18, 0.07, 0.14, -0.28, 0.0, 0.1, "#d9a55f", (20, 0, 0)),
        ball(0.22, 0.07, 0.16, 0.12, 0.02, -0.08, "#d9a55f", (20, 0, 0)),
        ball(0.14, 0.07, 0.12, 0.34, -0.02, 0.14, "#c98f49", (20, 0, 0)),
        ball(0.14, 0.07, 0.12, -0.1, 0.05, -0.2, "#c98f49", (20, 0, 0)),
    ),
}

# Лаваш под лапами, пока действует защита
LAVASH_BOARD = (
    box(1.25, 0.06, 1.7, 0, 0.02, 0, "#f3dcae"),
    box(1.05, 0.06, 0.2, 0, 0.05, 0.9, "#f3dcae", (-24, 0, 0)),
    ball(0.3, 0.05, 0.26, -0.36, 0.05, 0.4, "#d9a55f"),
    ball(0.34, 0.05, 0.3, 0.3, 0.05, -0.1, "#d9a55f"),
    ball(0.24, 0.05, 0.22, -0.2, 0.05, -0.5, "#c98f49"),
    ball(0.2, 0.05, 0.2, 0.4, 0.05, 0.6, "#c98f49"),
)


def record_line() -> tuple[Part, ...]:
    """Клетчатая черта поперёк дороги: здесь закончился самый дальний забег."""
    parts = []
    for i in range(16):
        for k in range(2):
            color = ("#2a1a1f", "#ffffff")[(i + k) % 2]
            parts.append(box(0.475, 0.014, 0.5, -3.56 + 0.475 * i, 0.004, -0.25 - 0.5 * k, color))
    for side in (-1, 1):
        parts += [
            tube(0.1, 3.4, 0.1, 4.2 * side, 0.1, -0.5, "#ffffff"),
            ball(0.24, 0.24, 0.24, 4.2 * side, 3.45, -0.5, GOLD),
            box(1.1, 0.7, 0.05, 4.8 * side, 2.65, -0.5, "#c8203f"),
            box(0.5, 0.1, 0.06, 4.8 * side, 2.95, -0.5, GOLD),
        ]
    return tuple(parts)


RECORD_LINE = record_line()
