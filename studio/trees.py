"""Деревья: ствол из веток и листва из карточек. Карточки — снимки настоящих (смоделированных) веток."""

import math
import os
import random
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TILE = 512
# где на листе какая картинка: столбец, ряд
CELLS = {"plane": (0, 0), "linden": (1, 0), "cypress": (0, 1), "bloom": (1, 1), "bark": (0, 2), "hedge": (1, 2)}


def leaf_shape(kind):
    if kind == "plane":  # пятипалый лист платана
        points = []
        for a, r in ((-90, 0.12), (-62, 0.5), (-35, 0.98), (-22, 0.6), (-4, 0.72), (14, 0.62), (32, 1.12), (52, 0.62), (72, 0.8), (90, 1.3)):
            points.append((r * math.cos(math.radians(a)), r * math.sin(math.radians(a)) + 0.25))
        return points + [(-x, y) for x, y in points[-2::-1]]
    if kind == "linden":
        return [(math.sin(t) * (0.62 + 0.1 * math.cos(t)), 0.65 - 0.85 * math.cos(t) * (0.8 + 0.25 * (math.cos(t) < 0))) for t in np.linspace(0, 2 * math.pi, 13)[:-1]]
    return [(0, -0.4), (0.24, 0.1), (0.28, 0.5), (0, 1.1), (-0.28, 0.5), (-0.24, 0.1)]


