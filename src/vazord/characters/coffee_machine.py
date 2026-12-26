"""Пенка — кофемашина, которая сбежала из кофейни."""

from ..model import ball, box, tube
from . import Bone, Character, Gear, Move, Talent
from ._gear import GOLD, GOLD_DARK, STEEL, bag, shoe, spoiler, winged_shoe

TEAL, TEAL_DARK = "#1f8f8a", "#15625f"
CHROME, CHROME_DARK = "#d9e0e6", "#98a5b1"
CREAM, WOOD, COFFEE, INK = "#fff0d9", "#a8693a", "#3b2015", "#20262b"
SHOE = "#ffc021"


def leg(name: str, x: float, phase: float) -> Bone:
    return Bone(
        name,
        (x, 0.36, 0.02),
        (
            tube(0.13, 0.28, 0.13, 0, -0.26, 0, CHROME_DARK),
            box(0.25, 0.06, 0.42, 0, -0.36, 0.06, "#ffffff"),
            ball(0.26, 0.22, 0.42, 0, -0.33, 0.06, SHOE),
        ),
        {
            "run": (Move("rx", 0, 48, 1, phase), Move("y", 0.03, 0.06, 1, phase + 0.25)),
            "jump": (Move("rx", 30 if x > 0 else -30),),
            "slide": (Move("rx", -78), Move("y", -0.06)),
            "fall": (Move("rx", -40 if x > 0 else 30),),
        },
    )


def cord(i: int) -> Bone:
    """Провод с вилкой вместо хвоста."""
    last = i == 4
    parts = [tube(0.075, 0.24, 0.075, 0, -0.03, 0, INK)]
    if last:
        parts += [
            box(0.2, 0.16, 0.14, 0, 0.17, 0, INK),
            tube(0.045, 0.14, 0.045, -0.05, 0.32, 0, CHROME),
            tube(0.045, 0.14, 0.045, 0.05, 0.32, 0, CHROME),
        ]
    bend = -112 if i == 0 else 17
    phase = 0.13 * i
    return Bone(
        f"cord{i}",
        (0.16, 0.16, -0.31) if i == 0 else (0, 0.2, 0),
        tuple(parts),
        {
            "idle": (Move("rx", bend), Move("rz", 0, 12, 0.5, phase)),
            "run": (Move("rx", bend + 4, 10, 2, phase), Move("rz", 0, 20, 1, phase)),
            "jump": (Move("rx", bend - 14), Move("rz", 0, 8, 2, phase)),
            "slide": (Move("rx", bend + 6), Move("rz", 0, 10, 2, phase)),
            "fall": (Move("rx", bend - 8),),
        },
        "body" if i == 0 else f"cord{i - 1}",
    )


def puff(name: str, x: float, size: float, phase: float) -> Bone:
    """Клуб пара."""
    return Bone(
        name,
        (x, 1.12, -0.16),
        (ball(size, size * 0.85, size, 0, 0, 0, "#ffffff"),),
        {
            state: (
                Move("y", 0.08, 0.1, speed, phase),
                Move("sx", -0.3, 0.3, speed, phase),
                Move("sz", -0.3, 0.3, speed, phase),
            )
            for state, speed in (("idle", 0.6), ("run", 1), ("jump", 1), ("slide", 1))
        }
        | {"fall": (Move("sx", -1), Move("sy", -1), Move("sz", -1))},
        "body",
    )


def bumper(color: str, y: float, h: float) -> tuple:
    """Обруч вокруг корпуса: четыре планки и круглые углы."""
    return (
        *(box(1.02, h, 0.07, 0, y, z, color) for z in (-0.4, 0.4)),
        *(box(0.07, h, 0.74, x, y, 0, color) for x in (-0.55, 0.55)),
        *(tube(0.12, h, 0.12, x, y, z, color) for x in (-0.53, 0.53) for z in (-0.39, 0.39)),
    )


def jar(x: float) -> tuple:
    """Банка с драмами: чаевые."""
    return (
        tube(0.24, 0.26, 0.24, x, 1.05, -0.14, "#cfe8ee"),
        *(tube(0.2, 0.05, 0.2, x, 1.07 + 0.06 * i, -0.14, (GOLD, GOLD_DARK)[i % 2], (4 * i, 0, 3)) for i in range(4)),
        tube(0.16, 0.03, 0.16, x + 0.02, 1.3, -0.14, GOLD, (70, 0, 0)),
    )


LEGS = {"leg_l": -1, "leg_r": 1}
GEAR = (
    *(Gear("jump", 3, name, shoe(0.28, 0.46, 0, -0.36, 0.06)) for name in LEGS),
    *(Gear("jump", 7, name, winged_shoe(0.28, 0.46, 0, -0.36, 0.06, side)) for name, side in LEGS.items()),
    Gear("agility", 3, "body", spoiler(1.0, 1.04, -0.3)),
    Gear("agility", 7, "body", spoiler(1.16, 1.04, -0.3, big=True)),
    Gear("armor", 3, "body", bumper("#2b2b31", 0.03, 0.1)),
    Gear("armor", 7, "body", (*bumper(STEEL, 0.02, 0.13), *bumper(GOLD, 0.58, 0.07), *bumper(STEEL, 0.98, 0.1))),
    Gear("luck", 3, "body", jar(-0.36)),
    Gear("luck", 7, "body", (*jar(-0.36), *jar(0.36), *bag(-0.62, 0.3, 0.0, 1.2), *bag(0.62, 0.3, 0.0, 1.2))),
)

