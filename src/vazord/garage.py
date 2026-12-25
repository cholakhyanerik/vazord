"""Прокачка персонажа. У каждого персонажа свои уровни, как у машин в гараже.

У качества есть список значений по уровням: браузер просто берёт нужное.
Снаряжение, которое появляется на персонаже, описано в файле самого персонажа.
"""

from dataclasses import dataclass

from .rules import RULES

LEVELS = 10
FIRST_PRICE = 40  # драмов за первый уровень
PRICE_GROWTH = 1.42  # во сколько раз дороже каждый следующий


@dataclass(frozen=True, slots=True)
class Stat:
    key: str
    name: dict[str, str]
    show: dict[str, str]  # как показать значение: {n} заменится на число
    values: tuple[float, ...]  # от нулевого уровня до последнего
    digits: int = 1  # знаков после запятой на экране
    lives_at: tuple[int, ...] = ()  # уровни, которые прощают ещё один лобовой удар

    def pack(self) -> dict:
        return {
            "key": self.key,
            "name": self.name,
            "show": self.show,
            "values": self.values,
            "digits": self.digits,
            "livesAt": self.lives_at,
        }


def texts(ru: str, hy: str, en: str) -> dict[str, str]:
    return {"ru": ru, "hy": hy, "en": en}


def climb(start: float, end: float) -> tuple[float, ...]:
    """Ровная лесенка от start до end."""
    return tuple(round(start + (end - start) * i / LEVELS, 3) for i in range(LEVELS + 1))


STATS = (
    Stat(
        "jump",
        texts("Прыжок", "Ցատկ", "Jump"),
        texts("высота {n} м", "բարձրություն՝ {n} մ", "height {n} m"),
        climb(RULES["jumpHeight"], 3.3),  # примерно с 2,5 м можно запрыгнуть на крышу троллейбуса
        digits=2,
    ),
    Stat(
        "agility",
        texts("Манёвр", "Ճարպկություն", "Agility"),
        texts("полоса за {n} с", "գոտին՝ {n} վ-ում", "a lane in {n} s"),
        climb(RULES["laneTime"], 0.09),
        digits=3,
    ),
    Stat(
        "armor",
        texts("Защита", "Վահան", "Armour"),
        texts("оправится за {n} с", "ուշքի կգա՝ {n} վ", "recovers in {n} s"),
        climb(RULES["stumbleTime"], 2.0),
        lives_at=(5, 10),
    ),
    Stat(
        "luck",
        texts("Кошелёк", "Քսակ", "Purse"),
        texts("монета даёт {n} ֏", "մետաղադրամը՝ {n} ֏", "a coin is worth {n} ֏"),
        climb(1.0, 1.5),
        digits=2,
    ),
)


def prices(factor: float = 1.0) -> tuple[int, ...]:
    """Цены уровней, округлённые до десятков."""
    return tuple(round(FIRST_PRICE * factor * PRICE_GROWTH**i / 10) * 10 for i in range(LEVELS))
