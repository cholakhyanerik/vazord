"""Усач — таракан в красных кедах."""

from ..model import Part, ball, box, tube
from . import Bone, Character, Gear, Move, Talent
from ._gear import GOLD, STEEL, bag, helmet, spoiler, winged_shoe

SHELL, SHELL_LIGHT, SHELL_DARK = "#8a4322", "#b5622f", "#5e2a16"
BELLY = "#d9a066"
SHOE, SOLE = "#e0342f", "#ffffff"
INK = "#1f1412"


def leg(name: str, side: int, z: float, phase: float) -> Bone:
    """Лапа в кеде. Бежит тройками: две с одной стороны, одна с другой."""
    x = 0.34 * side
    return Bone(
        name,
        (x, 0.42, z),
        (
            tube(0.09, 0.34, 0.09, 0.12 * side, -0.16, 0, SHELL_DARK, (0, 0, 62 * side)),
            tube(0.085, 0.32, 0.085, 0.27 * side, -0.36, 0, SHELL_DARK, (0, 0, 8 * side)),
            box(0.17, 0.05, 0.31, 0.3 * side, -0.42, 0.05, SOLE),
            ball(0.18, 0.17, 0.3, 0.3 * side, -0.39, 0.05, SHOE),
        ),
        {
            "idle": (Move("rx", 0, 3, 0.6, phase),),
            "run": (Move("rx", 0, 38, 1, phase), Move("y", 0.03, 0.05, 1, phase + 0.25)),
            "jump": (Move("rz", 26 * side), Move("rx", 0, 24, 2.5, phase)),
            "slide": (Move("rz", 34 * side), Move("y", -0.1)),
            "fall": (Move("rx", 0, 30, 2.2, phase), Move("rz", 30 * side)),
        },
        "body",
    )


def antenna(name: str, side: int) -> Bone:
    parts: list[Part] = []
    # ус из коротких звеньев, изогнутый назад
    x, y, z = 0.0, 0.0, 0.0
    for i in range(6):
        parts.append(tube(0.05 - 0.004 * i, 0.2, 0.05 - 0.004 * i, x, y, z, SHELL_DARK, (8 - 17 * i, 0, -10 * side)))
        x, y, z = x + 0.034 * side, y + 0.19 - 0.024 * i, z + 0.03 - 0.036 * i
    parts.append(ball(0.09, 0.09, 0.09, x, y, z, SHOE))
    return Bone(
        name,
        (0.13 * side, 0.2, 0.12),
        tuple(parts),
        {
            "idle": (Move("rx", 6, 9, 0.5, 0.2 * side), Move("rz", -12 * side, 6, 0.7)),
            "run": (Move("rx", -14, 13, 2, 0.12 * side), Move("rz", -14 * side, 8, 1)),
            "jump": (Move("rx", -38, 8, 3), Move("rz", -10 * side)),
            "slide": (Move("rx", -62, 6, 3), Move("rz", -16 * side)),
            "fall": (Move("rx", 26, 14, 1.6, 0.2 * side), Move("rz", -34 * side)),
        },
        "head",
    )


LEGS = {f"leg_{'l' if side < 0 else 'r'}{i}": side for side in (-1, 1) for i in (1, 2, 3)}


def spring(side: int) -> tuple[Part, ...]:
    """Пружина на голени: кеды у него и так есть."""
    return tuple(tube(0.16, 0.035, 0.16, 0.27 * side, -0.3 + 0.07 * i, 0, STEEL, (0, 0, 14 * side)) for i in range(4))


GEAR = (
    *(Gear("jump", 3, name, spring(side)) for name, side in LEGS.items()),
    *(Gear("jump", 7, name, winged_shoe(0.18, 0.32, 0.3 * side, -0.42, 0.05, side)) for name, side in LEGS.items()),
    Gear("agility", 3, "body", spoiler(0.86, 0.7, -0.42)),
    Gear("agility", 7, "body", spoiler(1.02, 0.7, -0.42, big=True)),
    Gear("armor", 3, "head", helmet(0.58, 0.34, 0.46, 0.04, -0.02)),
    Gear(
        "armor",
        7,
        "head",
        helmet(0.6, 0.36, 0.48, 0.04, -0.02, knight=True),
    ),
    # стальные накладки на надкрыльях
    Gear("armor", 7, "body", tuple(ball(0.34, 0.1, 0.42, x, 0.7, 0.02, STEEL, (0, 0, -40 * x)) for x in (-0.24, 0.24))),
    Gear("luck", 3, "body", bag(0.46, 0.22, -0.1)),
    Gear(
        "luck",
        7,
        "body",
        (
            *bag(0.48, 0.2, -0.1, 1.25),
            *bag(-0.48, 0.2, -0.1, 1.25),
            tube(0.8, 0.07, 0.54, 0, 0.48, 0.44, GOLD, (90, 0, 0)),
        ),
    ),
)