def render_cards(path):
    """Рендер веток на прозрачном фоне."""
    import bpy

    from stage import Build, camera, daylight, paint, reset

    out = np.zeros((TILE * 3, TILE * 2, 4), np.float32)
    colors = {"plane": ["#5d7a2e", "#6f8c36", "#4c6a28", "#7f9640"], "linden": ["#567a32", "#48692a", "#6b8a3c"], "hedge": ["#3f6128", "#4e7030", "#5f7f38"], "bloom": ["#b5202f", "#d2414a", "#4e7030", "#c92a3c", "#3f6128"], "cypress": ["#34502a", "#3e5b2e", "#2c4524"]}
    for kind, (cx, cy) in CELLS.items():
        if kind == "bark":
            continue
        rng = random.Random(len(kind) * 7)
        scene = reset(48)
        scene.render.film_transparent = True
        mats = {}
        for i, c in enumerate(colors[kind]):
            mats[f"leaf{i}"] = paint(f"leaf{i}", c, 0.55)
            shader = next(n for n in mats[f"leaf{i}"].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            shader.inputs["Transmission Weight"].default_value = 0.0
            shader.inputs["Subsurface Weight"].default_value = 0.0
        mats["twig"] = paint("twig", "#5b4a36", 0.9)
        b = Build()

        def leaf(x, y, z, size, turn, tilt, roll):
            from mathutils import Euler, Vector

            e = Euler((tilt, roll, turn))
            pts = [e.to_matrix() @ Vector((px * size, py * size, 0.25 * abs(px) * size)) + Vector((x, y, z)) for px, py in leaf_shape(kind)]
            b.face(pts, f"leaf{rng.randrange(len(colors[kind]))}")

        if kind == "cypress":
            for _ in range(3200):
                t = rng.random() ** 0.8
                w = 0.75 * (1 - t) ** 0.6 + 0.06
                x, y = rng.uniform(-w, w), t * 1.85 - 0.95
                leaf(x, y, rng.uniform(-0.3, 0.3) * (1 - abs(x)), 0.05, rng.gauss(-x * 0.9, 0.35), rng.uniform(-0.5, 0.5), rng.uniform(-0.6, 0.6))
        else:
            count, size = {"plane": (330, 0.082), "linden": (420, 0.07), "hedge": (1300, 0.045), "bloom": (1100, 0.048)}[kind]
            for i in range(count):
                a, r = rng.uniform(0, 2 * math.pi), 0.8 * math.sqrt(rng.random())
                x, y, z = r * math.cos(a), r * math.sin(a), rng.uniform(-0.5, 0.35) * (1.1 - r)
                leaf(x, y, z, size * rng.uniform(0.75, 1.2), a - math.pi / 2 + rng.gauss(0, 0.7), rng.gauss(0, 0.5), rng.gauss(0, 0.5))
            for i in range(9 if kind in ("plane", "linden") else 0):
                a = rng.uniform(0, 2 * math.pi)
                c, s = math.cos(a), math.sin(a)
                b.face([(-s * 0.012, c * 0.012, -0.05), (s * 0.012, -c * 0.012, -0.05), (0.7 * c, 0.7 * s, -0.02)], "twig")
        b.mesh("twig", mats)
        daylight((0.3, 0.35, 0.88), strength=3.2, sky=0.3)
        cam = camera((0, 0, 5), (0, 0, 0))
        cam.rotation_euler = (0, 0, 0)
        cam.data.type, cam.data.ortho_scale = "ORTHO", 2.0
        scene.render.resolution_x = scene.render.resolution_y = TILE
        scene.render.image_settings.file_format = "OPEN_EXR"
        scene.render.image_settings.color_mode = "RGBA"
        scene.render.filepath = "/tmp/card.exr"
        bpy.ops.render.render(write_still=True)
        image = bpy.data.images.load("/tmp/card.exr", check_existing=False)
        px = np.zeros(TILE * TILE * 4, np.float32)
        image.pixels.foreach_get(px)
        out[cy * TILE : (cy + 1) * TILE, cx * TILE : (cx + 1) * TILE] = px.reshape(TILE, TILE, 4)[::-1]
    # кора платана: светлые пятна на серо-зелёном
    rng = np.random.default_rng(4)
    bark = np.zeros((TILE, TILE, 3), np.float32)
    layer = lambda gx, gy: cv2.resize(rng.random((gy, gx)).astype(np.float32), (TILE, TILE), interpolation=cv2.INTER_CUBIC)  # noqa: E731
    patch = 0.55 * layer(7, 12) + 0.3 * layer(16, 28) + 0.15 * layer(50, 90)
    light, dark = np.array([0.42, 0.38, 0.29]), np.array([0.15, 0.135, 0.105])
    k = np.clip((patch - 0.44) * 9, 0, 1)[..., None]
    bark[:] = dark * (1 - k) + light * k
    bark *= (0.75 + 0.5 * layer(120, 40))[..., None]
    cx, cy = CELLS["bark"]
    out[cy * TILE : (cy + 1) * TILE, cx * TILE : (cx + 1) * TILE] = np.dstack([bark * 0.8, np.ones((TILE, TILE), np.float32)])
    np.save(path, out)


def save_leaves(path, image):
    """exact: цвет под прозрачными местами нужен, иначе вдали листва рябит белым."""
    from PIL import Image

    Image.fromarray(image[..., [2, 1, 0, 3]]).save(path, quality=88, method=6, exact=True)


def write_cards(raw, path):
    from finish import encode, film

    out = np.load(raw)
    alpha = np.clip(out[..., 3:], 0, 1)
    color = encode(film(out[..., :3] / np.maximum(alpha, 1e-3) * 0.42))
    # цвет листьев растягиваем под прозрачные места, иначе вдали по краям видна тёмная кайма
    filled, weight = color * alpha, alpha.copy()
    for k in (3, 7, 15, 31, 63, 127):
        near, sums = cv2.blur(filled, (k, k)), cv2.blur(weight, (k, k))
        need = weight[..., 0] < 0.02
        good = need & (sums > 1e-3)
        filled[good] = near[good] / sums[good][:, None]
        weight[good] = 1
    color = np.where(alpha > 0.02, color, np.clip(filled, 0, 1))
    image = np.dstack([color[..., ::-1], alpha])
    # WebP без потерь в прозрачности; цвет под ней сохраняем
    save_leaves(path, (np.clip(image, 0, 1) * 255).astype(np.uint8))


# ---------- сами деревья ----------
class Tree:
    def __init__(self, seed):
        self.rng = random.Random(seed)
        self.where, self.uv, self.shade, self.index = [], [], [], []
        self.cards = []  # центр, размер

    def quad(self, corners, cell, box=(0, 0, 1, 1)):
        n = len(self.where)
        cx, cy = CELLS[cell]
        u0, v0, u1, v1 = box
        self.where += [tuple(p) for p in corners]
        for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1)):
            self.uv.append(((cx + 0.004 + u * 0.992) / 2, 1 - (cy + 1 - (0.004 + v * 0.992)) / 3))
        self.index += [n, n + 1, n + 2, n, n + 2, n + 3]
        return n

    def limb(self, a, b, r0, r1, sides=6):
        a, b = np.array(a, float), np.array(b, float)
        d = (b - a) / np.linalg.norm(b - a)
        s = np.cross(d, [0.0, 0.0, 1.0] if abs(d[2]) < 0.9 else [1.0, 0, 0])
        s /= np.linalg.norm(s)
        t = np.cross(d, s)
        for i in range(sides):
            p, q = 2 * math.pi * i / sides, 2 * math.pi * (i + 1) / sides
            e0, e1 = s * math.cos(p) + t * math.sin(p), s * math.cos(q) + t * math.sin(q)
            n = self.quad([a + e0 * r0, a + e1 * r0, b + e1 * r1, b + e0 * r1], "bark", (i / sides, 0, (i + 1) / sides, min(1, np.linalg.norm(b - a) / 2.2)))
            for k, e in enumerate((e0, e1, e1, e0)):
                self.shade.append(("bark", tuple(e)))
            del n

    def order(self):
        """Порядок для игры: ствол, листва, ветки. Вдали рисуется только начало списка."""
        quads = [self.index[i : i + 6] for i in range(0, len(self.index), 6)]
        kinds = [self.shade[q[0]][0] for q in quads]
        wood = [q for q, k in zip(quads, kinds) if k == "bark"]
        leaves = [q for q, k in zip(quads, kinds) if k == "leaf"]
        trunk = wood[:8]
        first = trunk + leaves
        return [i for q in first + wood[8:] for i in q], 6 * (len(trunk) + round(len(leaves) * 0.72))

    def card(self, at, size, cell, out):
        """Карточка листвы: повёрнута наружу кроны, но со случайным наклоном."""
        rng = self.rng
        n = np.array(out, float) + np.array([rng.gauss(0, 0.55), rng.gauss(0, 0.55), rng.gauss(0.15, 0.45)])
        # бегун смотрит вдоль улицы: карточки, стоящие к нему ребром, не видны
        n[1] = n[1] * 1.4 - 0.35
        n /= np.linalg.norm(n) + 1e-6
        s = np.cross(n, [rng.gauss(0, 0.6), rng.gauss(0, 0.6), 1.0])
        s /= np.linalg.norm(s) + 1e-6
        t = np.cross(n, s)
        at = np.array(at, float)
        h = size / 2
        flip = 1 if rng.random() < 0.5 else -1
        self.quad([at - s * h * flip - t * h, at + s * h * flip - t * h, at + s * h * flip + t * h, at - s * h * flip + t * h], cell)
        self.cards.append((at, size))
        self.shade += [("leaf", tuple(at + (p - at) * 0.8)) for p in map(np.array, self.where[-4:])]

    def light(self, sun, extinction=0.55, sunny=1.0, sky=0.62):
        """Освещённость вершин: сколько листвы между точкой и солнцем, и между точкой и небом."""
        cards = np.array([c for c, _ in self.cards]) if self.cards else np.zeros((1, 3)) + 99
        sizes = np.array([s for _, s in self.cards]) if self.cards else np.ones(1)
        sun = np.array(sun) / np.linalg.norm(sun)

        def passed(p, d):
            v = cards - p
            along = v @ d
            off = np.linalg.norm(v - along[:, None] * d, axis=1)
            return math.exp(-extinction * np.sum((along > 0.15) * np.exp(-((off / (sizes * 0.42)) ** 2))))

        result = []
        ups = [np.array(d) / np.linalg.norm(d) for d in ((0, 0, 1), (0.8, 0, 0.7), (-0.8, 0, 0.7), (0, 0.8, 0.7), (0, -0.9, 0.5))]
        for (kind, what), at in zip(self.shade, self.where):
            p = np.array(what if kind == "leaf" else at)
            direct = passed(p, sun)
            if kind == "bark":
                direct *= max(0.0, float(np.dot(what, sun)))
            soft = sum(passed(p, d) for d in ups) / len(ups)
            result.append(0.10 + sunny * direct * (0.85 if kind == "leaf" else 1.0) + sky * soft * 0.62)
        return result


