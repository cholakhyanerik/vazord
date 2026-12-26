"""Ծիրան (Абрикос) — уличный кот с Площади Республики."""

from ..model import ball, box, tube
from . import Bone, Character, Gear, Move, Talent
from ._gear import GOLD, GOLD_DARK, bag, helmet, shoe, spoiler, winged_shoe

FUR = "#f4a259"
STRIPE = "#d9742f"
CREAM = "#fff0d9"
SCARF = "#c8203f"
SCARF_DARK = "#a01530"
INK = "#2a1a1f"
PINK = "#f28b8b"


def leg(name: str, x: float, z: float, phase: float, front: bool) -> Bone:
    tucked = 55 if front else -60
    return Bone(
        name,
        (x, 0.46, z),
        (
            tube(0.2, 0.42, 0.2, 0, -0.4, 0, FUR, taper=1.15),
            tube(0.215, 0.06, 0.215, 0, -0.2, 0, STRIPE),
            ball(0.25, 0.16, 0.32, 0, -0.46, 0.04, CREAM),
        ),
        {
            "run": (Move("rx", 0, 52, 1, phase),),
            "jump": (Move("rx", -tucked),),
            "slide": (Move("rx", -tucked * 1.45), Move("y", -0.1)),
            "fall": (Move("rx", -tucked * 1.5), Move("rz", 25 if x > 0 else -25)),
        },
    )


def tail(name: str, parent: str, at, colors: tuple[str, str], phase: float, base: float) -> Bone:
    lower, upper = colors
    return Bone(
        name,
        at,
        (
            tube(0.17, 0.17, 0.17, 0, 0, 0, lower),
            tube(0.17, 0.17, 0.17, 0, 0.15, 0, upper),
            ball(0.17, 0.17, 0.17, 0, 0.23, 0, upper),
        ),
        {
            "idle": (Move("rx", base), Move("rz", 0, 14, 0.5, phase)),
            "run": (Move("rx", base, 6, 1, phase), Move("rz", 0, 16, 1, phase)),
            "jump": (Move("rx", base - 22), Move("rz", 0, 6, 2, phase)),
            "slide": (Move("rx", base - 14), Move("rz", 0, 12, 2, phase)),
            "fall": (Move("rx", base + 10),),
        },
        parent,
    )


LEGS = {"leg_fl": -1, "leg_fr": 1, "leg_bl": -1, "leg_br": 1}
GEAR = (
    *(Gear("jump", 3, name, shoe(0.27, 0.36, 0, -0.46, 0.05)) for name in LEGS),
    *(Gear("jump", 7, name, winged_shoe(0.27, 0.36, 0, -0.46, 0.05, side)) for name, side in LEGS.items()),
    Gear("agility", 3, "body", spoiler(0.72, 0.24, -0.26)),
    Gear("agility", 7, "body", spoiler(0.86, 0.24, -0.26, big=True)),
    Gear("armor", 3, "head", helmet(0.6, 0.36, 0.56, 0.24, 0.06)),
    Gear("armor", 7, "head", helmet(0.62, 0.38, 0.58, 0.24, 0.06, knight=True)),
    Gear("luck", 3, "body", bag(0.4, -0.16, 0.02)),
    Gear(
        "luck",
        7,
        "body",
        (
            *bag(0.42, -0.2, 0.0, 1.25),
            *bag(-0.42, -0.2, 0.0, 1.25),
            # золотая цепь поверх шарфа
            tube(0.58, 0.06, 0.56, 0, 0.12, 0.37, GOLD, (62, 0, 0)),
            tube(0.22, 0.05, 0.22, 0, -0.16, 0.58, GOLD_DARK, (90, 0, 0)),
        ),
    ),
)

