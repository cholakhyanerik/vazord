"""Узоры дороги: что стоит на трёх полосах.

Узор читается сверху вниз — в том порядке, в котором бежит персонаж.
Три знака в строке — левая, средняя и правая полосы:

    .  пусто
    L  низкое препятствие, надо прыгать
    H  висит сверху, надо скользить
    V  маршрутка стоит
    M  маршрутка едет навстречу (за ней должны быть две пустые клетки)
    B  троллейбус
    R  помост + троллейбус: можно забежать на крышу

Правила проверяются при запуске: непроходимый узор в игру не попадёт.
"""

from dataclasses import dataclass
from itertools import product

LANES = range(3)
LONG = "BR"  # длинные: сбоку в них не войти, пока не кончатся
type Route = tuple[int, ...]


@dataclass(frozen=True, slots=True)
class Pattern:
    level: int  # с какого уровня сложности появляется (0 — с самого старта)
    rows: tuple[str, ...]
    routes: tuple[Route, ...]  # все проходы: полоса на каждом ряду

    def pack(self) -> dict:
        return {"level": self.level, "rows": self.rows, "routes": self.routes}


def routes_through(rows: tuple[str, ...]) -> tuple[Route, ...]:
    """Все способы пройти узор, меняя не больше одной полосы за ряд."""

    def step_ok(i: int, a: int, b: int, on_roof: bool) -> bool:
        cell = rows[i][b]
        if a == b:
            return cell in (".LHRB" if on_roof else ".LHR")
        # вбок: соседняя полоса должна освободиться раньше следующего ряда,
        # а после спуска с крыши нужно место, чтобы приземлиться
        return cell in ("." if on_roof else ".LHR") and rows[i - 1][b] not in LONG

    found = []
    for route in product(LANES, repeat=len(rows)):
        roof = rows[0][route[0]] == "R"
        if rows[0][route[0]] not in ".LHR":
            continue
        for i in range(1, len(rows)):
            a, b = route[i - 1], route[i]
            if abs(a - b) > 1 or not step_ok(i, a, b, roof):
                break
            roof = rows[i][b] == "R" or (roof and a == b and rows[i][b] == "B")
        else:
            found.append(route)
    return tuple(found)


def problems(rows: tuple[str, ...]) -> list[str]:
    """Что не так с узором. Пустой список — всё хорошо."""
    issues = []
    if any(len(row) != 3 or set(row) - set(".LHVMBR") for row in rows):
        return [f"строки должны состоять из трёх знаков .LHVMBR: {rows}"]
    for lane in LANES:
        column = [row[lane] for row in rows]
        for i, cell in enumerate(column):
            if cell == "R" and i and column[i - 1] not in ".LH":
                issues.append(f"перед R на полосе {lane} нужно место для помоста")
            if cell == "M" and column[i + 1 : i + 3] != [".", "."]:
                issues.append(f"после M на полосе {lane} нужны две пустые клетки")
            if cell in "LHVM" and i and column[i - 1] in LONG:
                issues.append(f"сразу после троллейбуса на полосе {lane} ничего ставить нельзя")
    if not issues and not routes_through(rows):
        issues.append("узор непроходим")
    return issues


def pattern(level: int, text: str) -> Pattern:
    rows = tuple(text.split())
    if issues := problems(rows):
        raise ValueError(f"Плохой узор {rows}: " + "; ".join(issues))
    return Pattern(level, rows, routes_through(rows))


PATTERNS = (
    # Уровень 0: знакомство
    pattern(0, "L.. ..L"),
    pattern(0, ".V. V.."),
    pattern(0, "H.. .L."),
    pattern(0, "V.V .L."),
    pattern(0, "LLL ..."),
    pattern(0, "HHH ..."),
    pattern(0, "..V .V. V.."),
    # Уровень 1: троллейбусы и крыши
    pattern(1, "B.. ..L"),
    pattern(1, ".R. VBV ..."),
    pattern(1, "B.B .L. H.H"),
    pattern(1, "VLV LVL"),
    pattern(1, "R.L BL. ... "),
    pattern(1, "V.H VH. .V."),
    # Уровень 2: движение навстречу
    pattern(2, ".M. V.. ..L"),
    pattern(2, "M.. .LV .H."),
    pattern(2, "BLB .H. VLV"),
    pattern(2, "..R VLB .VB ..."),
    pattern(2, "HVL LHV VLH"),
    pattern(2, "B.V .LL VV."),
    # Уровень 3: держись
    pattern(3, "MLM ... .V."),
    pattern(3, "VHV HVH VLV"),
    pattern(3, "R.R BMB ... ...  LVL"),
    pattern(3, "LVV HLV VHL VVH"),
    pattern(3, "BHB .L. MVL ... ..."),
    pattern(3, "VLB VHB LV. HHV"),
)
