"""Машины без марок: седан, внедорожник, хэтчбек, маршрутка, троллейбус. Нос смотрит в +Y."""

import math

import numpy as np

from stage import Build, Nodes, dirt, rgb


def curve(points):
    """Плавная линия через точки (y, значение)."""
    ys, vs = zip(*points)
    ys, vs = np.array(ys, float), np.array(vs, float)
    slopes = np.gradient(vs, ys)
    for i in range(len(vs) - 1):  # без выбросов между точками
        d = (vs[i + 1] - vs[i]) / (ys[i + 1] - ys[i])
        if abs(d) < 1e-9:
            slopes[i] = slopes[i + 1] = 0
        else:
            slopes[i] = np.clip(slopes[i] / d, 0, 3) * d
            slopes[i + 1] = np.clip(slopes[i + 1] / d, 0, 3) * d

    def at(y):
        i = int(np.clip(np.searchsorted(ys, y) - 1, 0, len(ys) - 2))
        h = ys[i + 1] - ys[i]
        t = np.clip((y - ys[i]) / h, 0, 1)
        return float(vs[i] * (1 + 2 * t) * (1 - t) ** 2 + slopes[i] * h * t * (1 - t) ** 2 + vs[i + 1] * t * t * (3 - 2 * t) + slopes[i + 1] * h * t * t * (t - 1))

    return at


SHAPES = {
    # y от зада к носу. hood — верх кузова без кабины, roof — крыша, glass — где кабина
    "sedan": dict(length=4.6, wide=0.89, belt=[(-2.3, 0.86), (-1.6, 0.95), (0.6, 0.92), (1.6, 0.8), (2.3, 0.6)],
                  roof=[(-2.3, 0.88), (-1.72, 1.0), (-0.95, 1.4), (-0.2, 1.46), (0.35, 1.41), (1.12, 0.97), (1.7, 0.86), (2.3, 0.62)],
                  cabin=(-1.72, 1.15), wheels=(-1.36, 1.38), radius=0.32),
    "hatch": dict(length=4.1, wide=0.87, belt=[(-2.05, 0.98), (-1.4, 1.0), (0.6, 0.94), (1.5, 0.82), (2.05, 0.6)],
                  roof=[(-2.05, 1.0), (-1.72, 1.38), (-1.0, 1.5), (0.1, 1.5), (0.45, 1.43), (1.2, 0.99), (1.6, 0.88), (2.05, 0.62)],
                  cabin=(-2.0, 1.22), wheels=(-1.25, 1.25), radius=0.31),
    "suv": dict(length=4.8, wide=0.95, belt=[(-2.4, 1.1), (-1.6, 1.14), (0.7, 1.1), (1.7, 1.02), (2.4, 0.86)],
                roof=[(-2.4, 1.12), (-2.15, 1.72), (-1.2, 1.84), (0.2, 1.82), (0.6, 1.74), (1.25, 1.18), (1.9, 1.08), (2.4, 0.88)],
                cabin=(-2.36, 1.28), wheels=(-1.42, 1.45), radius=0.38),
}


def wheel(b, x, y, radius, side):
    """Колесо: шина и диск со спицами."""
    steps = 20
    ring = [(math.cos(2 * math.pi * i / steps), math.sin(2 * math.pi * i / steps)) for i in range(steps)]
    out, back = x, x - side * 0.2
    for (c0, s0), (c1, s1) in zip(ring, ring[1:] + ring[:1]):
        def at(r, d, c, s):
            return (d, y + c * r, radius + s * r)

        order = (lambda q: q) if side > 0 else (lambda q: q[::-1])
        b.face(order([at(radius, back, c1, s1), at(radius, back, c0, s0), at(radius, out - side * 0.03, c0, s0), at(radius, out - side * 0.03, c1, s1)]), "tyre")
        b.face(order([at(radius, out - side * 0.03, c1, s1), at(radius, out - side * 0.03, c0, s0), at(radius * 0.68, out, c0, s0), at(radius * 0.68, out, c1, s1)]), "tyre")
        b.face(order([at(radius * 0.68, out, c1, s1), at(radius * 0.68, out, c0, s0), at(radius * 0.6, out - side * 0.04, c0, s0), at(radius * 0.6, out - side * 0.04, c1, s1)]), "rim")
        b.face(order([(out - side * 0.06, y, radius), at(radius * 0.6, out - side * 0.04, c1, s1), at(radius * 0.6, out - side * 0.04, c0, s0)][::1]), "rimface")