CHARACTER = Character(
    key="cat",
    order=1,
    gear=GEAR,
    name={"ru": "Циран", "hy": "Ծիրան", "en": "Tsiran"},
    about={
        "ru": "Кот абрикосового цвета. Живёт у поющих фонтанов.",
        "hy": "Ծիրանագույն կատու։ Ապրում է երգող շատրվանների մոտ։",
        "en": "An apricot-coloured cat who lives by the singing fountains.",
    },
    talent=Talent(
        text={
            "ru": "Магнит действует на 30 % дольше",
            "hy": "Մագնիսը գործում է 30 %-ով ավելի երկար",
            "en": "Magnet lasts 30% longer",
        },
        bonus_time={"magnet": 1.3},
    ),
    bones=(
        Bone(
            "body",
            (0, 0.62, 0),
            (
                ball(0.68, 0.62, 1.08, 0, -0.3, 0, FUR),
                ball(0.52, 0.4, 0.86, 0, -0.33, 0.06, CREAM),
                # полосы: тонкие диски чуть шире спины
                tube(0.695, 0.07, 0.6, 0, -0.01, -0.02, STRIPE, (90, 0, 0)),
                tube(0.64, 0.07, 0.56, 0, -0.02, -0.21, STRIPE, (90, 0, 0)),
                tube(0.53, 0.07, 0.46, 0, -0.03, -0.38, STRIPE, (90, 0, 0)),
                # шарф
                tube(0.54, 0.16, 0.52, 0, 0.06, 0.36, SCARF, (62, 0, 0)),
            ),
            {
                "idle": (Move("sy", 0, 0.02, 0.6),),
                "run": (Move("y", 0.05, 0.07, 2, 0.1), Move("rx", 0, 8, 1, 0.25)),
                "jump": (Move("rx", -16),),
                "slide": (Move("y", -0.24), Move("sy", -0.25), Move("sz", 0.12)),
                "fall": (Move("y", -0.3), Move("rz", 80)),
            },
        ),
        Bone(
            "head",
            (0, 0.3, 0.5),
            (
                ball(0.74, 0.64, 0.62, 0, -0.18, 0.08, FUR),
                ball(0.4, 0.26, 0.24, 0, -0.14, 0.3, CREAM),
                ball(0.09, 0.07, 0.07, 0, 0.03, 0.4, PINK),
                # глаза
                ball(0.15, 0.19, 0.1, -0.17, 0.07, 0.32, "#ffffff"),
                ball(0.15, 0.19, 0.1, 0.17, 0.07, 0.32, "#ffffff"),
                ball(0.1, 0.14, 0.07, -0.155, 0.085, 0.36, INK),
                ball(0.1, 0.14, 0.07, 0.155, 0.085, 0.36, INK),
                ball(0.04, 0.05, 0.03, -0.135, 0.15, 0.39, "#ffffff"),
                ball(0.04, 0.05, 0.03, 0.175, 0.15, 0.39, "#ffffff"),
                # полосы на лбу и затылке
                box(0.05, 0.03, 0.34, 0, 0.44, 0.08, STRIPE),
                box(0.05, 0.03, 0.26, -0.12, 0.42, 0.06, STRIPE, (0, 0, 12)),
                box(0.05, 0.03, 0.26, 0.12, 0.42, 0.06, STRIPE, (0, 0, -12)),
                # усы
                box(0.2, 0.015, 0.015, -0.27, 0.0, 0.34, CREAM, (0, 24, 6)),
                box(0.2, 0.015, 0.015, 0.27, 0.0, 0.34, CREAM, (0, -24, -6)),
                # уши
                tube(0.26, 0.3, 0.15, -0.23, 0.34, 0.04, FUR, (0, 0, 16), taper=0.08),
                tube(0.26, 0.3, 0.15, 0.23, 0.34, 0.04, FUR, (0, 0, -16), taper=0.08),
                tube(0.15, 0.19, 0.06, -0.23, 0.37, 0.1, PINK, (-6, 0, 16), taper=0.08),
                tube(0.15, 0.19, 0.06, 0.23, 0.37, 0.1, PINK, (-6, 0, -16), taper=0.08),
            ),
            {
                "idle": (Move("rz", 0, 5, 0.35), Move("rx", 0, 3, 0.6)),
                "run": (Move("rx", 4, 5, 1, 0.6), Move("y", 0, 0.03, 2, 0.4)),
                "jump": (Move("rx", -8),),
                "slide": (Move("y", -0.12), Move("z", 0.1), Move("rx", 6)),
                "fall": (Move("rx", 22),),
            },
            "body",
        ),
        Bone(
            "scarf",
            (0.12, 0.26, 0.24),
            (
                box(0.17, 0.05, 0.42, 0, 0, -0.2, SCARF),
                box(0.17, 0.052, 0.06, 0, 0, -0.36, CREAM),
                box(0.13, 0.045, 0.36, 0.13, 0, -0.16, SCARF_DARK, (0, 22, 0)),
            ),
            {
                "idle": (Move("rx", 6), Move("rz", -18)),
                "run": (Move("rx", 16, 14, 2), Move("rz", -10, 8, 1)),
                "jump": (Move("rx", 40, 8, 3),),
                "slide": (Move("rx", 8, 8, 3),),
            },
            "body",
        ),
        tail("tail1", "body", (0, 0.1, -0.48), (FUR, STRIPE), 0.0, -48),
        tail("tail2", "tail1", (0, 0.3, 0), (FUR, STRIPE), 0.15, 26),
        tail("tail3", "tail2", (0, 0.3, 0), (FUR, CREAM), 0.3, 24),
        leg("leg_fl", -0.2, 0.32, 0.0, True),
        leg("leg_fr", 0.2, 0.32, 0.12, True),
        leg("leg_bl", -0.2, -0.32, 0.5, False),
        leg("leg_br", 0.2, -0.32, 0.62, False),
    ),
)
