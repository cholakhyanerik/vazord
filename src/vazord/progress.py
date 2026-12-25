"""Награды: то, ради чего хочется вернуться. Все суммы — в драмах.

Правила честные и заранее известные: награда всегда названа до того, как игрок
что-то сделал, случайных призов нет, пропущенный день ничего не отнимает.
"""

from dataclasses import dataclass
from typing import Literal

type Kind = Literal["runCoins", "distance", "jumps", "slides", "roof", "bonuses", "reach", "runs"]

# Подарок раз в день. Пропустил день — продолжаешь с того же места.
DAILY_GIFTS = (50, 75, 100, 150, 200, 300, 600)

# Что считается за один забег, а не копится за день
PER_RUN: tuple[Kind, ...] = ("runCoins", "reach")


@dataclass(frozen=True, slots=True)
class Mission:
    kind: Kind
    goal: int
    reward: int
    text: dict[str, str]  # {n} заменится на goal
    map: str = ""  # пусто — засчитывается на любой карте

    def pack(self) -> dict:
        return {
            "id": f"{self.kind}-{self.goal}",
            "kind": self.kind,
            "goal": self.goal,
            "reward": self.reward,
            "perRun": self.kind in PER_RUN,
            "text": self.text,
            "map": self.map,
        }


def texts(ru: str, hy: str, en: str) -> dict[str, str]:
    return {"ru": ru, "hy": hy, "en": en}


COINS = texts("Собери {n} драмов за один забег", "Մեկ վազքում հավաքիր {n} դրամ", "Collect {n} drams in one run")
DISTANCE = texts("Пробеги {n} м", "Վազիր {n} մ", "Run {n} m")
JUMPS = texts("Прыгни {n} раз", "Ցատկիր {n} անգամ", "Jump {n} times")
SLIDES = texts("Сделай {n} подкатов", "Սահիր {n} անգամ", "Slide {n} times")
ROOF = texts(
    "Пробеги {n} м по крышам троллейбусов", "Վազիր {n} մ տրոլեյբուսների տանիքներով", "Run {n} m on trolleybus roofs"
)
BONUSES = texts("Подбери {n} бонусов", "Վերցրու {n} բոնուս", "Pick up {n} bonuses")
RUNS = texts("Сделай {n} забегов", "Վազիր {n} անգամ", "Finish {n} runs")


def reach(goal: int, reward: int, ru: str, hy: str, en: str) -> Mission:
    """Добежать до места. Считается от старта карты «Весь центр»."""
    text = texts(
        f"Карта «Весь центр»: добеги до {ru} за один забег",
        f"«Ամբողջ կենտրոնը» քարտեզ՝ մեկ վազքում հասիր {hy}",
        f"City centre map: reach {en} in one run",
    )
    return Mission("reach", goal, reward, text, map="centre")


# Каждый день — по одному заданию из каждой группы: лёгкое, среднее, трудное.
# У всех игроков в один день задания одинаковые.
MISSIONS: tuple[tuple[Mission, ...], ...] = (
    (
        Mission("runs", 5, 80, RUNS),
        Mission("jumps", 40, 80, JUMPS),
        Mission("slides", 25, 80, SLIDES),
        Mission("runCoins", 60, 80, COINS),
        Mission("distance", 1500, 80, DISTANCE),
    ),
    (
        reach(480, 130, "Оперы", "Օպերա", "the Opera"),
        Mission("bonuses", 8, 130, BONUSES),
        Mission("runCoins", 130, 130, COINS),
        Mission("distance", 3000, 130, DISTANCE),
        Mission("roof", 60, 130, ROOF),
    ),
    (
        reach(960, 220, "Северного проспекта", "Հյուսիսային պողոտա", "Northern Avenue"),
        Mission("runCoins", 250, 220, COINS),
        Mission("distance", 6000, 220, DISTANCE),
        Mission("roof", 150, 220, ROOF),
        Mission("jumps", 150, 220, JUMPS),
    ),
)
ALL_MISSIONS_REWARD = 200


@dataclass(frozen=True, slots=True)
class Word:
    """Слово дня: буквы лежат на дороге, собирать их нужно по порядку."""

    letters: str
    meaning: dict[str, str]


WORDS = (
    Word("ԵՐԵՎԱՆ", texts("Ереван", "մայրաքաղաքը", "Yerevan")),
    Word("ԾԻՐԱՆ", texts("абрикос", "միրգ", "apricot")),
    Word("ԱՐԱՐԱՏ", texts("Арарат", "լեռը", "Ararat")),
    Word("ԼԱՎԱՇ", texts("лаваш", "հացը", "lavash")),
    Word("ՍՈՒՐՃ", texts("кофе", "խմիչքը", "coffee")),
    Word("ԿԱՍԿԱԴ", texts("Каскад", "աստիճանները", "Cascade")),
    Word("ՆՈՒՌ", texts("гранат", "միրգ", "pomegranate")),
    Word("ՍԵՎԱՆ", texts("Севан", "լիճը", "Sevan")),
    Word("ԴՈՒԴՈՒԿ", texts("дудук", "նվագարանը", "duduk")),
    Word("ՏՈՒՖ", texts("туф", "քարը", "tuff stone")),
    Word("ԽԱՂՈՂ", texts("виноград", "միրգ", "grapes")),
    Word("ԳԱՐՈՒՆ", texts("весна", "տարվա եղանակը", "spring")),
)
WORD_REWARD = 250
LETTER_EVERY = 170  # метров между буквами

# Прокачка бонусов: каждый уровень добавляет секунды. Прокачка персонажей — в garage.py
UPGRADE_PRICES = (150, 300, 600, 1000, 1600)
UPGRADE_SECONDS = 1.5

# Второй шанс после удара: цена растёт с каждым разом за забег
REVIVE_PRICES = (100, 250, 500)

# Реклама. mode: "demo" — заглушка, "off" — кнопок рекламы нет.
# Настоящий поставщик подключается в static/js/ads.js.
ADS = {
    "mode": "demo",
    "gift": 60,  # драмов за просмотр в окне подарков
    "giftsPerDay": 3,
    "demoSeconds": 5,
}


def progress_content(ads_mode: str) -> dict:
    return {
        "gifts": DAILY_GIFTS,
        "missions": [[m.pack() for m in group] for group in MISSIONS],
        "allMissions": ALL_MISSIONS_REWARD,
        "words": [{"letters": w.letters, "meaning": w.meaning} for w in WORDS],
        "wordReward": WORD_REWARD,
        "letterEvery": LETTER_EVERY,
        "upgradePrices": UPGRADE_PRICES,
        "upgradeSeconds": UPGRADE_SECONDS,
        "revivePrices": REVIVE_PRICES,
        "ads": ADS | {"mode": ads_mode},
    }