CHARACTER = Character(
    key="coffee_machine",
    order=2,
    gear=GEAR,
    upkeep=1.3,
    price=600,
    name={"ru": "Пенка", "hy": "Փրփուր", "en": "Crema"},
    about={
        "ru": "Кофемашина, сбежавшая с Северного проспекта. Никогда не спит.",
        "hy": "Սրճեփ, որ փախել է Հյուսիսային պողոտայից։ Երբեք չի քնում։",
        "en": "A coffee machine on the run from Northern Avenue. Never sleeps.",
    },
    talent=Talent(
        text={
            "ru": "Кофе действует на 50 % дольше",
            "hy": "Սուրճը գործում է 50 %-ով ավելի երկար",
            "en": "Coffee lasts 50% longer",
        },
        bonus_time={"coffee": 1.5},
    ),
    bones=(
        Bone(
            "body",
            (0, 0.3, 0),
            (
                # поддон, спинка, верх
                box(0.98, 0.16, 0.72, 0, 0, 0, CHROME),
                box(0.84, 0.03, 0.4, 0, 0.155, 0.14, INK),
                box(0.94, 0.62, 0.34, 0, 0.14, -0.17, TEAL),
                box(1.02, 0.36, 0.72, 0, 0.66, 0, TEAL),
                box(1.05, 0.06, 0.75, 0, 0.64, 0, CHROME),
                box(1.05, 0.06, 0.75, 0, 1.0, 0, CHROME),
                # лицо
                ball(0.24, 0.27, 0.1, -0.2, 0.71, 0.35, "#ffffff"),
                ball(0.24, 0.27, 0.1, 0.2, 0.71, 0.35, "#ffffff"),
                ball(0.12, 0.16, 0.07, -0.18, 0.745, 0.39, INK),
                ball(0.12, 0.16, 0.07, 0.18, 0.745, 0.39, INK),
                ball(0.045, 0.06, 0.03, -0.155, 0.83, 0.42, "#ffffff"),
                ball(0.045, 0.06, 0.03, 0.205, 0.83, 0.42, "#ffffff"),
                # рожок с деревянной ручкой — как нос
                tube(0.26, 0.1, 0.26, 0, 0.55, 0.24, CHROME_DARK),
                tube(0.075, 0.34, 0.075, 0, 0.4, 0.46, WOOD, (78, 0, 0)),
                # чашка с кофе
                tube(0.2, 0.17, 0.2, 0, 0.18, 0.22, CREAM, taper=1.25),
                tube(0.21, 0.02, 0.21, 0, 0.335, 0.22, COFFEE),
                # задняя стенка: решётка и винты
                box(0.62, 0.05, 0.03, 0, 0.34, -0.345, TEAL_DARK),
                box(0.62, 0.05, 0.03, 0, 0.45, -0.345, TEAL_DARK),
                box(0.62, 0.05, 0.03, 0, 0.56, -0.345, TEAL_DARK),
                box(0.5, 0.2, 0.03, 0, 0.74, -0.365, CREAM),
                ball(0.16, 0.13, 0.04, -0.1, 0.78, -0.38, COFFEE, (0, 0, 30)),
                ball(0.16, 0.13, 0.04, 0.1, 0.78, -0.38, COFFEE, (0, 0, 30)),
                # паровая трубка
                tube(0.05, 0.42, 0.05, 0.47, 0.28, 0.3, CHROME, (0, 0, -8)),
                ball(0.1, 0.1, 0.1, 0.44, 0.24, 0.3, INK),
            ),
            {
                "idle": (Move("rz", 0, 2.5, 0.5), Move("sy", 0, 0.02, 1)),
                "run": (Move("y", 0.05, 0.06, 2, 0.1), Move("rz", 0, 7, 1), Move("sy", 0, 0.05, 2, 0.35)),
                "jump": (Move("sy", 0.12), Move("sx", -0.06), Move("rx", -12)),
                "slide": (Move("y", -0.22), Move("sy", -0.42), Move("sx", 0.12), Move("rx", -6)),
                "fall": (Move("rx", -82), Move("y", 0.14), Move("z", 0.3)),
            },
        ),
        Bone(
            "cups",
            (0, 1.05, 0.12),
            tuple(
                part
                for x, color in ((-0.3, CREAM), (0.0, "#ffffff"), (0.3, "#e0342f"))
                for part in (
                    tube(0.19, 0.15, 0.19, x, 0, 0, color, taper=1.3),
                    tube(0.19, 0.15, 0.19, x, 0.1, 0, color, taper=1.3),
                )
            ),
            {
                "idle": (Move("y", 0, 0.004, 3),),
                "run": (Move("y", 0.02, 0.025, 4), Move("rz", 0, 3, 3)),
                "jump": (Move("y", 0.1),),
                "fall": (Move("y", 0.25), Move("rz", 30)),
            },
            "body",
        ),
        puff("puff1", -0.28, 0.17, 0.0),
        puff("puff2", 0.05, 0.22, 0.35),
        puff("puff3", 0.32, 0.15, 0.7),
        *(cord(i) for i in range(5)),
        leg("leg_l", -0.24, 0.0),
        leg("leg_r", 0.24, 0.5),
    ),
)
