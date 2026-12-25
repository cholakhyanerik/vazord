"""Детали фасадов: проёмы, окна, балконы, карнизы, магазины. Из них собираются дома."""

import math
import random

from stage import Build


def wall(b, x0, x1, z0, z1, mat, holes=(), y=0.0, depth=0.28, reveal=None, arch_steps=10):
    """Стена с проёмами. Проём: (слева, справа, низ, верх, арка?). Откосы уходят вглубь на depth."""
    reveal = reveal or mat
    holes = sorted(holes)
    edge = x0
    for left, right, low, high, arched in holes:
        b.face([(edge, y, z0), (left, y, z0), (left, y, z1), (edge, y, z1)], mat)
        if low > z0:
            b.face([(left, y, z0), (right, y, z0), (right, y, low), (left, y, low)], mat)
        back = y + depth
        if arched:
            radius, middle = (right - left) / 2, (left + right) / 2
            spring = high - radius
            curve = [(middle - radius * math.cos(math.pi * i / arch_steps), spring + radius * math.sin(math.pi * i / arch_steps)) for i in range(arch_steps + 1)]
            for (xa, za), (xb, zb) in zip(curve, curve[1:]):
                b.face([(xa, y, za), (xb, y, zb), (xb, y, z1), (xa, y, z1)], mat)
                b.face([(xa, y, za), (xa, back, za), (xb, back, zb), (xb, y, zb)], reveal)
        else:
            spring = high
            if high < z1:
                b.face([(left, y, high), (right, y, high), (right, y, z1), (left, y, z1)], mat)
            b.face([(left, y, high), (left, back, high), (right, back, high), (right, y, high)], reveal)
        b.face([(left, y, low), (left, back, low), (left, back, spring), (left, y, spring)], reveal)
        b.face([(right, back, low), (right, y, low), (right, y, spring), (right, back, spring)], reveal)
        b.face([(left, y, low), (right, y, low), (right, back, low), (left, back, low)], reveal)
        edge = right
    b.face([(edge, y, z0), (x1, y, z0), (x1, y, z1), (edge, y, z1)], mat)


def bar(b, points, width, y0, y1, mat, closed=False):
    """Рамка вдоль ломаной в плоскости стены: наличник или переплёт. width — внутрь от линии наружу."""
    pairs = list(zip(points, points[1:])) + ([(points[-1], points[0])] if closed else [])
    normals = []
    for (xa, za), (xb, zb) in pairs:
        length = math.hypot(xb - xa, zb - za) or 1
        normals.append((-(zb - za) / length, (xb - xa) / length))
    outer = []
    for i, (x, z) in enumerate(points):
        around = [normals[k] for k in ((i - 1) % len(pairs) if closed else i - 1, i) if 0 <= k < len(pairs)]
        nx, nz = sum(n[0] for n in around), sum(n[1] for n in around)
        k = width / max(1e-6, (nx * around[0][0] + nz * around[0][1]))
        outer.append((x + nx * k, z + nz * k))
    n = len(points)
    for i in range(len(pairs)):
        j = (i + 1) % n
        (xa, za), (xb, zb), (oa, pa), (ob, pb) = points[i], points[j], outer[i], outer[j]
        b.face([(xa, y0, za), (xb, y0, zb), (ob, y0, pb), (oa, y0, pa)], mat)
        b.face([(oa, y0, pa), (ob, y0, pb), (ob, y1, pb), (oa, y1, pa)], mat)
        b.face([(xb, y0, zb), (xa, y0, za), (xa, y1, za), (xb, y1, zb)], mat)


def outline(hole, steps=10, grow=0.0):
    """Контур проёма снизу слева по кругу до низа справа."""
    left, right, low, high, arched = hole
    left, right, high = left - grow, right + grow, high + grow
    if not arched:
        return [(left, low), (left, high), (right, high), (right, low)]
    radius, middle = (right - left) / 2, (left + right) / 2
    spring = high - radius
    return [(left, low)] + [(middle - radius * math.cos(math.pi * i / steps), spring + radius * math.sin(math.pi * i / steps)) for i in range(steps + 1)] + [(right, low)]


