"""Собирает из запечённых слоёв готовую картинку: цвет × свет, рельеф кладки, тон как у плёнки."""

import os
import sys

import cv2
import numpy as np

import meshfile

RAW = os.environ.get("VAZORD_RAW", "/tmp/bake")
OUT = meshfile.OUT


def film(x):
    """Яркий свет плавно уходит в белое, тени остаются глубокими (кривая ACES в приближении Наркович)."""
    x = np.maximum(x, 0)
    y = np.clip((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0, 1)
    return y


def encode(x):
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(np.maximum(x, 1e-6), 1 / 2.4) - 0.055)


def load(name):
    d = dict(np.load(os.path.join(RAW, f"{name}.npz")))
    size = d["color"].shape[0]
    up = lambda k: cv2.resize(d[k].astype(np.float32), (size, size), interpolation=cv2.INTER_LINEAR)  # noqa: E731
    return d, up("total"), up("sunny")


def compose(name, sun=(1.0, 1.0, 1.0), sky=(1.0, 1.0, 1.0), exposure=1.0, lamps=1.0, relief=1.0):
    """sun и sky — множители прямого и рассеянного света: так из дневного просчёта получается вечер."""
    d, total, sunny = load(name)
    slots = np.clip(d["slots"], 0, None)
    mean = d["mean"][slots]
    glossy = d["glossy"][slots][..., None]
    sunny = np.minimum(sunny, total)
    direct, soft = sunny / mean, (total - sunny) / mean
    # глухой торец просчитан вплотную к соседу и почти чёрный; рядом со сквером это бросается в глаза
    end = (np.abs(d["normals"][..., 0]) > 118).astype(np.uint8)
    count, label, stats, _ = cv2.connectedComponentsWithStats(end)
    large = [i for i in range(1, count) if stats[i, cv2.CC_STAT_AREA] > 0.03 * end.size]
    if large:
        wall = cv2.GaussianBlur(np.isin(label, large).astype(np.float32), (0, 0), 3)[..., None]
        front = d["normals"][..., 1] < -118
        usual = 0.62 * np.percentile(soft[front], 70, axis=0) if front.any() else soft.mean((0, 1))
        soft = soft * (1 - 0.88 * wall) + usual * 0.88 * wall
    # рельеф: насколько камень повёрнут к солнцу по сравнению со всей гранью
    light = d["sun"] / np.linalg.norm(d["sun"])
    flat = (d["normals"].astype(np.float32) / 127) @ light
    rough = (d["bumps"].astype(np.float32) / 127) @ light
    tilt = np.clip(1 + relief * (rough - flat) / np.maximum(flat, 0.22), 0.25, 1.9)[..., None]
    shade = np.clip(1 + relief * 0.5 * (rough - flat), 0.6, 1.4)[..., None]
    lit = d["color"].astype(np.float32) * (direct * tilt * np.array(sun) + soft * shade * np.array(sky))
    mirror = (sunny * np.array(sun) + (total - sunny) * np.array(sky)) * lamps
    # витрины отражают дальний край сцены, а там пустое небо: приглушаем, чтобы стекло не казалось дырой
    panes = np.isin(slots, [i for i, n in enumerate(d["names"]) if "shopglass" in str(n)])[..., None]
    mirror = np.where(panes, mirror / (1 + 3.2 * mirror), mirror)
    if d["glossy"].all():  # машины и вещи: лак и так яркий
        exposure *= 0.74
    return np.where(glossy, mirror, lit) * exposure


