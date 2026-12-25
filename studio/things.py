"""Вещи на улице: препятствия и то, что стоит на тротуаре. Ближний к бегуну край препятствия — y = 0."""

import math
import random

from house import BALUSTER, bar, laundry
from stage import Build, Nodes, dirt, rgb


def ball(b, x, y, z, rx, ry, rz, mat, sides=14, rows=9, low=-1.0):
    """Шар или его верх: low — с какой доли высоты начинать."""
    lines = []
    for j in range(rows + 1):
        s = low + (1 - low) * j / rows
        r = math.sqrt(max(0.0, 1 - s * s))
        lines.append([(x + rx * r * math.cos(2 * math.pi * i / sides), y + ry * r * math.sin(2 * math.pi * i / sides), z + rz * s) for i in range(sides)])
    for low_ring, high_ring in zip(lines, lines[1:]):
        for i in range(sides):
            k = (i + 1) % sides
            b.face([low_ring[i], low_ring[k], high_ring[k], high_ring[i]], mat)


def pipe(b, a, c, r, mat, sides=8):
    """Труба между двумя точками."""
    from mathutils import Vector

    a, c = Vector(a), Vector(c)
    d = (c - a).normalized()
    s = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))).normalized()
    t = d.cross(s)
    ring = [s * math.cos(2 * math.pi * i / sides) * r + t * math.sin(2 * math.pi * i / sides) * r for i in range(sides)]
    for p, q in zip(ring, ring[1:] + ring[:1]):
        b.face([a + p, a + q, c + q, c + p], mat)
    b.face([c + p for p in ring], mat)
    b.face([a + p for p in ring[::-1]], mat)


def soft_box(b, x0, x1, y0, y1, z0, z1, r, mat, steps=4):
    """Ящик со скруглёнными рёбрами вдоль Y и сверху."""
    shape = []
    for cx, cz, a0 in ((x1 - r, z0 + r * 0.4, -90), (x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r * 0.4, 180)):
        for i in range(steps + 1):
            a = math.radians(a0 + 90 * i / steps)
            shape.append((cx + r * math.cos(a), cz + r * (0.4 if cz < z0 + r else 1) * math.sin(a)))
    rings = []
    for y, k in ((y0, 1.0), (y0 + r * 0.3, 0.45), (y0 + r, 0.0), (y1 - r, 0.0), (y1 - r * 0.3, 0.45), (y1, 1.0)):
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        sx, sz = 1 - k * 1.1 * r / (x1 - x0), 1 - k * 1.1 * r / (z1 - z0)
        rings.append([(cx + (x - cx) * sx, y, cz + (z - cz) * sz) for x, z in shape])
    for p, q in zip(rings, rings[1:]):
        for i in range(len(shape)):
            k = (i + 1) % len(shape)
            b.face([p[k], q[k], q[i], p[i]][::-1], mat)
    b.face(rings[0], mat)
    b.face(rings[-1][::-1], mat)


# ---------- препятствия ----------
def pulpulak():
    """Каменный питьевой фонтанчик с хачкарной резьбой."""
    b = Build()
    b.soft = True
    b.box(-0.92, 0.92, 0.0, 0.9, 0, 0.12, "basalt", "d")
    b.box(-0.8, 0.8, 0.08, 0.82, 0.12, 0.2, "basalt", "d")
    b.box(-0.66, 0.66, 0.16, 0.74, 0.2, 0.66, "tuff_ochre", "db")
    for x in (-0.44, 0.0, 0.44):  # резные розетки
        for r, out in ((0.17, 0.02), (0.12, 0.035), (0.06, 0.05)):
            ring = [(x + r * math.cos(math.pi * i / 8), 0.16 - out, 0.43 + r * math.sin(math.pi * i / 8)) for i in range(16)]
            b.face(ring, "trim")
            for p, q in zip(ring, ring[1:] + ring[:1]):
                b.face([p, (p[0], 0.16, p[2]), (q[0], 0.16, q[2]), q], "trim")
    b.box(-0.76, 0.76, 0.1, 0.8, 0.66, 0.78, "trim")
    b.lathe(0, 0.45, [(0.42, 0.78), (0.46, 0.86), (0.42, 0.88), (0.36, 0.82), (0.0, 0.79)], "trim", 24)
    b.tube(0, 0.45, 0.78, 0.92, 0.035, 0.03, "chrome", 10)
    b.lathe(0, 0.45, [(0.022, 0.92), (0.018, 1.02), (0.03, 1.09), (0.05, 1.05), (0.075, 0.96), (0.085, 0.84)], "water", 10)
    return b