def car(kind="sedan", paint="car_white", taxi=False):
    s = SHAPES[kind]
    b = Build()
    b.soft = True
    half, wide = s["length"] / 2, s["wide"]
    belt, roof = curve(s["belt"]), curve(s["roof"])
    c0, c1 = s["cabin"]
    stations = sorted({*np.round(np.linspace(-half, half, 47), 3), c0, c1, -half + 0.04, half - 0.04, -half + 0.12, half - 0.12})

    def plan(y):  # полуширина: скругление к бамперам
        e = max(0.0, abs(y) - (half - 0.75)) / 0.75
        return wide * (1 - 0.26 * e**2.6)

    def section(y):
        w, z1, z2 = plan(y), belt(y), max(roof(y), belt(y) + 0.01)
        cab = max(0.0, min(1.0, (z2 - z1) / 0.4))
        low = 0.2 + 0.12 * max(0.0, (abs(y) - (half - 0.6)) / 0.6) ** 2
        top = w * (1 - 0.27 * cab)
        points = [(0.0, low), (w * 0.86, low), (w * 0.965, low + 0.1), (w * 0.985, low + 0.24), (w, z1 * 0.72), (w * 0.985, z1 - 0.07), (w * 0.95, z1)]
        rise = z2 - z1
        points += [(w * 0.93 + (top - w * 0.93) * 0.5, z1 + rise * 0.46), (top, z1 + rise * 0.84), (top * 0.93, z1 + rise * 0.96), (top * 0.6, z2 + 0.012), (0.0, z2 + 0.02)]
        return points

    def zone(y, k):
        """k — номер полосы сечения снизу вверх."""
        inside = c0 < y < c1
        slope = (roof(y + 0.05) - roof(y - 0.05)) / 0.1
        if inside and k in (6, 7):
            pillar = any(abs(y - p) < 0.045 for p in (c0 + (c1 - c0) * 0.33, c0 + (c1 - c0) * 0.62)) or roof(y) - belt(y) < 0.13
            return "carglass" if not pillar else ("trimblack" if roof(y) - belt(y) >= 0.13 else paint)
        if inside and k >= 8 and abs(slope) > 0.42 and roof(y) - belt(y) > 0.06:
            return "carglass" if k > 8 else paint
        if k in (0, 1):
            return "trimblack"
        return paint

    for ya, yb in zip(stations, stations[1:]):
        pa, pb = section(ya), section(yb)
        for k in range(len(pa) - 1):
            mat = zone((ya + yb) / 2, k)
            q = [(pa[k][0], ya, pa[k][1]), (pb[k][0], yb, pb[k][1]), (pb[k + 1][0], yb, pb[k + 1][1]), (pa[k + 1][0], ya, pa[k + 1][1])]
            b.face(q, mat)
            b.face([(-x, y, z) for x, y, z in q[::-1]], mat)
    for y, order in ((-half, 1), (half, -1)):  # торцы
        p = section(y)
        shape = [(x, y, z) for x, z in p] + [(-x, y, z) for x, z in p[-2:0:-1]]
        b.face(shape[::order], paint)
    # задние фонари, номер, бампер, фары
    z = belt(-half)
    for side in (-1, 1):
        a, c = sorted((side * wide * 0.44, side * wide * 0.76))
        b.box(a, c, -half - 0.025, -half + 0.1, z - 0.2, z - 0.06, "taillight")
        a, c = sorted((side * wide * 0.7, side * wide * 0.86))
        b.box(a, c, -half + 0.05, -half + 0.3, z - 0.2, z - 0.07, "taillight")
        a, c = sorted((side * wide * 0.42, side * wide * 0.78))
        b.box(a, c, half - 0.1, half + 0.02, 0.56, 0.68, "headlight")
        for y in s["wheels"]:
            wheel(b, side * (wide + 0.012), y, s["radius"], side)
        # зеркала
        a, c = sorted((side * (wide + 0.0), side * (wide + 0.17)))
        b.box(a, c, c1 - 0.42, c1 - 0.3, belt(c1 - 0.4) + 0.06, belt(c1 - 0.4) + 0.2, paint)
        # ручки и порог
        for y in (c0 + (c1 - c0) * 0.36, c0 + (c1 - c0) * 0.66):
            a, c = sorted((side * wide * 0.99, side * (wide + 0.02)))
            b.box(a, c, y - 0.28, y - 0.12, belt(y) - 0.15, belt(y) - 0.12, "chrome")
    b.box(-0.27, 0.27, -half - 0.02, -half + 0.02, 0.46, 0.57, "plate")
    b.box(-wide * 0.7, wide * 0.7, -half - 0.03, -half + 0.05, 0.22, 0.36, "trimblack")
    b.box(-wide * 0.6, wide * 0.6, half - 0.05, half + 0.02, 0.3, 0.46, "trimblack")
    if taxi:
        b.box(-0.3, 0.3, -0.28, -0.1, roof(-0.2) + 0.03, roof(-0.2) + 0.2, "taxi")
        b.texts = [("ՏԱՔՍԻ", 0, -0.28, roof(-0.2) + 0.115, 0.5, 0.1, "letter_dark")]
    b.arches = [(y, s["radius"]) for y in s["wheels"]]
    return b