CHARACTER = Character(
    key="cockroach",
    order=3,
    gear=GEAR,
    upkeep=1.6,
    price=1500,
    name={"ru": "Усач", "hy": "Բեղավոր", "en": "Whiskers"},
    about={
        "ru": "Таракан с улицы Абовяна. Переживёт всё.",
        "hy": "Ուտիճ Աբովյան փողոցից։ Կդիմանա ամեն ինչի։",
        "en": "A cockroach from Abovyan Street. Survives anything.",
    },
    talent=Talent(
        text={
            "ru": "Первый удар за забег не считается",
            "hy": "Վազքի առաջին հարվածը չի հաշվվում",
            "en": "The first hit of each run doesn't count",
        },
        lives=1,
    ),
    bones=(
        Bone(
            "body",
            (0, 0.14, 0),
            (
                ball(0.84, 0.52, 1.36, 0, 0.2, -0.1, SHELL_DARK),
                ball(0.74, 0.36, 1.2, 0, 0.17, -0.06, BELLY),
                # надкрылья: две половины со швом
                ball(0.5, 0.48, 1.32, -0.2, 0.3, -0.16, SHELL, (0, -4, 8)),
                ball(0.5, 0.48, 1.32, 0.2, 0.3, -0.16, SHELL, (0, 4, -8)),
                ball(0.17, 0.1, 0.8, -0.26, 0.71, -0.14, SHELL_LIGHT, (0, -4, 18)),
                ball(0.17, 0.1, 0.8, 0.26, 0.71, -0.14, SHELL_LIGHT, (0, 4, -18)),
                # щиток за головой
                ball(0.76, 0.5, 0.46, 0, 0.32, 0.4, SHELL_LIGHT),
                ball(0.3, 0.06, 0.2, -0.15, 0.78, 0.38, SHELL, (0, 0, 14)),
                ball(0.3, 0.06, 0.2, 0.15, 0.78, 0.38, SHELL, (0, 0, -14)),
            ),
            {
                "idle": (Move("y", 0, 0.015, 0.6),),
                "run": (Move("y", 0.03, 0.035, 2), Move("rz", 0, 5, 1), Move("ry", 0, 4, 1, 0.25)),
                "jump": (Move("rx", -20),),
                "slide": (Move("y", -0.1), Move("sy", -0.3), Move("sx", 0.1)),
                # на спину, лапами кверху
                "fall": (Move("rz", 178), Move("y", 0.86)),
            },
        ),
        Bone(
            "head",
            (0, 0.6, 0.62),
            (
                ball(0.56, 0.5, 0.44, 0, -0.22, 0, SHELL),
                ball(0.42, 0.2, 0.2, 0, -0.18, 0.16, BELLY),
                ball(0.24, 0.29, 0.17, -0.14, -0.02, 0.16, "#ffffff"),
                ball(0.24, 0.29, 0.17, 0.14, -0.02, 0.16, "#ffffff"),
                ball(0.12, 0.16, 0.08, -0.115, 0.02, 0.235, INK),
                ball(0.12, 0.16, 0.08, 0.115, 0.02, 0.235, INK),
                ball(0.045, 0.06, 0.03, -0.09, 0.1, 0.27, "#ffffff"),
                ball(0.045, 0.06, 0.03, 0.14, 0.1, 0.27, "#ffffff"),
                # усы, за которые его так прозвали
                ball(0.27, 0.1, 0.1, -0.12, -0.09, 0.26, INK, (0, 12, 14)),
                ball(0.27, 0.1, 0.1, 0.12, -0.09, 0.26, INK, (0, -12, -14)),
            ),
            {
                "idle": (Move("rz", 0, 6, 0.35), Move("ry", 0, 8, 0.25)),
                "run": (Move("rx", 0, 5, 2, 0.3),),
                "slide": (Move("y", 0.02), Move("z", 0.06)),
            },
            "body",
        ),
        antenna("antenna_l", -1),
        antenna("antenna_r", 1),
        leg("leg_l1", -1, 0.34, 0.0),
        leg("leg_r1", 1, 0.34, 0.5),
        leg("leg_l2", -1, 0.0, 0.5),
        leg("leg_r2", 1, 0.0, 0.0),
        leg("leg_l3", -1, -0.36, 0.0),
        leg("leg_r3", 1, -0.36, 0.5),
    ),
)