def melons():
    """Ящик с арбузами."""
    b = Build()
    rng = random.Random(4)
    for z in (0.03, 0.2, 0.37):
        for y in (0.02, 0.86):
            b.box(-0.97, 0.97, y, y + 0.025, z, z + 0.13, "crate")
        for x in (-0.97, 0.945):
            b.box(x, x + 0.025, 0.045, 0.86, z, z + 0.13, "crate")
    for x in (-0.95, -0.02, 0.89):
        for y in (0.045, 0.82):
            b.box(x, x + 0.06, y, y + 0.04, 0, 0.52, "crate")
    b.box(-0.95, 0.95, 0.04, 0.86, 0.3, 0.32, "crate")
    soft = Build()
    for i in range(8):
        x, y = -0.7 + 0.47 * (i % 4), 0.25 + 0.42 * (i // 4)
        r = rng.uniform(0.22, 0.25)
        ball(soft, x + rng.uniform(-0.02, 0.02), y, 0.52 + rng.uniform(0, 0.03), r, r * 0.95, r * 0.92, "melon", 18, 12)
    for x, y in ((-0.45, 0.45), (0.05, 0.42), (0.5, 0.47)):
        ball(soft, x, y, 0.75, 0.22, 0.21, 0.2, "melon", 18, 12)
    b.add(soft)
    b.soft = True
    return b


def roadworks():
    b = Build()
    b.soft = True
    for x in (-0.86, 0.86):
        b.box(x - 0.045, x + 0.045, 0.2, 0.28, 0.02, 0.92, "white")
        b.box(x - 0.09, x + 0.09, 0.0, 0.58, 0, 0.07, "rubber")
        b.lathe(x, 0.24, [(0.09, 0.9), (0.1, 0.94), (0.1, 1.06), (0.06, 1.12), (0, 1.13)], "beacon", 14)
    for z in (0.3, 0.62):
        b.box(-1.05, 1.05, 0.14, 0.18, z, z + 0.23, "chevron")
    return b


def wash():
    """Бельё поперёк дороги."""
    b = Build()
    for x in (-1.12, 1.12):
        b.tube(x, 0.2, 0, 2.72, 0.05, 0.045, "post", 10, True)
    pipe(b, (-1.12, 0.2, 2.6), (1.12, 0.2, 2.6), 0.008, "cloth1", 5)

    def cloth(x0, x1, low, mat, sag=0.03, nx=8, nz=6):
        grid = [[(x0 + (x1 - x0) * i / nx, 0.2 + 0.05 * math.sin(i * 1.7 + x0 * 5) * (1 - j / nz) + 0.02 * math.sin(i * 0.9), low + (2.59 - low) * j / nz - sag * math.sin(math.pi * i / nx) * (j / nz)) for i in range(nx + 1)] for j in range(nz + 1)]
        for j in range(nz):
            for i in range(nx):
                b.face([grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]], mat)

    cloth(-1.02, -0.2, 1.16, "sheet")
    cloth(-0.12, 0.4, 1.72, "cloth3")
    for x0, x1, z0 in ((-0.24, -0.12, 2.2), (0.4, 0.52, 2.2)):  # рукава
        b.face([(x0, 0.2, z0), (x1, 0.2, z0), (x1, 0.2, 2.56), (x0, 0.2, 2.56)], "cloth3")
    cloth(0.62, 0.8, 1.3, "cloth2", 0, 3)
    cloth(0.84, 1.02, 1.3, "cloth2", 0, 3)
    cloth(0.62, 1.02, 2.28, "cloth2", 0.01, 5, 2)
    for x in (-0.98, -0.6, -0.24, -0.08, 0.36, 0.66, 0.98):
        b.box(x - 0.012, x + 0.012, 0.18, 0.22, 2.55, 2.65, "crate")
    b.soft = True
    return b