def glazing(b, hole, y, frame="frame", glass="glass", columns=2, transom=0.68, size=0.055, steps=10):
    """Стекло и рама в проёме."""
    left, right, low, high, arched = hole
    shape = outline(hole, steps)
    b.face([(x, y + 0.03, z) for x, z in reversed(shape)], glass)
    inner = shape[::-1]
    bar(b, inner, size, y - 0.02, y + 0.03, frame)
    b.box(left, right, y - 0.02, y + 0.03, low, low + size, frame, "bdlr")
    for i in range(1, columns):
        x = left + (right - left) * i / columns
        top = high - ((right - left) / 2 - math.sqrt(max(0, ((right - left) / 2) ** 2 - (x - (left + right) / 2) ** 2)) if arched else 0)
        b.box(x - size / 2, x + size / 2, y - 0.025, y + 0.03, low, top, frame, "bdt")
    if transom:
        z = low + (high - low) * transom
        b.box(left, right, y - 0.025, y + 0.03, z - size / 2, z + size / 2, frame, "blr")


def surround(b, hole, mat="trim", width=0.16, out=0.07, key=True, sill=True, hood=False, steps=10):
    """Каменный наличник, замковый камень, подоконник, сандрик."""
    left, right, low, high, arched = hole
    bar(b, outline(hole, steps), width, -out, 0.0, mat)
    middle = (left + right) / 2
    if key:
        b.box(middle - 0.13, middle + 0.13, -out - 0.06, 0, high - 0.02, high + width + 0.12, mat, "b")
    if sill:
        b.along([(out, low - 0.16), (out + 0.05, low - 0.1), (out + 0.12, low - 0.06), (out + 0.12, low)], left - width - 0.06, right + width + 0.06, mat)
        b.face([(left - width - 0.06, -out - 0.12, low), (right + width + 0.06, -out - 0.12, low), (right + width + 0.06, 0, low), (left - width - 0.06, 0, low)], mat)
    if hood:
        z = high + width + 0.1
        ledge(b, left - width - 0.12, right + width + 0.12, z, [(0.04, 0), (0.1, 0.05), (0.13, 0.1), (0.24, 0.16), (0.24, 0.22)], mat)


def ledge(b, x0, x1, z, profile, mat):
    """Профиль с крышкой сверху."""
    b.along([(a, z + h) for a, h in profile], x0, x1, mat)
    out, top = profile[-1][0], z + profile[-1][1]
    b.face([(x0, -out, top), (x1, -out, top), (x1, 0, top), (x0, 0, top)], mat)


def cornice(b, x0, x1, z, mat="trim", scale=1.0, dentils=True):
    k = scale
    ledge(b, x0, x1, z, [(0.05 * k, 0), (0.08 * k, 0.12 * k), (0.14 * k, 0.2 * k), (0.16 * k, 0.45 * k)], mat)
    ledge(b, x0, x1, z + 0.45 * k, [(0.5 * k, 0), (0.55 * k, 0.12 * k), (0.62 * k, 0.2 * k), (0.72 * k, 0.32 * k), (0.72 * k, 0.4 * k)], mat)
    b.face([(x0, 0, z + 0.45 * k), (x1, 0, z + 0.45 * k), (x1, -0.5 * k, z + 0.45 * k), (x0, -0.5 * k, z + 0.45 * k)], mat)
    if dentils:
        step, x = 0.42 * k, x0 + 0.12 * k
        while x + 0.2 * k < x1:
            b.box(x, x + 0.2 * k, -0.42 * k, -0.1 * k, z + 0.22 * k, z + 0.45 * k, mat, "bt")
            x += step
    return z + 0.85 * k


BALUSTER = [(0.05, 0), (0.05, 0.05), (0.035, 0.09), (0.065, 0.24), (0.05, 0.36), (0.03, 0.5), (0.05, 0.56), (0.05, 0.62)]


def balustrade(b, x0, x1, y, z, mat="trim", step=0.24, sides=6):
    """Каменные балясины вдоль X."""
    b.box(x0, x1, y, y + 0.16, z, z + 0.1, mat, "d")
    b.box(x0, x1, y - 0.02, y + 0.18, z + 0.72, z + 0.86, mat)
    for x in (x0, x1 - 0.2):
        b.box(x, x + 0.2, y, y + 0.17, z, z + 0.8, mat, "d")
    count = max(1, round((x1 - x0 - 0.5) / step))
    for i in range(count):
        b.lathe(x0 + 0.25 + (x1 - x0 - 0.5) * (i + 0.5) / count, y + 0.08, [(r, z + 0.1 + h) for r, h in BALUSTER], mat, sides)