def plane(seed, height=11.5, clear=3.6, spread=3.0, cell="plane", count=250, size=1.55, trunk=0.2, sway=0.35):
    """Дерево с раскидистой кроной."""
    t = Tree(seed)
    rng = t.rng
    top = np.array([rng.gauss(0, 0.15), rng.gauss(0, 0.15), clear])
    t.limb((0, 0, -0.1), top, trunk * 1.25, trunk, 8)
    tips = []
    middle, tall = (clear + height) / 2 + 0.2, (height - clear) / 2

    def grow(a, d, length, r, level):
        b = a + d * length
        t.limb(a, b, r, r * 0.62, 5 if level else 6)
        if level == 2:
            tips.append(b)
            return
        for i in range(3 if level == 0 else 2):
            e = d + np.array([rng.gauss(0, 0.5), rng.gauss(0, 0.5), rng.gauss(0.05, 0.25)])
            grow(b, e / np.linalg.norm(e), length * rng.uniform(0.6, 0.85), r * 0.6, level + 1)

    for i in range(4):
        a = 2 * math.pi * (i + rng.random() * 0.6) / 4
        d = np.array([math.cos(a) * 0.62, math.sin(a) * 0.62, 0.9])
        grow(top - (0, 0, rng.uniform(0, 0.8)), d / np.linalg.norm(d), (height - clear) * 0.3, trunk * 0.6, 0)
    for i in range(count):
        while True:
            q = np.array([rng.uniform(-1, 1) for _ in range(3)])
            r = np.linalg.norm(q)
            if 0.35 < r < 1:
                break
        lump = 1 + 0.16 * math.sin(q[0] * 5 + seed) * math.cos(q[1] * 4 - seed) + 0.1 * math.sin(q[2] * 7)
        at = np.array([q[0] * spread * lump, q[1] * spread * lump, middle + q[2] * tall * lump])
        t.card(at, size * rng.uniform(0.75, 1.2), cell, q / r)
    return t