def vine():
    """Навес с виноградом."""
    b = Build()
    rng = random.Random(9)
    for y in (0.08, 1.0):
        for x in (-1.12, 1.12):
            b.box(x - 0.055, x + 0.055, y - 0.055, y + 0.055, 0, 2.5, "post")
        b.box(-1.22, 1.22, y - 0.05, y + 0.05, 2.44, 2.54, "post")
    for i in range(6):
        x = -1.05 + 0.42 * i
        b.box(x - 0.025, x + 0.025, -0.02, 1.1, 2.54, 2.59, "post")
    from mathutils import Euler, Vector
    from trees import leaf_shape

    shape = leaf_shape("plane")[::2]
    for i in range(620):
        x, y = rng.uniform(-1.25, 1.25), rng.uniform(-0.12, 1.18)
        z = 2.56 + rng.uniform(-0.12, 0.2) - (0.5 * rng.random() ** 2 if y < 0.1 or abs(x) > 1.05 else 0)
        turn = Euler((rng.gauss(0.5, 0.6), rng.gauss(0, 0.5), rng.uniform(0, 6.28))).to_matrix()
        size = rng.uniform(0.065, 0.11)
        b.face([turn @ Vector((px * size, py * size, 0.2 * abs(px) * size)) + Vector((x, y, z)) for px, py in shape], rng.choice(["vine1", "vine2", "vine3"]))
    for x, y in ((-0.82, 0.12), (-0.42, 0.62), (-0.05, 0.1), (0.35, 0.5), (0.78, 0.14), (0.05, 0.9), (-0.8, 0.9), (0.8, 0.85)):
        top, long = 2.42, rng.uniform(0.75, 1.05)
        for k in range(24):
            t = rng.random()
            r = 0.17 * (1 - t) ** 0.7 + 0.02
            a = rng.uniform(0, 6.28)
            ball(b, x + r * math.cos(a), y + r * math.sin(a), top - t * long, 0.052, 0.052, 0.056, "grape", 7, 4)
    b.soft = True
    return b