def balcony(b, middle, z, width, out=1.05, kind="iron", mat="trim", rng=random):
    """Балкон: плита на кронштейнах и ограждение."""
    x0, x1 = middle - width / 2, middle + width / 2
    b.box(x0, x1, -out, 0, z - 0.18, z, mat, "b")
    b.box(x0 - 0.04, x1 + 0.04, -out - 0.05, 0, z - 0.06, z, mat, "b")
    for x in (x0 + 0.2, x1 - 0.42):
        shape = [(0, z - 0.75), (0.14, z - 0.7), (0.24, z - 0.5), (0.6, z - 0.34), (0.8, z - 0.18)]
        b.along(shape, x, x + 0.22, mat)
    if kind == "stone":
        balustrade(b, x0, x1, -out, z, mat)
        for x in (x0, x1 - 0.16):
            b.box(x, x + 0.16, -out + 0.16, 0, z, z + 0.1, mat, "bd")
            b.box(x, x + 0.16, -out + 0.16, 0, z + 0.72, z + 0.86, mat, "b")
            for i in range(3):
                b.lathe(x + 0.08, -out + 0.38 + i * 0.26, [(r, z + 0.1 + h) for r, h in BALUSTER], mat, 6)
    elif kind == "iron":
        railing(b, [(x0 + 0.03, 0), (x0 + 0.03, -out + 0.03), (x1 - 0.03, -out + 0.03), (x1 - 0.03, 0)], z)
        if rng.random() < 0.5:  # цветы в ящике
            left = rng.uniform(x0 + 0.1, x1 - 1.0)
            b.box(left, left + 0.85, -out - 0.18, -out - 0.02, z + 0.62, z + 0.82, "terracotta", "")
            for _ in range(26):
                x, y, h = rng.uniform(left, left + 0.85), rng.uniform(-out - 0.24, -out + 0.02), rng.uniform(0.8, 1.12)
                r = rng.uniform(0.05, 0.1)
                b.face([(x - r, y, z + h - r), (x + r, y - r, z + h - r * 0.4), (x + r * 0.6, y, z + h + r), (x - r, y + r, z + h + r * 0.6)], rng.choice(["leaf", "leaf", "leaf", "flower"]))
        elif rng.random() < 0.45:
            laundry(b, x0 + 0.15, x1 - 0.15, -out - 0.12, z + 1.05, rng)
    elif kind == "closed":  # застеклённый балкон, как у половины Еревана
        b.box(x0 + 0.02, x1 - 0.02, -out + 0.04, 0, z, z + 0.95, rng.choice(["siding", "siding2"]), "bdt")
        glazing(b, (x0 + 0.02, x1 - 0.02, z + 0.95, z + 2.55, False), -out + 0.04, "white", "glass", columns=max(3, round(width / 0.7)), transom=0.72)
        for x, y0, y1 in ((x0 + 0.02, 0, -out + 0.07), (x1 - 0.02, -out + 0.07, 0)):
            b.face([(x, y0, z + 0.95), (x, y1, z + 0.95), (x, y1, z + 2.55), (x, y0, z + 2.55)], "glass")
        b.box(x0 - 0.05, x1 + 0.05, -out - 0.1, 0, z + 2.55, z + 2.63, "tin", "b")


def railing(b, path, z, height=1.0, step=0.13):
    """Кованая решётка: прутья и поручень. В игре её заменяют плоскости из b.rails."""
    b.rails = getattr(b, "rails", [])
    b.rails += [(*start, *end, z, height) for start, end in zip(path, path[1:])]
    for (xa, ya), (xb, yb) in zip(path, path[1:]):
        flat = abs(ya - yb) < 1e-6
        x0, x1, y0, y1 = min(xa, xb), max(xa, xb), min(ya, yb), max(ya, yb)
        for low, high, half in ((0.06, 0.09, 0.012), (0.78, 0.81, 0.012), (height - 0.04, height, 0.025)):
            b.box(x0 - half, x1 + half, y0 - half, y1 + half, z + low, z + high, "iron")
        length = (x1 - x0) if flat else (y1 - y0)
        count = max(2, round(length / step))
        for i in range(count + 1):
            x, y = (x0 + length * i / count, y0) if flat else (x0, y0 + length * i / count)
            b.box(x - 0.009, x + 0.009, y - 0.009, y + 0.009, z + 0.02, z + height, "iron", "td")


def laundry(b, x0, x1, y, z, rng):
    """Бельё на верёвке перед балконом."""
    x = x0
    while x < x1 - 0.3:
        w, h = rng.uniform(0.3, 0.75), rng.uniform(0.5, 1.0)
        b.face([(x, y, z - h), (min(x + w, x1), y - 0.02, z - h), (min(x + w, x1), y, z), (x, y, z)], rng.choice(["cloth1", "cloth2", "cloth3", "cloth4"]))
        x += w + rng.uniform(0.04, 0.2)