def save(name, pixels, size, quality=80, saturation=0.96):
    out = film(pixels * 1.12 + 0.004)
    grey = out @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    out = np.clip(grey[..., None] + (out - grey[..., None]) * saturation, 0, 1)
    image = (encode(out) * 255 + 0.5).astype(np.uint8)[::-1, :, ::-1]
    for folder, side in (("hd", size), ("sd", size // 2)):
        os.makedirs(os.path.join(OUT, folder), exist_ok=True)
        small = image if side == image.shape[0] else cv2.resize(image, (side, side), interpolation=cv2.INTER_AREA)
        path = os.path.join(OUT, folder, f"{name}.webp")
        cv2.imwrite(path, small, [cv2.IMWRITE_WEBP_QUALITY, quality])
        print(path.split("static/")[1], os.path.getsize(path) // 1024, "КБ")


def sort_mesh(name, least=0.03):
    """Ставит крупные треугольники вперёд: вдали игра рисует только первые head["far"] индексов."""
    head, grid, uv, index = meshfile.read(name)
    where = np.array(head["low"]) + grid / 65535 * np.array(head["span"])
    a, b, c = where[index[:, 0]], where[index[:, 1]], where[index[:, 2]]
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2
    head["far"] = int((area >= least).sum()) * 3
    meshfile.write(name, head, grid, uv, index[np.argsort(-area, kind="stable")])
    print(name, "треугольников вблизи", head["t"] // 3, "вдали", head["far"] // 3)


def heights(name, size):
    """Высота над землёй для каждой точки листа: по ней ложится свет фонарей."""
    head, grid, uv, index = meshfile.read(name)
    up = head["low"][1] + grid[:, 1] / 65535 * head["span"][1]
    uv = uv / 65535 * size
    small = size // 4  # свет плавный: хватает четверти
    out = np.zeros((small, small), np.float32)
    for tri in index:
        p, h = uv[tri] / 4, up[tri]
        low, high = np.maximum(np.floor(p.min(0)).astype(int) - 1, 0), np.minimum(np.ceil(p.max(0)).astype(int) + 2, small)
        xs, ys = np.meshgrid(np.arange(low[0], high[0]) + 0.5, np.arange(low[1], high[1]) + 0.5)
        (ax, ay), (bx, by), (cx, cy) = p
        d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(d) < 1e-9:
            continue
        u = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / d
        v = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / d
        w = 1 - u - v
        edge = 0.6 / max(1.0, abs(d) ** 0.5)
        inside = (u > -edge) & (v > -edge) & (w > -edge)
        part = out[low[1] : high[1], low[0] : high[0]]
        part[inside] = (u * h[0] + v * h[1] + w * h[2])[inside]
    return cv2.resize(out, (size, size), interpolation=cv2.INTER_LINEAR)


def evening(name, pixels, windows, lamps, seed=3):
    """Зажигает окна, витрины, вывески и фонари. windows — доля горящих окон, lamps — сила фонарей."""
    d, total, _ = load(name)
    names = [str(n) for n in d["names"]]
    slots, color = np.clip(d["slots"], 0, None), d["color"].astype(np.float32)
    size = slots.shape[0]
    rng = np.random.default_rng(seed)
    kind = lambda test: np.isin(slots, [i for i, n in enumerate(names) if test(n)])  # noqa: E731
    if lamps:  # свет фонарей: теплее всего на уровне второго этажа, углы остаются тёмными
        z = heights(name, size)
        corner = np.clip(total.mean(-1) / max(1e-3, float(np.percentile(total.mean(-1), 85))), 0.15, 1.1)
        fall = np.exp(-(((z - 3.6) / 4.6) ** 2)) + 0.16 * np.exp(-z / 14)
        pixels = pixels + color * (lamps * fall * corner)[..., None] * np.array([1.0, 0.58, 0.27])
    glass = kind(lambda n: n == "glass").astype(np.uint8)
    if glass.any():
        count, label = cv2.connectedComponents(glass)
        lit = rng.random(count) < windows
        lit[0] = False
        warm = np.stack([np.ones(count), rng.uniform(0.55, 0.78, count), rng.uniform(0.22, 0.5, count)], -1) * rng.uniform(0.5, 1.25, count)[:, None]
        k = lit[label][..., None]
        pixels = np.where(k, warm[label] * (0.35 + 1.6 * color) * 0.9, pixels)
    shine = kind(lambda n: n == "shopglass")[..., None]
    pixels = np.where(shine, pixels + total * np.array([1.35, 1.0, 0.66]) * (0.9 * lamps if lamps else 0.35), pixels)
    signs = kind(lambda n: n.startswith(("letter", "sign_", "led", "lampglass", "taillight", "clock", "gilt")))[..., None]
    glow = kind(lambda n: n.startswith(("letter", "led", "lampglass", "gilt")))[..., None]
    pixels = np.where(signs, pixels + color * lamps * 0.8, pixels)
    return np.where(glow, pixels + np.maximum(color, 0.05) * (1.1 * lamps) * np.array([1.0, 0.86, 0.62]), pixels)


# Небо Blender ярче настоящего по сравнению с солнцем: здесь возвращаем соотношение, как в ясный день.
LIGHTS = {
    "day": dict(sun=(2.3, 2.3, 2.3), sky=(0.52, 0.48, 0.42), exposure=0.56),
    "dusk": dict(sun=(2.5, 1.5, 0.85), sky=(0.46, 0.34, 0.33), exposure=0.62),
    "night": dict(sun=(0.05, 0.06, 0.09), sky=(0.045, 0.058, 0.085), exposure=0.9),
}
LAMPS = {"dusk": (0.22, 0.0), "night": (0.45, 1.0)}  # доля окон, сила фонарей


def plants(light):
    """Листва для вечера и ночи — та же картинка в другом свете."""
    from trees import save_leaves

    image = cv2.imread(os.path.join(OUT, "leaves.webp"), cv2.IMREAD_UNCHANGED).astype(np.float32)
    tint = {"dusk": (0.62, 0.78, 1.12), "night": (0.40, 0.36, 0.38)}[light]  # синий, зелёный, красный
    image[..., :3] *= np.array(tint)
    save_leaves(os.path.join(OUT, f"leaves_{light}.webp"), np.clip(image, 0, 255).astype(np.uint8))


if __name__ == "__main__":
    light, *names = sys.argv[1:]
    if light != "day":
        plants(light)
    for name in names:
        size = load(name)[0]["color"].shape[0]
        if light == "day":
            sort_mesh(name)
        pixels = compose(name, **LIGHTS[light])
        # теневая сторона улицы: глаз к ней привыкает, поэтому чуть светлее
        middle = float(np.median(pixels[pixels.sum(-1) > 0.02].mean(-1)))
        if light == "day":
            pixels = pixels * float(np.clip((0.26 / max(middle, 1e-3)) ** 0.6, 1.0, 1.7))
        if light in LAMPS:
            pixels = evening(name, pixels, *LAMPS[light])
        save(name + ("" if light == "day" else f"_{light}"), pixels, size)