def cypress(seed, height=8.0, spread=0.95, count=150):
    t = Tree(seed)
    rng = t.rng
    t.limb((0, 0, -0.1), (0, 0, 1.4), 0.13, 0.1, 6)
    for i in range(count):
        k = (i + rng.random()) / count
        z = 0.35 + k * (height - 0.9)
        r = spread * (math.sin(min(1, (1 - k) * 1.25 + 0.05) * math.pi / 2) ** 0.8) * (0.75 + 0.25 * min(1, k * 6))
        a = rng.uniform(0, 2 * math.pi)
        out = np.array([math.cos(a), math.sin(a), 0.1])
        t.card(np.array([math.cos(a) * r * 0.75, math.sin(a) * r * 0.75, z]), rng.uniform(1.0, 1.45), "cypress", out)
    return t


KINDS = {
    "plane1": lambda: plane(1), "plane2": lambda: plane(2, 10.4, 3.3, 2.8), "plane3": lambda: plane(5, 12.6, 4.0, 3.2, count=280),
    "linden1": lambda: plane(11, 5.8, 2.1, 1.55, "linden", 130, 1.05, 0.085), "linden2": lambda: plane(14, 6.4, 2.2, 1.7, "linden", 140, 1.1, 0.09),
    "cypress1": lambda: cypress(3), "cypress2": lambda: cypress(8, 6.6, 0.85, 125),
}


def main(what):
    from bake import save_mesh
    from finish import OUT
    from stage import SUN_GAME

    if "cards" in what:
        render_cards("/tmp/cards.npy")
    if "cards" in what or "write" in what:
        write_cards("/tmp/cards.npy", os.path.join(OUT, "leaves.webp"))
    sun = (SUN_GAME[0], -SUN_GAME[2], SUN_GAME[1])
    for name, make in KINDS.items():
        if "cards" not in what and "trees" not in what and name not in what:
            continue
        tree = make()
        index, far = tree.order()
        shade = np.clip(np.array(tree.light(sun)) * 150, 0, 255).astype(int)  # 150 = обычная яркость
        where = np.array(tree.where, np.float32)
        save_mesh(name, np.stack([where[:, 0], where[:, 2], -where[:, 1]], 1), np.array(tree.uv) * 65535, np.array(index), far=far, shade=[int(v) for v in shade])


if __name__ == "__main__":
    main(sys.argv[1:] or ["cards", "trees"])
