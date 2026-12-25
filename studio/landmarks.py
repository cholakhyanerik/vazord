"""Здания, по которым узнают Ереван. Пропорции и детали — по фотографиям."""

import math
import random

from house import BALUSTER, balcony, balustrade, bar, cornice, downpipe, glazing, ledge, outline, railing, shop, sign, surround, wall
from stage import Build
from things import ball


def column(b, x, y, z0, z1, r, mat="trim", sides=14, base=True):
    if base:
        b.box(x - r * 1.45, x + r * 1.45, y - r * 1.45, y + r * 1.45, z0, z0 + r * 0.5, mat, "d")
    b.lathe(x, y, [(r * 1.3, z0 + r * 0.5), (r * 1.3, z0 + r * 0.8), (r, z0 + r * 1.1), (r * 0.86, z1 - r * 1.5), (r * 1.05, z1 - r * 1.3), (r * 1.35, z1 - r * 0.6)], mat, sides)
    b.box(x - r * 1.45, x + r * 1.45, y - r * 1.45, y + r * 1.45, z1 - r * 0.6, z1, mat, "")


def arcade(b, x0, x1, z0, z1, count, mat, trim, *, deep=2.6, pier=0.28, y=0.0, back="tuff", key=True, floor=True):
    """Галерея с арками, за ней глубокая тень и задняя стена."""
    bay = (x1 - x0) / count
    holes = [(x0 + bay * i + bay * pier / 2, x0 + bay * (i + 1) - bay * pier / 2, z0 + 0.02, z1 - 0.55, True) for i in range(count)]
    wall(b, x0, x1, z0, z1, mat, holes, y=y, depth=0.75, reveal=trim, arch_steps=14)
    part = Build()
    for hole in holes:
        surround(part, hole, trim, 0.2, 0.07, key=key, sill=False, steps=14)
    b.add(part, (0, y, 0))
    b.face([(x0, y + deep, z0), (x1, y + deep, z0), (x1, y + deep, z1), (x0, y + deep, z1)], back)
    b.face([(x0, y, z1 - 0.3), (x1, y, z1 - 0.3), (x1, y + deep, z1 - 0.3), (x0, y + deep, z1 - 0.3)][::-1], trim)
    if floor:
        b.face([(x0, y, z0 + 0.01), (x1, y, z0 + 0.01), (x1, y + deep, z0 + 0.01), (x0, y + deep, z0 + 0.01)], "plinth")
    return holes, bay