def van():
    """Маршрутка."""
    from cars import curve, wheel

    b = Build()
    b.soft = True
    long, wide, top = 5.5, 0.98, 2.24
    roof = curve([(0, 2.18), (0.25, top), (3.9, top), (4.35, 2.08), (4.75, 1.32), (5.2, 1.06), (5.5, 0.82)])
    belt = curve([(0, 1.2), (3.9, 1.2), (4.7, 1.1), (5.5, 0.8)])
    stations = [0, 0.04, 0.12, 0.3, 0.62, 1.0, 1.5, 1.62, 2.1, 2.55, 2.67, 3.1, 3.5, 3.9, 4.1, 4.3, 4.5, 4.7, 4.85, 5.0, 5.15, 5.3, 5.42, 5.5]

    def plan(y):
        e, f = max(0.0, 0.2 - y) / 0.2, max(0.0, y - 4.6) / 0.9
        return wide * (1 - 0.07 * e * e - 0.24 * f**2.2)

    def section(y):
        w, z1, z2 = plan(y), belt(y), max(roof(y), belt(y) + 0.015)
        k = min(1.0, (z2 - z1) / 1.0)
        return [(0, 0.24), (w * 0.9, 0.24), (w * 0.985, 0.34), (w, 0.62), (w, z1 - 0.08), (w * 0.985, z1), (w * (1 - 0.05 * k), z1 + (z2 - z1) * 0.62), (w * (1 - 0.1 * k), z1 + (z2 - z1) * 0.86), (w * (0.8 - 0.05 * k), z2 - 0.012 * k), (w * 0.4, z2 + 0.012), (0, z2 + 0.018)]

    for ya, yb in zip(stations, stations[1:]):
        pa, pb, y = section(ya), section(yb), (ya + yb) / 2
        for k in range(len(pa) - 1):
            mat = "van"
            if k == 5 and 0.3 < y < 4.5 and not (1.5 < y < 1.62 or 2.55 < y < 2.67 or 3.5 < y < 3.7):
                mat = "carglass"
            if k >= 7 and 4.0 < y < 4.72:
                mat = "carglass"
            if k < 2:
                mat = "trimblack"
            q = [(pa[k][0], ya, pa[k][1]), (pb[k][0], yb, pb[k][1]), (pb[k + 1][0], yb, pb[k + 1][1]), (pa[k + 1][0], ya, pa[k + 1][1])]
            b.face(q, mat)
            b.face([(-x, yy, z) for x, yy, z in q[::-1]], mat)
    p = section(0)
    b.face([(x, 0, z) for x, z in p] + [(-x, 0, z) for x, z in p[-2:0:-1]], "van")
    for x0, x1 in ((-0.76, -0.06), (0.06, 0.76)):  # задние двери с окнами
        b.box(x0, x1, -0.015, 0.02, 1.24, 1.86, "carglass", "b")
        bar(b, [(x0, 1.24), (x0, 1.86), (x1, 1.86), (x1, 1.24)], 0.03, -0.025, 0.0, "trimblack", True)
    b.box(-0.008, 0.008, -0.01, 0.01, 0.42, 2.12, "trimblack", "b")
    for x in (-1, 1):
        a, c = sorted((x * 0.8, x * 0.93))
        b.box(a, c, -0.03, 0.05, 0.78, 1.14, "taillight", "b")
        for y in (1.15, 4.35):
            wheel(b, x * (wide + 0.01), y, 0.35, x)
        a, c = sorted((x * wide, x * (wide + 0.2)))
        b.box(a, c, 3.98, 4.12, 1.22, 1.5, "trimblack")
    b.box(-0.95, 0.95, -0.09, 0.05, 0.3, 0.46, "trimblack")
    b.box(-0.27, 0.27, -0.03, 0.0, 0.62, 0.74, "plate", "b")
    b.box(-0.36, 0.36, -0.03, 0.0, 1.9, 2.1, "sign_dark", "b")
    b.texts = [("101", 0, -0.03, 2.0, 0.6, 0.15, "led")]
    return b