def car_paint(name, color, arches, length, metal=0.0):
    """Лак с отражением; вокруг колёс чёрные арки, на боках швы дверей и пыль снизу."""
    n = Nodes(name)
    p = n("ShaderNodeSeparateXYZ", Vector=n("ShaderNodeNewGeometry").outputs["Position"])
    x, y, z = p.outputs
    base = rgb(color)
    low = n.ramp(z, 0.25, 0.75, 0.5, 0.0)
    base = n.mix(low, base, (0.16, 0.14, 0.12, 1))
    dark = 0.0
    for at, radius in arches:
        d = n.math("SQRT", n.math("ADD", n.math("POWER", n.math("SUBTRACT", y, at), 2.0), n.math("POWER", n.math("SUBTRACT", z, radius), 2.0)))
        dark = n.math("MAXIMUM", dark, n.math("LESS_THAN", d, radius * 1.16))
    side = n.math("GREATER_THAN", n.math("ABSOLUTE", x), 0.7)
    seams = 0.0
    for at in (-0.62, 0.18, 0.98):
        seams = n.math("MAXIMUM", seams, n.math("LESS_THAN", n.math("ABSOLUTE", n.math("SUBTRACT", y, at)), 0.007))
    dark = n.math("MAXIMUM", dark, n.math("MULTIPLY", seams, side))
    trunk = n.math("MULTIPLY", n.math("LESS_THAN", y, -length / 2 + 0.2), n.math("LESS_THAN", n.math("ABSOLUTE", n.math("SUBTRACT", z, 0.62)), 0.006))
    dark = n.math("MAXIMUM", dark, trunk)
    base = n.mix(dark, base, (0.006, 0.006, 0.007, 1))
    rough = n.math("ADD", 0.22, n.math("MULTIPLY", low, 0.5))
    return n.finish(base, rough, metal=metal, mean=rgb(color), Coat_Weight=0.6, Coat_Roughness=0.04)