# ---------- Северный проспект ----------
def northern(width, floors, *, bays, seed, near, stone="travertine", trim="travertine_light", arches=False, shops=()):
    """Дом 2000-х: каменная сетка с лоджиями, внизу витрины во всю высоту."""
    rng = random.Random(seed)
    b = Build()
    x0, x1 = -width / 2, width / 2
    bay, ground, storey = width / bays, 6.2, 3.35
    top = ground + floors * storey
    spans = []
    for i in range(bays):
        a, c = x0 + bay * i, x0 + bay * (i + 1)
        b.box(a, a + 0.42, -0.35, 0.5, 0, ground - 0.7, stone, "bd")
        spans.append((a + 0.42, c))
    b.box(x1 - 0.42, x1, -0.35, 0.5, 0, ground - 0.7, stone, "bd")
    for i, (a, c) in enumerate(spans):
        c = min(c, x1 - 0.42)
        hole = (a, c, 0.0, ground - 0.7, False)
        b.face([(a, 0.45, 0), (c, 0.45, 0), (c, 0.45, ground - 0.7), (a, 0.45, ground - 0.7)], "shopglass")
        glazing(b, (a, c, 0.0, ground - 0.7, False), 0.4, "shopframe", "shopglass", 3, 0.56, 0.06)
        if shops and i % 2 == seed % 2:
            text, ground_mat, letters = shops[(i // 2) % len(shops)][:3]
            sign(b, a + 0.1, c - 0.1, 3.25, 3.95, text, ground_mat, letters, 0.3)
        del hole
    ledge(b, x0, x1, ground - 0.7, [(0.38, 0), (0.42, 0.1), (0.42, 0.55), (0.6, 0.62), (0.6, 0.7)], trim)
    for f in range(floors):
        z = ground + f * storey
        for i in range(bays):
            a, c = x0 + bay * i, x0 + bay * (i + 1)
            open_ = (i + (f // 2 if arches else 0)) % 2 == 0
            if arches and f % 2 == 0 and f + 1 < floors:  # арка на два этажа
                hole = (a + 0.35, c - 0.35, z + 0.1, z + 2 * storey - 0.4, True)
                wall(b, a, c, z, z + 2 * storey, stone, [hole], y=-0.1, depth=1.0, reveal=trim, arch_steps=12)
                b.face([(a + 0.35, 0.9, z), (c - 0.35, 0.9, z), (c - 0.35, 0.9, z + 2 * storey), (a + 0.35, 0.9, z + 2 * storey)], "stucco")
                for k in (0, 1):
                    base = z + k * storey
                    glazing(b, (a + 0.6, c - 0.6, base + 0.15, base + 2.6, False), 0.84, "shopframe", "glass", 3, None, 0.05)
                    if k:
                        b.box(a + 0.35, c - 0.35, 0.0, 0.9, base - 0.12, base + 0.08, trim, "bdlr")
                    railing(b, [(a + 0.36, 0.0), (c - 0.36, 0.0)], base + 0.08)
            elif not arches:
                if open_:  # лоджия
                    b.box(a, a + 0.3, -0.35, 1.2, z, z + storey, stone, "bdt")
                    b.box(c - 0.3, c, -0.35, 1.2, z, z + storey, stone, "bdt")
                    b.box(a + 0.3, c - 0.3, -0.35, 1.2, z + storey - 0.32, z + storey, trim, "blr")
                    b.face([(a + 0.3, 1.2, z), (c - 0.3, 1.2, z), (c - 0.3, 1.2, z + storey), (a + 0.3, 1.2, z + storey)], "stucco")
                    glazing(b, (a + 0.5, c - 0.5, z + 0.08, z + 2.65, False), 1.14, "shopframe", "glass", 3, None, 0.05)
                    railing(b, [(a + 0.31, -0.25), (c - 0.31, -0.25)], z + 0.02)
                else:  # эркер из камня с окном в пол
                    hole = (a + 0.75, c - 0.75, z + 0.3, z + 2.8, False)
                    wall(b, a, c, z, z + storey, stone, [hole], y=-0.12, depth=0.3, reveal=trim)
                    glazing(b, hole, 0.1, "shopframe", "glass", 2, 0.72, 0.05)
                    b.along([(0.02, z + 0.12), (0.12, z + 0.2), (0.12, z + 0.3)], a + 0.6, c - 0.6, trim)
        if arches and f % 2 == 1 or not arches and f % 3 == 2:
            ledge(b, x0, x1, z + storey - 0.22, [(0.3, 0), (0.42, 0.05), (0.42, 0.22)], trim)
    high = top + 0.9
    ledge(b, x0, x1, top, [(0.36, 0), (0.4, 0.3), (0.85, 0.42), (0.95, 0.6), (0.95, 0.9)], trim)
    b.face([(x0, 0, top), (x1, 0, top), (x1, -0.95, top + 0.5), (x0, -0.95, top + 0.5)], trim)
    # отступ последнего этажа
    b.box(x0 + 1.0, x1 - 1.0, 2.6, 9, high, high + 2.8, "shopframe", "bd")
    for i in range(bays):
        a, c = x0 + 1.2 + (width - 2.4) * i / bays, x0 + 1.2 + (width - 2.4) * (i + 1) / bays
        b.face([(a, 2.58, high + 0.1), (c - 0.12, 2.58, high + 0.1), (c - 0.12, 2.58, high + 2.6), (a, 2.58, high + 2.6)], "glass")
    b.box(x0 + 0.6, x1 - 0.6, 1.7, 9, high + 2.8, high + 3.05, trim, "b")
    side = x0 if near < 0 else x1
    quad = [(side, 11, 0), (side, 0.5, 0), (side, 0.5, high), (side, 11, high)]
    b.face(quad if near < 0 else quad[::-1], stone)
    for f in range(floors):
        z = ground + f * storey + 0.5
        for y in (3.0, 6.5):
            s = side - 0.02 if near < 0 else side + 0.02
            q = [(s, y + 1.2, z), (s, y, z), (s, y, z + 2.0), (s, y + 1.2, z + 2.0)]
            b.face(q if near < 0 else q[::-1], "glass")
    del rng
    return b


# ---------- Площадь Республики ----------
def government_wing(width=30.0, near=-1, arches=7, wall_mat="tuff_square", floors=1):
    """Крыло Дома правительства: аркада, над ней галерея с колоннами, черепица."""
    b = Build()
    x0, x1 = -width / 2, width / 2
    arcade(b, x0, x1, 0, 6.2, arches, "tuff_square_rustic", "trim_square", deep=3.4, back="tuff_square_dark")
    bay = width / arches
    for i in range(arches):  # в глубине аркады витрины
        x = x0 + bay * (i + 0.5)
        glazing(b, (x - bay * 0.28, x + bay * 0.28, 0.4, 4.2, False), 3.3, "frame", "shopglass", 3, 0.7, 0.07)
    ledge(b, x0, x1, 6.2, [(0.06, 0), (0.16, 0.12), (0.2, 0.3), (0.42, 0.45), (0.42, 0.6)], "trim_square")
    # галерея: парные колонны и арки, за ними окна
    z0, z1 = 6.8, 13.6
    holes = [(x0 + bay * i + 0.5, x0 + bay * (i + 1) - 0.5, z0 + 0.9, z1 - 0.7, True) for i in range(arches)]
    wall(b, x0, x1, z0, z1, wall_mat, holes, depth=1.5, reveal="trim_square", arch_steps=14)
    for hole in holes:
        surround(b, hole, "trim_square", 0.24, 0.1, sill=False, steps=14)
        a, c = hole[0], hole[1]
        glazing(b, (a, c, hole[2], hole[3], True), 1.42, "frame", "glass", 3, 0.42, 0.09, 14)
        b.box(a, c, 1.3, 1.5, z0 + 3.6, z0 + 4.0, "trim_square", "bdlr")
        balustrade(b, a, c, 0.12, z0 + 0.9, "trim_square", 0.3)
    for i in range(arches + 1):
        for dx in (-0.24, 0.24):
            x = min(max(x0 + bay * i + dx, x0 + 0.24), x1 - 0.24)
            column(b, x, -0.24, z0, z1 - 0.1, 0.19, "trim_square", 12)
    ledge(b, x0, x1, z1 - 0.1, [(0.5, 0), (0.5, 0.35), (0.56, 0.4)], "trim_square")
    # верхний пояс с маленькими окнами
    z2 = z1 + 0.35
    small = [(x0 + bay * (i + k) - 0.5, x0 + bay * (i + k) + 0.5, z2 + 0.5, z2 + 1.9, True) for i in range(arches) for k in (0.3, 0.7)]
    wall(b, x0, x1, z2, z2 + 2.5, wall_mat, small, depth=0.3, reveal="trim_square")
    for hole in small:
        surround(b, hole, "trim_square", 0.13, 0.06, key=False)
        glazing(b, hole, 0.22, "frame", "glass", 2, None, 0.06)
    high = cornice(b, x0, x1, z2 + 2.5, "trim_square", 1.5)
    b.face([(x0, -1.1, high), (x1, -1.1, high), (x1, 6, high + 2.8), (x0, 6, high + 2.8)], "tiles")
    edge = x0 if near < 0 else x1
    gable = [(edge, 6, high), (edge, -1.1, high), (edge, 6, high + 2.8)]
    b.face(gable if near < 0 else gable[::-1], wall_mat)
    side = x0 if near < 0 else x1
    quad = [(side, 12, 0), (side, 0, 0), (side, 0, high), (side, 12, high)]
    b.face(quad if near < 0 else quad[::-1], wall_mat)
    return b


def clock_tower(near=-1):
    """Башня Дома правительства с часами и флагом."""
    b = Build()
    base = government_wing(12.0, near, 3)
    b.add(base)
    w = 4.6
    z0, z1 = 16.0, 25.5
    for y, order in ((0.6, 1),):
        niche = [(-1.5, 1.5, z0 + 1.0, z0 + 5.0, True)]
        part = Build()
        wall(part, -w, w, z0, z1, "tuff_square", niche, depth=0.5, reveal="trim_square", arch_steps=14)
        surround(part, niche[0], "trim_square", 0.26, 0.12, steps=14)
        glazing(part, niche[0], 0.4, "frame", "glass", 3, 0.6, 0.08, 14)
        for x in (-w + 0.35, w - 0.35, -2.4, 2.4):
            part.box(x - 0.35, x + 0.35, -0.16, 0, z0, z1 - 0.8, "trim_square", "bd")
        # часы: синий круг, белые деления и стрелки
        cz, r = z1 - 2.3, 1.55
        ring = [(r * math.cos(math.pi * i / 20), r * math.sin(math.pi * i / 20)) for i in range(40)]
        part.face([(x, -0.2, cz + z) for x, z in ring], "clock")
        for (xa, za), (xb, zb) in zip(ring, ring[1:] + ring[:1]):
            part.face([(xa, -0.28, cz + za), (xb, -0.28, cz + zb), (xb * 1.14, -0.28, cz + zb * 1.14), (xa * 1.14, -0.28, cz + za * 1.14)][::-1], "trim_square")
            part.face([(xa * 1.14, -0.28, cz + za * 1.14), (xb * 1.14, -0.28, cz + zb * 1.14), (xb * 1.14, 0, cz + zb * 1.14), (xa * 1.14, 0, cz + za * 1.14)][::-1], "trim_square")
        for i in range(12):
            a = math.pi * i / 6
            c, s = math.cos(a), math.sin(a)
            k = 0.07 if i % 3 else 0.11
            q = [(1.12 * c - k * s, 1.12 * s + k * c), (1.12 * c + k * s, 1.12 * s - k * c), (1.38 * c + k * s, 1.38 * s - k * c), (1.38 * c - k * s, 1.38 * s + k * c)]
            part.face([(x, -0.23, cz + z) for x, z in q], "gilt")
        for a, length, k in ((math.radians(62), 0.72, 0.075), (math.radians(150), 1.05, 0.05)):
            c, s = math.cos(a), math.sin(a)
            part.face([(x, -0.25, cz + z) for x, z in ((k * s, -k * c), (length * c, length * s), (-k * s, k * c), (-0.18 * c, -0.18 * s))], "gilt")
        b.add(part, (0, y, 0))
        del order
    side = -w if near < 0 else w
    quad = [(side, 0.6 + 2 * w, z0), (side, 0.6, z0), (side, 0.6, z1), (side, 0.6 + 2 * w, z1)]
    b.face(quad if near < 0 else quad[::-1], "tuff_square")
    for part_side in (0, 1):
        part = Build()
        high = cornice(part, -w, w, z1 - 0.5, "trim_square", 1.1)
        # открытая лоджия с колоннами
        for i in range(5):
            column(part, -w + 0.7 + (2 * w - 1.4) * i / 4, 0.45, high, high + 3.6, 0.26, "trim_square", 12)
        part.box(-w + 0.2, w - 0.2, 0.1, 0.9, high + 3.6, high + 4.2, "trim_square", "")
        cornice(part, -w + 0.2, w - 0.2, high + 4.2, "trim_square", 0.7)
        if part_side:
            turn = -math.pi / 2 if near < 0 else math.pi / 2
            b.add(part, (-w if near < 0 else w, 0.6 + w, 0), turn)
        else:
            b.add(part, (0, 0.6, 0))
    high = z1 - 0.5 + 0.85 * 1.1
    b.box(-w + 1.4, w - 1.4, 2.2, 0.6 + 2 * w - 1.4, high, high + 4.0, "tuff_square_dark", "bd")
    roof = high + 4.8
    q = [(-w, 0.2, roof), (w, 0.2, roof), (w, 0.6 + 2 * w, roof), (-w, 0.6 + 2 * w, roof)]
    tip = (0, 0.6 + w, roof + 2.4)
    for i in range(4):
        b.face([q[i], q[(i + 1) % 4], tip], "tiles")
    from things import flag

    b.add(flag(6.5), (0, 0.6 + w, roof + 1.6))
    return b


def gallery(near=1):
    """Национальная галерея: светлый камень, большая арка, ступенчатый верх."""
    b = Build()
    half = 21.0
    for side in (-1, 1):
        a, c = sorted((side * 6.4, side * half))
        arcade(b, a, c, 0, 7.4, 4, "ivory", "ivory_light", deep=2.8, back="ivory_dark")
        ledge(b, a, c, 7.4, [(0.06, 0), (0.18, 0.15), (0.4, 0.4), (0.4, 0.6)], "ivory_light")
        bay = (c - a) / 4
        holes = [(a + bay * (i + 0.5) - 0.95, a + bay * (i + 0.5) + 0.95, 9.0, 12.6, True) for i in range(4)]
        wall(b, a, c, 8.0, 14.4, "ivory", holes, depth=0.4, reveal="ivory_light", arch_steps=12)
        for hole in holes:
            surround(b, hole, "ivory_light", 0.22, 0.1, steps=12)
            glazing(b, hole, 0.32, "frame", "glass", 2, 0.6, 0.07, 12)
        for i in range(5):
            x = min(max(a + bay * i, a + 0.3), c - 0.3)
            column(b, x, -0.22, 8.0, 14.4, 0.26, "ivory_light", 12)
        cornice(b, a, c, 14.4, "ivory_light", 1.2)
        balustrade(b, a, c, 0.3, 15.4, "ivory_light", 0.36)
    # середина: портал во всю высоту
    hole = (-3.4, 3.4, 0.4, 14.6, True)
    part = Build()
    wall(part, -6.4, 6.4, 0, 18.6, "ivory", [hole], depth=2.4, reveal="ivory_light", arch_steps=20)
    surround(part, hole, "ivory_light", 0.5, 0.2, sill=False, steps=20)
    glazing(part, (-3.4, 3.4, 0.4, 14.6, True), 2.3, "frame", "glass", 5, 0.5, 0.12, 20)
    for x in (-5.6, -4.6, 4.6, 5.6):
        column(part, x, -0.35, 0, 16.2, 0.42, "ivory_light", 14)
    part.box(-6.4, 6.4, -0.85, 0, 16.2, 17.0, "ivory_light", "b")
    top = cornice(part, -6.4, 6.4, 17.6, "ivory_light", 1.4)
    b.add(part, (0, -1.4, 0))
    b.box(-4.8, 4.8, 0.4, 9, top - 0.2, top + 3.2, "ivory", "bd")
    steps = Build()
    wall(steps, -4.8, 4.8, top, top + 3.2, "ivory", [(-3.9 + 1.95 * i, -2.55 + 1.95 * i, top + 0.5, top + 2.5, True) for i in range(5)], depth=0.4, reveal="ivory_light")
    b.add(steps, (0, 0.3, 0))
    cornice(b, -4.8, 4.8, top + 3.2, "ivory_light", 0.9)
    b.box(-half, half, 0.6, 12, 15.0, 15.5, "ivory", "bd")
    side = -half if near < 0 else half
    quad = [(side, 14, 0), (side, 0, 0), (side, 0, 15.2), (side, 14, 15.2)]
    b.face(quad if near < 0 else quad[::-1], "ivory")
    # фонтаны перед галереей
    b.box(-17, 17, -12.6, -12.2, 0, 0.55, "trim_light")
    b.box(-17, 17, -5.4, -5.0, 0, 0.55, "trim_light")
    for x in (-17, 16.6):
        b.box(x, x + 0.4, -12.2, -5.4, 0, 0.55, "trim_light")
    b.face([(-16.6, -12.2, 0.4), (16.6, -12.2, 0.4), (16.6, -5.4, 0.4), (-16.6, -5.4, 0.4)], "pond")
    rng = random.Random(5)
    for i in range(15):
        x = -15 + i * 2.14
        h = 3.2 + 1.6 * math.sin(i * 0.9) ** 2
        b.lathe(x, -8.8, [(0.05, 0.4), (0.035, h * 0.6), (0.09, h), (0.02, h + 0.12)], "spray", 7)
        for k in range(10):
            a, r = rng.uniform(0, 6.28), rng.uniform(0.15, 0.5)
            z = h * (1 - (r / 0.55) ** 2)
            b.box(x + r * math.cos(a) - 0.02, x + r * math.cos(a) + 0.02, -8.8 + r * math.sin(a) - 0.02, -8.8 + r * math.sin(a) + 0.02, max(0.4, z - 0.5), z, "spray")
    return b


# ---------- Опера ----------
def opera(lake=True, near=-1):
    """Театр оперы и балета: серый базальт, полукруглая колоннада, тёмный гранёный верх."""
    b = Build()
    b.soft = True
    middle, r1 = 16.0, 15.5  # центр полукруга по глубине и радиус нижнего яруса
    n = 17
    spots = [math.pi * (i + 0.5) / n for i in range(n)]
    turn = lambda a: a - math.pi / 2  # noqa: E731

    def ring(radius, z0, z1, mat, make):
        """make(ширина) собирает плоскую панель; панели стоят по дуге."""
        wide = 2 * radius * math.tan(math.pi / n / 2)
        for a in spots:
            panel = make(wide)
            b.add(panel, (radius * math.cos(a + math.pi), middle - 0.0 - radius * math.sin(a), 0), turn(a) if True else 0)

    def lower(w):
        p = Build()
        hole = (-w * 0.3, w * 0.3, 1.2, 6.6, True)
        wall(p, -w / 2, w / 2, 0, 8.2, "basalt", [hole], depth=0.45, reveal="basalt_light", arch_steps=10)
        surround(p, hole, "basalt_light", 0.24, 0.1, steps=10)
        glazing(p, hole, 0.36, "door_red", "glass", 3, 0.55, 0.08, 10)
        ledge(p, -w / 2 - 0.03, w / 2 + 0.03, 8.2, [(0.05, 0), (0.12, 0.15), (0.4, 0.35), (0.4, 0.55)], "basalt_light")
        return p

    ring(r1, 0, 8.2, "basalt", lower)
    r2 = 12.6

    def upper(w):
        p = Build()
        hole = (-w * 0.36, w * 0.36, 10.0, 16.4, True)
        wall(p, -w / 2, w / 2, 8.7, 17.6, "basalt", [hole], depth=0.8, reveal="basalt_light", arch_steps=10)
        surround(p, hole, "basalt_light", 0.18, 0.08, sill=False, steps=10)
        for x in (-w / 2, w / 2):
            column(p, x, -0.12, 9.2, 17.3, 0.27, "basalt_light", 10)
        balustrade(p, -w * 0.36, w * 0.36, 0.2, 10.0, "basalt_light", 0.34)
        p.face([(-w / 2, 1.9, 9.6), (w / 2, 1.9, 9.6), (w / 2, 1.9, 17.6), (-w / 2, 1.9, 17.6)], "basalt_dark")
        glazing(p, (-w * 0.24, w * 0.24, 10.2, 14.6, False), 1.84, "frame", "glass", 2, 0.7, 0.07)
        cornice(p, -w / 2 - 0.05, w / 2 + 0.05, 17.6, "basalt_light", 1.0, dentils=False)
        return p

    ring(r2, 8.7, 17.6, "basalt", upper)
    flat = [(r1 * 1.02 * math.cos(math.pi * i / 24), middle - r1 * 1.02 * math.sin(math.pi * i / 24), 8.75) for i in range(25)]
    b.face(flat[::-1], "basalt_light")
    # тёмный гранёный верх зала
    for k, (r, z0, z1) in enumerate(((11.6, 18.4, 21.8), (9.6, 21.8, 23.4))):
        pts = [(r * math.cos(math.pi * i / 6 + math.pi), middle - r * 0.0 + r * math.sin(math.pi * i / 6 + math.pi)) for i in range(7)]
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            b.face([(xa, ya, z0), (xb, yb, z0), (xb * 0.97, middle + (yb - middle) * 0.97, z1), (xa * 0.97, middle + (ya - middle) * 0.97, z1)], "roof_dark")
            if k == 0:
                b.face([(xa, ya, z1), (xb, yb, z1), (0, middle, z1 + 0.4)], "roof_dark")
        if k:
            for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
                b.face([(xa * 0.97, middle + (ya - middle) * 0.97, z1), (xb * 0.97, middle + (yb - middle) * 0.97, z1), (0, middle, z1 + 1.6)], "roof_dark")
    # прямые крылья
    for side in (-1, 1):
        a, c = sorted((side * 14.6, side * 25.5))
        part = Build()
        bay = (c - a) / 3
        holes = [(a + bay * (i + 0.5) - 1.0, a + bay * (i + 0.5) + 1.0, 1.4, 6.4, True) for i in range(3)]
        wall(part, a, c, 0, 8.2, "basalt", holes, depth=0.4, reveal="basalt_light")
        tall = [(h[0], h[1], 9.8, 14.4, True) for h in holes]
        wall(part, a, c, 8.7, 16.2, "basalt", tall, depth=0.4, reveal="basalt_light")
        for hole in holes + tall:
            surround(part, hole, "basalt_light", 0.2, 0.08)
            glazing(part, hole, 0.32, "frame", "glass", 2, 0.6, 0.07)
        ledge(part, a, c, 8.2, [(0.05, 0), (0.12, 0.15), (0.4, 0.35), (0.4, 0.55)], "basalt_light")
        cornice(part, a, c, 16.2, "basalt_light", 1.0, dentils=False)
        b.add(part, (0, middle - 1.0, 0))
        if (side < 0) == (near < 0):
            x = side * 25.5
            quad = [(x, middle + 16, 0), (x, middle - 1, 0), (x, middle - 1, 17), (x, middle + 16, 17)]
            b.face(quad if side < 0 else quad[::-1], "basalt")
    if lake:  # Лебединое озеро между улицей и театром
        pts = [(19 * math.cos(2 * math.pi * i / 36) * (1 + 0.12 * math.sin(2 * math.pi * i / 12)), -6.2 + 4.4 * math.sin(2 * math.pi * i / 36)) for i in range(36)]
        b.face([(x, y, 0.22) for x, y in pts], "pond")
        for (xa, ya), (xb, yb) in zip(pts, pts[1:] + pts[:1]):
            k = 1.035
            oa, ob = (xa * k, -6.2 + (ya + 6.2) * 1.11), (xb * k, -6.2 + (yb + 6.2) * 1.11)
            b.face([(xa, ya, 0.42), (xb, yb, 0.42), (*ob, 0.42), (*oa, 0.42)][::-1], "trim_light")
            b.face([(*oa, 0.0), (*ob, 0.0), (*ob, 0.42), (*oa, 0.42)], "trim_light")
            b.face([(xa, ya, 0.2), (xb, yb, 0.2), (xb, yb, 0.42), (xa, ya, 0.42)][::-1], "trim_light")
        b.face([(-31, -11, 0.015), (31, -11, 0.015), (31, 1.5, 0.015), (-31, 1.5, 0.015)], "lawn")
    return b


# ---------- Каскад ----------
def cascade_tiers(tiers=6, wide=30.0, rise=5.2, back=6.4, shrink=0.9):
    """Ярусы Каскада: светлый камень, веер арок и лестницы по бокам."""
    b = Build()
    rng = random.Random(3)
    for level in range(tiers):
        w = wide * shrink**level / 2
        z, y = level * rise, level * back
        inner = w * 0.56
        # средняя часть с веером
        hole = (-inner * 0.62, inner * 0.62, z + 0.5, z + rise - 0.55, True)
        radius = inner * 0.62
        if radius > rise - 1.1:  # пологая арка: берём часть круга
            hole = (-(rise - 1.2), rise - 1.2, z + 0.5, z + rise - 0.5, True)
        part = Build()
        wall(part, -inner, inner, z, z + rise, "ivory_tuff", [hole], depth=1.2, reveal="ivory_light", arch_steps=16)
        surround(part, hole, "ivory_light", 0.35, 0.14, key=False, sill=False, steps=16)
        half, spring = (hole[1] - hole[0]) / 2, hole[3] - (hole[1] - hole[0]) / 2
        b.add(part, (0, y, 0))
        b.face([(hole[0], y + 1.2, hole[2]), (hole[1], y + 1.2, hole[2]), (hole[1], y + 1.2, hole[3]), (hole[0], y + 1.2, hole[3])], "ivory_dark")
        for i in range(1, 8):  # лучи веера
            a = math.pi * i / 8
            c, s = math.cos(a), math.sin(a)
            k = 0.09
            q = [(-k * s, k * c), (k * s, -k * c), (half * c + k * s, half * s - k * c), (half * c - k * s, half * s + k * c)]
            b.face([(x, y + 0.5, spring + v) for x, v in q], "ivory_light")
        # боковые ниши и лестницы
        for side in (-1, 1):
            a, c = sorted((side * inner, side * w))
            niche = ((a + c) / 2 - 1.0, (a + c) / 2 + 1.0, z + 0.8, z + rise - 1.0, True)
            part = Build()
            wall(part, a, c, z, z + rise, "ivory_tuff", [niche], depth=0.7, reveal="ivory_light", arch_steps=10)
            surround(part, niche, "ivory_light", 0.18, 0.08, key=False, steps=10)
            part.face([(niche[0], 0.7, niche[2]), (niche[1], 0.7, niche[2]), (niche[1], 0.7, niche[3]), (niche[0], 0.7, niche[3])], "ivory_dark")
            b.add(part, (0, y + 0.8, 0))
            b.face([(a, y + 0.8, z + rise), (c, y + 0.8, z + rise), (c, y + back, z + rise), (a, y + back, z + rise)], "ivory_light")
            # лестничный марш сбоку
            sx0, sx1 = sorted((side * w, side * (w + 3.2)))
            steps = 13
            for i in range(steps):
                yy, zz = y - 1.2 + (back) * i / steps, z + rise * i / steps
                b.box(sx0, sx1, yy, y - 1.2 + back, zz, zz + rise / steps, "ivory_light", "bdlr")
            for x in (sx0, sx1 - 0.3):
                q = [(x, y - 1.2, z - 0.5), (x, y - 1.2, z + 0.7), (x, y - 1.2 + back, z + rise + 0.7), (x, y - 1.2 + back, z + rise - 0.5)]
                b.face(q, "ivory_tuff")
                b.face([(px + 0.3, py, pz) for px, py, pz in q[::-1]], "ivory_tuff")
                b.face([(x, y - 1.2, z + 0.7), (x + 0.3, y - 1.2, z + 0.7), (x + 0.3, y - 1.2 + back, z + rise + 0.7), (x, y - 1.2 + back, z + rise + 0.7)], "ivory_light")
        b.face([(-inner, y, z + rise), (inner, y, z + rise), (inner, y + back, z + rise), (-inner, y + back, z + rise)], "ivory_light")
        part = Build()
        balustrade(part, -inner, inner, 0.05, z + rise, "ivory_light", 0.5)
        ledge(part, -inner, inner, z + rise - 0.25, [(0.05, 0), (0.3, 0.12), (0.3, 0.25)], "ivory_light")
        b.add(part, (0, y, 0))
    # недостроенный верх и обелиск
    z, y, w = tiers * rise, tiers * back, wide * shrink**tiers / 2
    for i in range(6):
        b.box(-w + 2 * w * i / 5 - 0.35, -w + 2 * w * i / 5 + 0.35, y + 1, y + 1.7, z, z + 5.4, "basalt", "d")
    b.box(-w - 0.8, w + 0.8, y + 0.4, y + 8, z + 5.4, z + 7.0, "basalt_dark")
    b.box(-0.9, 0.9, y + 9, y + 10.8, z, z + 26, "basalt", "d")
    b.along([(0, z + 26), (0, z + 26.1)], -0.4, 0.4, "gilt")
    b.box(-0.5, 0.5, y + 9.4, y + 10.4, z + 26, z + 29, "gilt")
    del rng
    return b


# ---------- проспект Маштоца ----------
def mosque(near=-1):
    """Портал Голубой мечети: кирпич, изразцы, бирюзовый купол и минарет."""
    b = Build()
    half = 15.0
    for side in (-1, 1):
        a, c = sorted((side * 4.6, side * half))
        bay = (c - a) / 3
        holes = [(a + bay * i + 0.6, a + bay * (i + 1) - 0.6, 0.6, 4.4, True) for i in range(3)]
        wall(b, a, c, 0, 5.6, "brick", holes, depth=0.7, reveal="brick", arch_steps=10)
        for hole in holes:
            surround(b, hole, "tile_blue", 0.18, 0.04, key=False, sill=False, steps=10)
            glazing(b, hole, 0.6, "frame", "glass", 3, 0.6, 0.06, 10)
        b.box(a, c, -0.06, 0.02, 4.75, 5.35, "tile_band", "b")
        ledge(b, a, c, 5.6, [(0.05, 0), (0.18, 0.15), (0.18, 0.3)], "brick")
    # портал
    hole = (-2.7, 2.7, 0.0, 8.4, True)
    part = Build()
    wall(part, -4.6, 4.6, 0, 11.2, "brick", [hole], depth=1.8, reveal="tile_band", arch_steps=18)
    surround(part, hole, "tile_yellow", 0.22, 0.08, key=False, sill=False, steps=18)
    bar(part, [(-3.2, 0.2), (-3.2, 9.1), (3.2, 9.1), (3.2, 0.2)][::1], 0.9, -0.05, 0, "tile_band")
    part.face([(-2.7, 1.8, 0), (2.7, 1.8, 0), (2.7, 1.8, 8.4), (-2.7, 1.8, 8.4)], "tile_blue")
    part.box(-1.2, 1.2, 1.7, 1.8, 0, 3.2, "door_red", "b")
    ledge(part, -4.6, 4.6, 11.2, [(0.05, 0), (0.25, 0.2), (0.25, 0.5)], "brick")
    b.add(part, (0, -0.8, 0))
    for x in (-4.6, 4.6):
        q = [(x, 5, 0), (x, -0.8, 0), (x, -0.8, 11.6), (x, 5, 11.6)]
        b.face(q if x < 0 else q[::-1], "brick")
    dome = Build()
    dome.soft = True
    r, z = 5.2, 9.0
    dome.lathe(0, 16, [(r * 0.98, z - 3.4), (r * 0.98, z)], "tile_blue", 32)
    dome.lathe(0, 16, [(r * 1.0, z), (r * 1.06, z + 1.4), (r * 1.0, z + 3.0), (r * 0.8, z + 4.9), (r * 0.48, z + 6.4), (r * 0.16, z + 7.4), (0.06, z + 8.0), (0.06, z + 9.4), (0, z + 9.5)], "tile_turquoise", 36)
    b.add(dome)
    m = Build()
    mx = -9.4 if near < 0 else 9.4
    m.lathe(mx, 7.0, [(1.35, 0), (1.25, 13), (1.7, 13.8), (1.75, 14.6)], "minaret", 18)
    m.lathe(mx, 7.0, [(1.05, 14.6), (1.0, 17.2), (1.25, 17.4), (0.95, 18.6), (0.35, 19.8), (0.05, 20.4), (0, 21.4)], "tile_turquoise", 18)
    b.add(m)
    b.soft = True
    side = -half if near < 0 else half
    quad = [(side, 12, 0), (side, 0, 0), (side, 0, 5.8), (side, 12, 5.8)]
    b.face(quad if near < 0 else quad[::-1], "brick")
    return b


def market(near=1):
    """Крытый рынок: огромная арка с каменным кружевом."""
    b = Build()
    half, high = 18.0, 17.5
    steps = 26
    curve = [(-half + 2 * half * i / steps, high * (1 - abs(2 * i / steps - 1) ** 2.3)) for i in range(steps + 1)]
    inner = [(x * 0.8, z * 0.8) for x, z in curve]
    for (xa, za), (xb, zb), (ia, ka), (ib, kb) in zip(curve, curve[1:], inner, inner[1:]):
        b.face([(ia, 0, ka), (ib, 0, kb), (xb, 0, zb), (xa, 0, za)], "tuff_ochre")
        b.face([(xa, 0, za), (xb, 0, zb), (xb, 26, zb), (xa, 26, za)], "roof_dark")
        b.face([(ia, 0, ka), (ia, 1.1, ka), (ib, 1.1, kb), (ib, 0, kb)], "trim_light")
        b.face([(ia, 1.1, 0), (ib, 1.1, 0), (ib, 1.1, kb), (ia, 1.1, ka)], "shopglass")
    bar(b, inner, 0.45, -0.14, 0.0, "trim_light")
    bar(b, [(x * 0.99, z * 0.99) for x, z in curve], 0.4, -0.2, 0.0, "trim_light")
    for i in range(1, 12):  # каменные рёбра
        x = -half * 0.8 + 1.6 * half * i / 12
        top = 0.8 * high * (1 - abs(x / (0.8 * half)) ** 2.3)
        b.box(x - 0.16, x + 0.16, 0.35, 1.1, 0, top, "trim_light", "bdt")
    for z in (4.4, 7.6, 10.6):
        reach = 0.8 * half * (1 - z / (0.8 * high)) ** (1 / 2.3)
        b.box(-reach, reach, 0.5, 1.1, z, z + 0.3, "trim_light", "blr")
        count = int(reach * 2 / 1.0)
        for i in range(count):  # кружево: круглые розетки
            x = -reach + 2 * reach * (i + 0.5) / count
            bar(b, [(x + 0.32 * math.cos(math.pi * k / 5), z + 0.75 + 0.32 * math.sin(math.pi * k / 5)) for k in range(10)], 0.1, 0.55, 0.7, "trim_light", True)
    sign(b, -5.2, 5.2, 3.0, 4.2, "ՇՈՒԿԱ", "sign_brown", "letter_light", 0.4)
    for x in (-9, -4.5, 0, 4.5, 9):
        shop(b, x - 1.9, x + 1.9, 2.9, None, y=0.6)
    del near
    return b


def matenadaran():
    """Матенадаран: гладкий базальт на холме, высокая арка входа, статуи на террасе."""
    b = Build()
    half = 22.0
    b.box(-half - 8, half + 8, -14, -8, -9, -4, "basalt", "bd")
    for i in range(18):
        b.box(-7, 7, -16 + i * 0.8, 0, -9 + i * 0.5, -8.5 + i * 0.5, "basalt_light", "bd")
    for side in (-1, 1):
        a, c = sorted((side * 7.0, side * (half + 8)))
        b.box(a, c, -8, 0.0, -9, 0.0, "basalt", "bd")
        niche = [((a + c) / 2 + k * 5.5 - 1.5, (a + c) / 2 + k * 5.5 + 1.5, -7.5, -2.0, True) for k in (-1, 0, 1)]
        part = Build()
        wall(part, a, c, -9, 0, "basalt", niche, depth=0.9, reveal="basalt_light")
        b.add(part, (0, -8.05, 0))
    hole = (-2.6, 2.6, 0.2, 13.0, True)
    wall(b, -half, half, 0, 17.0, "basalt", [hole], depth=1.8, reveal="basalt_light", arch_steps=18)
    surround(b, hole, "basalt_light", 0.6, 0.25, key=False, sill=False, steps=18)
    b.face([(-2.6, 1.8, 0.2), (2.6, 1.8, 0.2), (2.6, 1.8, 13), (-2.6, 1.8, 13)], "door_red")
    for side in (-1, 1):
        for i in range(4):
            x = side * (6.2 + i * 4.3)
            tall = (x - 0.9, x + 0.9, 3.0, 13.4, True)
            surround(b, tall, "basalt_light", 0.3, 0.12, key=False, sill=False, steps=12)
            b.face([(px, -0.02, pz) for px, pz in outline(tall, 12)][::-1][::-1], "basalt_dark")
            b.box(x - 0.55, x + 0.55, -1.7, -0.7, 0, 1.4, "basalt_light", "d")  # постамент и фигура без черт
            b.lathe(x, -1.2, [(0.42, 1.4), (0.5, 2.6), (0.42, 3.6), (0.5, 4.3), (0.2, 4.7), (0.26, 5.0), (0.2, 5.35), (0, 5.45)], "basalt_light", 12)
    cornice(b, -half, half, 17.0, "basalt_light", 1.4)
    b.box(-half, half, 0.5, 14, 17, 18, "basalt", "bd")
    return b
