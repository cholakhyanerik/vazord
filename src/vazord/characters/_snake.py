"""Заготовка ещё одного персонажа. Переименуй файл в `snake.py`, и змея появится в меню."""

from ..model import ball, box, tube
from . import Bone, Character, Move, Talent

SKIN = "#3f9b5b"
BACK = "#f0c93a"
BELLY = "#dcefb0"
INK = "#1d2a20"
COUNT = 8


def segment(i: int) -> Bone:
    size = 0.44 - 0.045 * i
    phase = -0.13 * i
    return Bone(
        f"s{i}",
        (0, 0.26, 0.55) if i == 0 else (0, 0, -0.27),
        (
            ball(size, size, 0.44, 0, -size / 2, 0, SKIN),
            ball(size * 0.9, size * 0.8, 0.4, 0, -size / 2 - 0.01, 0.01, BELLY),
            box(size * 0.4, 0.04, 0.16, 0, size / 2 - 0.035, 0, BACK, (0, 45, 0)),
        ),
        {
            "idle": (Move("ry", 0, 14, 0.4, phase),),
            "run": (Move("ry", 0, 30, 1, phase),),
            "jump": (Move("rx", 12 if i else -30), Move("ry", 0, 10, 2, phase)),
            "slide": (Move("ry", 0, 16, 2, phase), Move("sy", -0.25 if i == 0 else 0)),
            "fall": (Move("rz", 50 if i == 0 else 12),),
        },
        None if i == 0 else f"s{i - 1}",
    )


HEAD = Bone(
    "head",
    (0, 0.2, 0.26),
    (
        ball(0.54, 0.42, 0.66, 0, -0.14, 0.1, SKIN),
        ball(0.46, 0.2, 0.58, 0, -0.15, 0.12, BELLY),
        ball(0.14, 0.17, 0.1, -0.16, 0.1, 0.27, "#ffffff"),
        ball(0.14, 0.17, 0.1, 0.16, 0.1, 0.27, "#ffffff"),
        ball(0.06, 0.13, 0.06, -0.16, 0.12, 0.31, INK),
        ball(0.06, 0.13, 0.06, 0.16, 0.12, 0.31, INK),
        box(0.05, 0.02, 0.3, 0, -0.03, 0.52, "#d92d4a"),
        tube(0.5, 0.05, 0.5, 0, 0.24, 0.02, BACK, taper=0.9),
    ),
    {"run": (Move("ry", 0, -24, 1, 0.1), Move("y", 0.04, 0.04, 2)), "idle": (Move("rz", 0, 6, 0.4),)},
    "s0",
)

CHARACTER = Character(
    key="snake",
    order=4,
    price=300,
    name={"ru": "Гюрза", "hy": "Գյուրզա", "en": "Gyurza"},
    about={
        "ru": "Спустилась с холмов посмотреть на город.",
        "hy": "Իջել է բլուրներից՝ քաղաքը տեսնելու։",
        "en": "Came down from the hills to see the city.",
    },
    talent=Talent(
        text={
            "ru": "Подкат в полтора раза длиннее",
            "hy": "Սահում է մեկուկես անգամ ավելի երկար",
            "en": "Slides 50% longer",
        },
        slide=1.5,
    ),
    bones=(segment(0), HEAD, *(segment(i) for i in range(1, COUNT))),
)
