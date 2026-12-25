"""Места Еревана, через которые идёт маршрут. Одно место — один файл с переменной `PLACE`.

Здания и вещи нарисованы заранее (папка `studio`), здесь только их имена и где они стоят.
Какие места входят в какую карту, решает `maps.py`.
"""

from dataclasses import dataclass
from functools import cache

WALL = 11.3  # м от середины улицы до фасадов: на таком расстоянии на них считался свет


@dataclass(frozen=True, slots=True)
class Block:
    """Дом у дороги. Свет на нём посчитан для одной стороны улицы, поэтому сторону менять нельзя."""

    model: str
    side: int  # -1 слева, 1 справа
    width: float  # сколько метров улицы занимает


@dataclass(frozen=True, slots=True)
class Landmark:
    side: int
    at: float  # где внутри места: 0 — начало, 1 — конец
    model: str
    width: float
    setback: float = 0.0  # насколько отодвинут от линии домов


@dataclass(frozen=True, slots=True)
class Prop:
    """Дерево, фонарь или скамейка на тротуаре."""

    model: str
    off: float = 0.9  # м от бордюра
    tree: bool = False


@dataclass(frozen=True, slots=True)
class Place:
    key: str
    name: dict[str, str]
    road: str  # покрытие дороги и тротуара: static/city/ground
    walk: str
    blocks: tuple[Block, ...]
    landmarks: tuple[Landmark, ...]
    left: tuple[Prop, ...]  # что стоит вдоль тротуара, по порядку
    right: tuple[Prop, ...]
    cars: tuple[str, ...] = ()  # припаркованные машины: есть машины — есть и полоса для них
    length: float = 480.0

    def pack(self) -> dict:
        def props(row: tuple[Prop, ...]) -> list[dict]:
            return [{"model": p.model, "off": p.off, "tree": p.tree} for p in row]

        return {
            "key": self.key,
            "name": self.name,
            "length": self.length,
            "road": self.road,
            "walk": self.walk,
            "wall": WALL,
            "blocks": [{"model": b.model, "side": b.side, "width": b.width} for b in self.blocks],
            "landmarks": [
                {"side": m.side, "at": m.at, "model": m.model, "width": m.width, "setback": m.setback}
                for m in self.landmarks
            ],
            "left": props(self.left),
            "right": props(self.right),
            "cars": list(self.cars),
        }


@cache
def all_places() -> tuple[Place, ...]:
    from . import cascade, mashtots, northern_avenue, opera, republic_square

    return (cascade.PLACE, opera.PLACE, northern_avenue.PLACE, republic_square.PLACE, mashtots.PLACE)