def conditioner(b, x, z, y=0.0):
    b.box(x, x + 0.8, y - 0.42, y - 0.12, z, z + 0.56, "white")
    b.face([(x + 0.33 + 0.22 * math.cos(a), y - 0.425, z + 0.28 + 0.22 * math.sin(a)) for a in [math.pi * i / 8 for i in range(16)]], "grille")
    for dx in (0.1, 0.66):
        b.box(x + dx, x + dx + 0.04, y - 0.45, y, z - 0.05, z, "tin")
    b.box(x + 0.72, x + 0.75, y - 0.03, y, z - 1.4, z + 0.1, "white", "b")


def downpipe(b, x, top, y=-0.1):
    b.tube(x, y, 0.35, top, 0.065, 0.065, "tin", 8)
    z = 1.2
    while z < top:
        b.tube(x, y, z, z + 0.05, 0.08, 0.08, "tin", 8)
        z += 2.1
    b.lathe(x, y, [(0.065, top), (0.16, top + 0.22), (0.16, top + 0.32)], "tin", 8)


def sign(b, x0, x1, z0, z1, text, ground, letters, y=-0.12):
    """Вывеска: короб и объёмные буквы. Буквы добавит cast_letters."""
    b.box(x0, x1, y - 0.1, 0, z0, z1, ground, "b")
    b.texts = getattr(b, "texts", [])
    b.texts.append((text, (x0 + x1) / 2, y - 0.1, (z0 + z1) / 2, (x1 - x0) * 0.86, (z1 - z0) * 0.62, letters))


def shop(b, x0, x1, top, text=None, ground="sign_dark", letters="letter_light", awning=None, y=0.0, door=0.3, frame="shopframe"):
    """Витрина на весь проём: тёмная рама, стекло, дверь, сверху вывеска, иногда маркиза."""
    head = top - (0.75 if text else 0.0)
    hole = (x0, x1, 0.32, head, False)
    back = 0.35
    b.box(x0, x1, y + back - 0.06, y + back + 0.02, 0.0, 0.32, "plinth", "bdlr")
    left, right = hole[0], hole[1]
    b.face([(left, y + back + 0.03, 0.32), (right, y + back + 0.03, 0.32), (right, y + back + 0.03, head), (left, y + back + 0.03, head)], "shopglass")
    span = right - left
    count = max(2, round(span / 1.25))
    for i in range(count + 1):
        x = left + span * i / count
        b.box(x - 0.045, x + 0.045, y + back - 0.06, y + back + 0.03, 0.32, head, frame, "bd")
    for z in (0.32, head - 0.09, 2.45):
        b.box(left, right, y + back - 0.06, y + back + 0.03, z, z + 0.08, frame, "blr")
    if text:
        sign(b, x0 - 0.05, x1 + 0.05, head + 0.04, top - 0.02, text, ground, letters, y)
    if awning:
        z, out, steps = head - 0.02, 1.35, 10
        width = (x1 - x0) / steps
        for i in range(steps):
            mat = awning if i % 2 else "awning_white"
            xa, xb = x0 + i * width, x0 + (i + 1) * width
            b.face([(xa, -out, z - 0.62), (xb, -out, z - 0.62), (xb, -0.02, z), (xa, -0.02, z)], mat)
            b.face([(xa, -out, z - 0.86), (xb, -out, z - 0.86), (xb, -out, z - 0.62), (xa, -out, z - 0.62)], mat)
        for x in (x0, x1):
            b.face([(x, -out, z - 0.62), (x, -0.02, z - 0.62), (x, -0.02, z)], awning)


