"""Снаряжение, общее для всех: кеды, спойлер, шлем, сумка с драмами."""

from ..model import Part, ball, box, tube

RED, BLUE, WHITE = "#e0342f", "#2563c9", "#ffffff"
GOLD, GOLD_DARK = "#ffc933", "#c98a12"
STEEL, STEEL_DARK = "#cdd6de", "#7f8c99"
LEATHER, LEATHER_DARK = "#8a5230", "#5e3620"
INK = "#2a1a1f"


def shoe(w: float, d: float, x: float, y: float, z: float) -> tuple[Part, ...]:
    """Кед поверх лапы: y — подошва."""
    return (
        box(w * 0.8, 0.06, d * 0.94, x, y, z, WHITE),
        ball(w * 1.08, 0.21, d * 1.06, x, y + 0.02, z, RED),
        box(w * 0.5, 0.03, d * 0.3, x, y + 0.2, z + d * 0.05, WHITE),
    )


def winged_shoe(w: float, d: float, x: float, y: float, z: float, side: int) -> tuple[Part, ...]:
    """Золотой кед с крылышком на внешней стороне."""
    out = x + side * w * 0.6
    return (
        box(w * 0.84, 0.07, d * 0.98, x, y, z, WHITE),
        ball(w * 1.12, 0.23, d * 1.1, x, y + 0.02, z, GOLD),
        *(
            ball(
                0.05,
                0.12,
                0.3 - 0.06 * i,
                out + side * 0.02 * i,
                y + 0.12 + 0.09 * i,
                z - 0.14 - 0.03 * i,
                WHITE,
                (38, 0, 0),
            )
            for i in range(3)
        ),
    )


def spoiler(w: float, y: float, z: float, big: bool = False) -> tuple[Part, ...]:
    """Антикрыло: y — спина под стойками."""
    color, edge = (GOLD, INK) if big else (BLUE, WHITE)
    rise = 0.34 if big else 0.24
    parts = [box(0.05, rise, 0.1, side * w * 0.28, y, z, INK) for side in (-1, 1)]
    parts += [
        box(w, 0.05, 0.24, 0, y + rise, z, color, (-10, 0, 0)),
        box(w * 1.01, 0.055, 0.05, 0, y + rise + 0.015, z - 0.1, edge, (-10, 0, 0)),
        *(box(0.05, 0.2, 0.3, side * w / 2, y + rise - 0.07, z, edge) for side in (-1, 1)),
    ]
    if big:
        parts += [
            box(w * 0.86, 0.045, 0.2, 0, y + rise + 0.17, z - 0.03, color, (-14, 0, 0)),
            *(box(0.05, 0.2, 0.22, side * w * 0.43, y + rise + 0.03, z - 0.03, edge) for side in (-1, 1)),
        ]
    return tuple(parts)


def helmet(w: float, h: float, d: float, y: float, z: float, knight: bool = False) -> tuple[Part, ...]:
    """Шлем-купол. Сначала велосипедный, потом рыцарский с гребнем."""
    if knight:
        return (
            ball(w, h, d, 0, y, z, STEEL),
            tube(w * 1.04, 0.07, d * 1.04, 0, y + h * 0.42, z, GOLD),
            box(0.06, h * 0.55, d * 0.96, 0, y + h * 0.5, z, GOLD),
            *(ball(0.13, 0.24, 0.26, 0, y + h * 0.9 - 0.05 * i * i * 0.6, z + 0.14 - 0.17 * i, RED) for i in range(4)),
        )
    return (
        ball(w, h, d, 0, y, z, BLUE),
        tube(w * 1.02, 0.06, d * 1.02, 0, y + h * 0.42, z, WHITE),
        # полосы — тонкие купола чуть больше самого шлема
        ball(0.09, h * 1.04, d * 1.04, 0, y, z, WHITE),
    )


def bag(x: float, y: float, z: float, size: float = 1.0) -> tuple[Part, ...]:
    """Сумка на боку, из неё выглядывают драмы. Лицевая сторона — наружу по x."""
    side = 1 if x > 0 else -1
    k = size
    return (
        box(0.15 * k, 0.26 * k, 0.32 * k, x, y, z, LEATHER),
        box(0.17 * k, 0.12 * k, 0.34 * k, x, y + 0.15 * k, z, LEATHER_DARK),
        tube(0.12 * k, 0.03, 0.12 * k, x + side * 0.09 * k, y + 0.12 * k, z, GOLD, (0, 0, 90)),
        tube(0.17 * k, 0.03, 0.17 * k, x, y + 0.24 * k, z + 0.07 * k, GOLD, (0, 0, 90)),
        tube(0.17 * k, 0.03, 0.17 * k, x + 0.01, y + 0.27 * k, z - 0.06 * k, GOLD_DARK, (0, 0, 90)),
    )