def trolleybus():
    b = Build()
    long, wide, top = 12.0, 1.13, 2.62
    body = Build()
    soft_box(body, -wide, wide, 0.0, long, 0.24, top, 0.2, "bus", 5)
    b.add(body)
    # окна по бокам: чёрная лента и стёкла
    for side in (-1, 1):
        x = side * (wide + 0.004)
        order = (lambda q: q) if side > 0 else (lambda q: q[::-1])
        b.face(order([(x, 0.45, 1.24), (x, 11.5, 1.24), (x, 11.5, 2.2), (x, 0.45, 2.2)]), "trimblack")
        y = 0.55
        for i, w in enumerate((1.35, 1.0, 1.35, 1.35, 1.0, 1.35, 1.35, 1.0)):
            door = w == 1.0 and side > 0
            low = 0.42 if door else 1.3
            x2 = side * (wide + 0.012)
            b.face(order([(x2, y, low), (x2, y + w - 0.08, low), (x2, y + w - 0.08, 2.14), (x2, y, 2.14)]), "busglass")
            if door:
                b.box(min(x2, x2 - side * 0.02), max(x2, x2 - side * 0.02) + 0.004, y + w / 2 - 0.06, y + w / 2 - 0.02, low, 2.14, "trimblack")
            y += w + 0.05
        for y in (2.35, 8.9):
            ring = [(x + side * 0.006, y + 0.56 * math.cos(math.pi * i / 12), 0.42 + 0.56 * math.sin(math.pi * i / 12)) for i in range(13)] + [(x + side * 0.006, y - 0.56, 0.24), (x + side * 0.006, y + 0.56, 0.24)]
            b.face(order(ring), "trimblack")
            from cars import wheel

            wheel(b, side * (wide + 0.03), y, 0.46, side)
    # корма
    b.box(-0.92, 0.92, -0.012, 0.05, 1.42, 2.12, "busglass", "b")
    bar(b, [(-0.92, 1.42), (-0.92, 2.12), (0.92, 2.12), (0.92, 1.42)], 0.05, -0.022, 0.02, "trimblack", True)
    b.box(-0.5, 0.5, -0.03, 0.05, 2.22, 2.44, "sign_dark", "b")
    b.texts = [("ԿԵՆՏՐՈՆ", 0, -0.03, 2.33, 0.9, 0.13, "led")]
    for x in (-1, 1):
        a, c = sorted((x * 0.82, x * 0.98))
        b.box(a, c, -0.015, 0.06, 0.78, 1.18, "taillight", "b")
        b.box(a, c, -0.015, 0.06, 0.64, 0.76, "beacon", "b")
        b.box(a, c, -0.012, 0.06, 2.24, 2.36, "taillight", "b")
    for z in (0.62, 0.72, 0.82, 0.92):
        b.box(-0.55, 0.55, -0.012, 0.02, z, z + 0.045, "trimblack", "b")
    b.box(-1.0, 1.0, -0.06, 0.1, 0.28, 0.46, "trimblack")
    b.box(-0.28, 0.28, -0.075, -0.05, 0.32, 0.44, "plate", "b")
    b.box(-0.008, 0.008, -0.008, 0.02, 0.5, 1.4, "trimblack", "b")
    # крыша: дорожка, кожухи, штанги с усами
    b.box(-0.62, 0.62, 0.5, 3.4, top, top + 0.07, "tin", "d")
    b.box(-0.7, 0.7, 6.2, 8.2, top, top + 0.075, "tin", "d")
    b.box(-0.5, 0.5, 9.2, 10.6, top, top + 0.07, "white", "d")
    for x in (-0.28, 0.28):
        b.box(x - 0.09, x + 0.09, 4.2, 4.6, top, top + 0.2, "rubber")
        pipe(b, (x, 4.4, top + 0.16), (x * 1.25, 0.1, top + 0.62), 0.028, "rubber", 6)
        pipe(b, (x * 1.25, 0.1, top + 0.62), (x * 1.25, 0.1, top + 0.5), 0.05, "rubber", 6)
        pipe(b, (x * 1.25, 0.12, top + 0.6), (x * 1.0, -0.04, 1.3), 0.008, "rubber", 4)
    b.soft = True
    return b


def scaffold():
    """Дощатый заезд на строительных лесах: сверху 2.7 м."""
    b = Build()
    slope = 2.7 / 6.0
    for i in range(9):
        x0 = -1.1 + i * 0.246
        for k in range(3):
            y0, y1 = k * 2.0 + 0.02, k * 2.0 + 1.98
            lift = 0.01 * ((i * 7 + k * 3) % 3)
            z0, z1 = y0 * slope + lift, y1 * slope + lift
            q = [(x0, y0, z0), (x0 + 0.232, y0, z0), (x0 + 0.232, y1, z1), (x0, y1, z1)]
            b.face(q, "plank")
            b.face([(x, y, z - 0.045) for x, y, z in q[:2][::-1]] + [q[0], q[1]], "plank")
    for i in range(13):
        y = 0.35 + i * 0.44
        b.box(-1.08, 1.08, y, y + 0.05, y * slope + 0.02, y * slope + 0.06, "crate")
    for side in (-1, 1):
        x = side * 1.13
        for y in (1.0, 2.6, 4.2, 5.9):
            pipe(b, (x, y, 0), (x, y, y * slope + (0.9 if y > 5 else 0.75)), 0.028, "scaffold", 8)
            b.box(x - 0.09, x + 0.09, y - 0.09, y + 0.09, 0, 0.02, "tin")
        pipe(b, (x, 0.9, 0.9 * slope + 0.7), (x, 5.95, 5.95 * slope + 0.7), 0.026, "scaffold", 8)
        pipe(b, (x, 0.05, 0.0), (x, 6.0, 2.62), 0.03, "scaffold", 8)
        for y in (1.0, 2.6, 4.2):
            pipe(b, (x, y, 0.08), (x, y + 1.6, (y + 1.6) * slope - 0.1), 0.022, "scaffold", 6)
        pipe(b, (x, 1.0, 0.25), (x, 5.9, 0.25), 0.022, "scaffold", 6)
    for y in (2.6, 4.2, 5.9):
        pipe(b, (-1.13, y, 0.25), (1.13, y, y * slope - 0.15), 0.02, "scaffold", 6)
    b.soft = True
    return b