# ---------- дом из туфа ----------
def tuff_house(width, floors, *, bays, seed, wall_mat="tuff", trim="trim", ground=4.4, storey=3.35, shops=(), style="rect",
               balconies=None, depth=11.0, arch_ground=False, near=-1, pilasters=False, roof=True):
    """Доходный дом середины XX века. near — какой торец видно: −1 левый, +1 правый."""
    rng = random.Random(seed)
    b = Build()
    x0, x1 = -width / 2, width / 2
    bay = width / bays
    centres = [x0 + bay * (i + 0.5) for i in range(bays)]
    top = ground + floors * storey

    # первый этаж: крупный руст, витрины или арки
    b.along([(0.1, 0.0), (0.1, 0.55), (0.06, 0.62)], x0, x1, "plinth", caps=False)
    holes, spans = [], []
    index = 0
    while index < bays:
        take = 2 if (index + 1 < bays and not arch_ground and rng.random() < 0.4) else 1
        left, right = x0 + bay * index + 0.42, x0 + bay * (index + take) - 0.42
        spans.append((left, right))
        index += take
    for left, right in spans:
        holes.append((left, right, 0.02, ground - (0.55 if arch_ground else 0.62), arch_ground))
    wall(b, x0, x1, 0.0, ground, "rustic", holes, depth=0.4, reveal="rustic")
    for i, (left, right) in enumerate(spans):
        high = ground - 0.62
        text = shops[i % len(shops)] if shops else None
        if arch_ground:
            surround(b, holes[i], trim, 0.22, 0.06, sill=False)
            hole = (left, right, 0.35, high + 0.07, True)
            glazing(b, hole, 0.34, "shopframe", "shopglass", 3, 0.6, 0.07)
            b.box(left, right, 0.28, 0.4, 0, 0.35, "plinth", "bdlr")
            if text:
                sign(b, left + 0.05, right - 0.05, high - (right - left) / 2 - 0.45, high - (right - left) / 2 + 0.1, text[0], text[1], text[2], 0.2)
        elif text:
            shop(b, left, right, high, text[0], text[1], text[2], text[3] if len(text) > 3 else None)
        else:
            glazing(b, (left, right, 0.9, high, False), 0.3, columns=3)
    ledge(b, x0, x1, ground - 0.02, [(0.05, 0), (0.1, 0.08), (0.12, 0.2), (0.24, 0.3), (0.24, 0.36)], trim)

    # верхние этажи
    taken = set()
    for f in range(floors):
        z = ground + f * storey
        low = z + 0.36 if f == 0 else z
        arched = style == "arch" or (style == "mix" and f == floors - 1)
        row = []
        for i, x in enumerate(centres):
            plan = balconies(f, i) if balconies else None
            wide = min(1.35, bay * 0.45)
            bottom = z + (0.42 if plan else 1.0)
            row.append((x - wide / 2, x + wide / 2, bottom, z + 2.75, arched))
        wall(b, x0, x1, low, z + storey, wall_mat, row, reveal=trim)
        for i, (hole, x) in enumerate(zip(row, centres)):
            plan = balconies(f, i) if balconies else None
            surround(b, hole, trim, sill=not plan, hood=(style == "rect" and f in (0, 1) and not plan), key=arched or f == 0)
            glazing(b, hole, 0.2, rng.choice(["white", "white", "frame"]), "glass", 2, 0.66 if not arched else 0.6)
            if plan:
                balcony(b, x, z + 0.42, min(bay * 0.92, 2.7), kind=plan, mat=trim, rng=rng)
                taken.add((f, i))
        if f and f % 2 == 1 and f < floors - 1:
            ledge(b, x0, x1, z + storey - 0.12, [(0.03, 0), (0.07, 0.06), (0.1, 0.12), (0.1, 0.18)], trim)
    for f in range(floors):
        for i, x in enumerate(centres):
            if (f, i) not in taken and rng.random() < 0.3:
                conditioner(b, x + 0.95 if bay > 3 else x - 0.4, ground + f * storey + (0.95 if bay > 3 else 0.2))
    if pilasters:
        for i in range(0, bays + 1, max(1, bays // 3)):
            x = x0 + bay * i
            a, c = max(x0, x - 0.32), min(x1, x + 0.32)
            b.box(a, c, -0.1, 0, ground + 0.36, top - 0.35, wall_mat, "b")
            ledge(b, a - 0.04, c + 0.04, top - 0.35, [(0.12, 0), (0.18, 0.1), (0.24, 0.2), (0.24, 0.35)], trim)
    downpipe(b, x0 + 0.35, top)
    downpipe(b, x1 - 0.35, top)
    high = cornice(b, x0, x1, top, trim, 1.0)

    # видимый торец
    side = x0 if near < 0 else x1
    order = (lambda q: q) if near < 0 else (lambda q: q[::-1])
    b.face(order([(side, depth, 0), (side, 0, 0), (side, 0, top), (side, depth, top)]), wall_mat)
    b.face(order([(side, depth, top), (side, 0, top), (side, 0, high), (side, depth, high)]), trim)
    sx = side - 0.03 if near < 0 else side + 0.03
    for f in range(1, floors):
        for y in (depth * 0.3, depth * 0.68):
            z = ground + f * storey + 1.0
            b.face(order([(sx, y + 0.6, z), (sx, y - 0.6, z), (sx, y - 0.6, z + 1.6), (sx, y + 0.6, z + 1.6)]), "glass")
    if roof:
        eave, ridge = high, high + 2.2
        b.face([(x0, -0.72, eave), (x1, -0.72, eave), (x1, depth / 2, ridge), (x0, depth / 2, ridge)], "roof")
        b.face(order([(side, depth, eave), (side, -0.72, eave), (side, depth / 2, ridge)]), "roof")
    return b