# ---------- на тротуаре ----------
def lantern(heads=3, high=4.6):
    """Чугунный фонарь с гранёными плафонами."""
    b = Build()
    b.soft = True
    b.lathe(0, 0, [(0.24, 0), (0.24, 0.18), (0.17, 0.26), (0.19, 0.5), (0.13, 0.62), (0.085, 0.8), (0.07, 1.2), (0.095, 1.24), (0.07, 1.3), (0.05, high - 0.7), (0.09, high - 0.62), (0.06, high - 0.5), (0.05, high)], "castiron", 14)
    spots = [(0, high)]
    for i in range(heads - 1):
        side = -1 if i % 2 else 1
        out = 0.46 + 0.3 * (i // 2)
        pipe(b, (0, 0, high - 0.55), (side * out * 0.7, 0, high - 0.62), 0.028, "castiron")
        pipe(b, (side * out * 0.7, 0, high - 0.62), (side * out, 0, high - 0.4 - 0.1 * (i // 2)), 0.028, "castiron")
        spots.append((side * out, high - 0.4 - 0.1 * (i // 2)))
    for x, z in spots:
        b.lathe(x, 0, [(0.05, z), (0.12, z + 0.04), (0.13, z + 0.08)], "castiron", 6)
        b.lathe(x, 0, [(0.125, z + 0.08), (0.19, z + 0.46)], "lampglass", 6)
        b.lathe(x, 0, [(0.22, z + 0.46), (0.21, z + 0.5), (0.1, z + 0.62), (0.03, z + 0.66), (0.03, z + 0.74), (0, z + 0.76)], "castiron", 6)
    return b


def bench():
    b = Build()
    for y in (-0.75, 0.75):
        b.box(-0.28, 0.28, y - 0.05, y + 0.05, 0, 0.4, "castiron")
        b.box(0.22, 0.3, y - 0.05, y + 0.05, 0.4, 0.86, "castiron")
    for x in (-0.24, -0.12, 0.0, 0.12):
        b.box(x, x + 0.1, -0.95, 0.95, 0.42, 0.46, "plank")
    for z in (0.56, 0.7):
        b.box(0.2, 0.23, -0.95, 0.95, z, z + 0.1, "plank")
    return b


def cafe(canopy="awning_red"):
    """Столик под зонтом: в Ереване такие от апреля до ноября."""
    b = Build()
    b.soft = True
    b.tube(0, 0, 0, 2.6, 0.03, 0.03, "tin", 8)
    b.tube(0, 0, 0, 0.09, 0.3, 0.28, "plinth", 14, True)
    n = 8
    ring = [(1.35 * math.cos(2 * math.pi * (i + 0.5) / n), 1.35 * math.sin(2 * math.pi * (i + 0.5) / n)) for i in range(n)]
    for (xa, ya), (xb, yb) in zip(ring, ring[1:] + ring[:1]):
        b.face([(xa, ya, 2.18), (xb, yb, 2.18), (0, 0, 2.72)], canopy)
        b.face([(xb, yb, 2.17), (xa, ya, 2.17), (0, 0, 2.68)], canopy)
        b.face([(xa, ya, 2.0), (xb, yb, 2.0), (xb, yb, 2.18), (xa, ya, 2.18)], canopy)
    b.tube(0, 0, 0.7, 0.735, 0.42, 0.42, "tabletop", 20, True)
    for x, y in ((0.75, 0.1), (-0.75, -0.1), (0.05, -0.8)):
        b.box(x - 0.2, x + 0.2, y - 0.2, y + 0.2, 0.43, 0.47, "wicker")
        a = math.atan2(y, x)
        cx, cy = x + 0.19 * math.cos(a), y + 0.19 * math.sin(a)
        b.box(cx - (0.03 if abs(x) > abs(y) else 0.2), cx + (0.03 if abs(x) > abs(y) else 0.2), cy - (0.2 if abs(x) > abs(y) else 0.03), cy + (0.2 if abs(x) > abs(y) else 0.03), 0.47, 0.88, "wicker")
        for dx in (-0.17, 0.17):
            for dy in (-0.17, 0.17):
                b.tube(x + dx, y + dy, 0, 0.43, 0.014, 0.014, "castiron", 5)
    return b


def flower_stand():
    """Цветочница: вёдра с букетами на ступенях."""
    b = Build()
    rng = random.Random(2)
    for i in range(3):
        b.box(-0.3 + 0.25 * i, 0.5, -1.0, 1.0, 0.22 * i, 0.22 * (i + 1), "plank", "d")
        for k in range(5):
            x, y, z = -0.17 + 0.25 * i, -0.82 + 0.41 * k, 0.22 * (i + 1)
            b.tube(x, y, z, z + 0.26, 0.085, 0.11, "tin", 10)
            hue = rng.choice(["flower", "cloth1", "bloom2", "bloom3"])
            for _ in range(24):
                a, r, h = rng.uniform(0, 6.28), rng.uniform(0, 0.19), rng.uniform(0.3, 0.55)
                s = rng.uniform(0.03, 0.05)
                p, q = x + r * math.cos(a), y + r * math.sin(a)
                b.face([(p - s, q - s, z + h), (p + s, q - s, z + h - 0.01), (p + s, q + s, z + h + 0.02), (p - s, q + s, z + h + 0.02)], rng.choice([hue, hue, "leaf"]))
    return b


def flag(high=9.0):
    """Флагшток с флагом Армении."""
    b = Build()
    b.soft = True
    b.lathe(0, 0, [(0.2, 0), (0.2, 0.3), (0.07, 0.42), (0.05, high), (0.07, high + 0.05), (0, high + 0.12)], "tin", 10)
    nx = 10
    for band, mat in enumerate(("flag_orange", "flag_blue", "flag_red")):
        z0 = high - 1.5 + band * 0.46
        for i in range(nx):
            def at(k, z):
                x = 0.05 + 2.4 * k / nx
                return (x, 0.16 * math.sin(k * 0.95) * (k / nx) ** 0.5, z - 0.12 * (k / nx) ** 2)

            b.face([at(i, z0), at(i + 1, z0), at(i + 1, z0 + 0.46), at(i, z0 + 0.46)], mat)
    return b


# ---------- материалы только для вещей ----------
def paints():
    from palette import materials
    from stage import paint, stone

    def banded(name, bands, rough=0.3, dust=0.5):
        """Полосы краски по высоте: [(от какой высоты, цвет), …]."""
        n = Nodes(name)
        z = n("ShaderNodeSeparateXYZ", Vector=n("ShaderNodeNewGeometry").outputs["Position"]).outputs[2]
        base = rgb(bands[0][1])
        for low, color in bands[1:]:
            base = n.mix(n.math("GREATER_THAN", z, low), base, rgb(color))
        base = n.mix(n.ramp(z, 0.25, 0.9, dust, 0.0), base, (0.17, 0.15, 0.13, 1))
        return n.finish(base, rough, mean=rgb(bands[1][1] if len(bands) > 1 else bands[0][1]), Coat_Weight=0.5, Coat_Roughness=0.06)

    def melon():
        n = Nodes("melon")
        p = n("ShaderNodeNewGeometry").outputs["Position"]
        wave = n("ShaderNodeTexWave", {"bands_direction": "X"}, Vector=p, Scale=3.6, Distortion=5.0, Detail=3.0, Detail_Scale=2.2).outputs[1]
        return n.finish(n.mix(n.ramp(wave, 0.42, 0.6), rgb("#16351a"), rgb("#6f9a4a")), 0.32, mean=rgb("#35592c"))

    def wood(name, light, dark, along=(1, 0.06, 1), rough=0.75):
        n = Nodes(name)
        p = n("ShaderNodeVectorMath", {"operation": "MULTIPLY"}, **{"0": n("ShaderNodeNewGeometry").outputs["Position"], "1": along}).outputs[0]
        grain = n.noise(p, 26.0, 5.0, 0.6)
        each = n("ShaderNodeTexWhiteNoise", {"noise_dimensions": "1D"}, W=n.math("FLOOR", n.math("MULTIPLY", n("ShaderNodeSeparateXYZ", Vector=p).outputs[0], 4.06))).outputs[0]
        base = n.mix(n.ramp(grain, 0.35, 0.65), rgb(dark), rgb(light))
        base = n.mix(n.math("MULTIPLY", each, 0.35), base, n.mix(1.0, base, (0.6, 0.56, 0.52, 1), "MULTIPLY"))
        return n.finish(base, rough, grain, 0.004, mean=rgb(light))

    def chevron():
        n = Nodes("chevron")
        p = n("ShaderNodeSeparateXYZ", Vector=n("ShaderNodeNewGeometry").outputs["Position"])
        k = n.math("FRACT", n.math("MULTIPLY", n.math("ADD", p.outputs[0], p.outputs[2]), 2.9))
        return n.finish(n.mix(n.math("GREATER_THAN", k, 0.5), rgb("#e9e6df"), rgb("#c01f1f")), 0.35, mean=rgb("#d0706c"))

    def glow(name, color, power):
        n = Nodes(name)
        return n.finish(rgb("#101010"), 0.4, mean=rgb(color), Emission_Color=rgb(color), Emission_Strength=power)

    return {
        "van": banded("van", [(0, "#d99a10"), (0.0, "#e8ab18")]),
        "bus": banded("bus", [(0, "#174f8f"), (0.0, "#1c62ad"), (1.02, "#d9a21a"), (1.1, "#dedcd6")]),
        "busglass": materials_glass(),
        "melon": melon(), "chevron": chevron(),
        "crate": wood("crate", "#b98d58", "#8a6237", (0.06, 1, 1)), "plank": wood("plank", "#a9825a", "#6f4f33"), "post": wood("post", "#8a6a48", "#5b4430", (1, 1, 0.05)),
        "rubber": paint("rubber", "#222224", 0.7), "beacon": paint("beacon", "#e07a10", 0.2),
        "scaffold": paint("scaffold", "#8f979c", 0.35, 0.6, 0.4), "castiron": paint("castiron", "#1e2422", 0.4, 0.4, 0.3),
        "lampglass": paint("lampglass", "#dcd6c4", 0.2), "water": paint("water", "#c9dde4", 0.05),
        "sheet": paint("sheet", "#dcdcd8", 0.9), "tabletop": paint("tabletop", "#d8d4ca", 0.3), "wicker": wood("wicker", "#8f6a42", "#5f432a"),
        "vine1": paint("vine1", "#4c6f28", 0.5), "vine2": paint("vine2", "#5f8433", 0.5), "vine3": paint("vine3", "#3e5c22", 0.5),
        "grape": paint("grape", "#2e1230", 0.25), "bloom2": paint("bloom2", "#d9a02a", 0.6), "bloom3": paint("bloom3", "#a24a86", 0.6),
        "led": glow("led", "#ff8a1c", 2.4),
        "flag_red": paint("flag_red", "#b3101c", 0.8), "flag_blue": paint("flag_blue", "#12308c", 0.8), "flag_orange": paint("flag_orange", "#e08a10", 0.8),
    }


def materials_glass():
    from stage import window

    return window("busglass", "#11171b", curtain=False)


OBSTACLES = {"pulpulak": pulpulak, "melons": melons, "roadworks": roadworks, "laundry": wash, "vine": vine, "marshrutka": van, "trolleybus": trolleybus, "scaffold": scaffold}
SIDEWALK = {"lantern": lantern, "lantern5": lambda: lantern(5, 5.6), "bench": bench, "cafe": cafe, "cafe2": lambda: cafe("awning_green"), "flowers": flower_stand, "flag": flag}
