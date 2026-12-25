"""Небо и Арарат: считает sky.c, здесь — перевод в картинки."""

import os
import subprocess
import sys

import cv2
import numpy as np

from finish import OUT, encode, film

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = "/tmp/skybin"
# имя: (азимут солнца от направления бега вправо, высота, вечер, облачность, экспозиция)
LIGHTS = {"day": (35, 46, 0.0, 0.66, 1.0), "dusk": (52, 9, 0.8, 0.62, 1.0)}


def raw(path):
    data = np.fromfile(path, np.uint8)
    w, h, c = np.frombuffer(data[:12].tobytes(), np.int32)
    return np.frombuffer(data[12:].tobytes(), np.float32).reshape(h, w, c)


def grade(sky, dusk):
    """Доводит цвет у горизонта: днём убирает зелень, вечером раскрашивает закат."""
    h = sky.shape[0]
    el = ((1 - (np.arange(h) + 0.5) / h) * 1.15 - 0.05)[:, None, None]
    if not dusk:
        k = np.exp(-np.maximum(el, 0) * 6)
        return sky * (1 - k) + (sky.mean(-1, keepdims=True) * np.array([0.955, 0.995, 1.03])) * k
    stops, colors = [-0.05, 0.05, 0.2, 0.42, 0.75, 1.1], np.array([[245, 190, 142], [246, 184, 140], [231, 157, 140], [178, 138, 160], [98, 110, 160], [62, 84, 142]]) / 255
    ramp = np.stack([np.interp(el[:, 0, 0], stops, colors[:, i]) for i in range(3)], -1)[:, None]
    light = sky.mean(-1, keepdims=True)
    return np.clip(ramp * (light / np.median(light, axis=1, keepdims=True)) ** 0.8, 0, 1)


def make(name, what):
    az, el, dusk, cover, exposure = LIGHTS[name]
    os.makedirs(OUT, exist_ok=True)
    if "sky" in what:
        subprocess.run([TOOL, "sky", "/tmp/sky.raw", str(az), str(el), str(dusk), str(cover)], check=True)
        out = grade(encode(film(raw("/tmp/sky.raw") * exposure)), dusk)
        cv2.imwrite(os.path.join(OUT, f"sky_{name}.webp"), (np.clip(out, 0, 1) * 255).astype(np.uint8)[..., ::-1], [cv2.IMWRITE_WEBP_QUALITY, 88])
    if "ararat" in what:
        # гору освещаем сбоку, иначе со стороны города она вся в тени
        subprocess.run([TOOL, "ararat", "/tmp/ararat.raw", "105" if dusk else "110", "14" if dusk else "34", str(dusk)], check=True)
        pixels = raw("/tmp/ararat.raw")
        alpha = pixels[..., 3:]
        out = encode(film(pixels[..., :3] / np.maximum(alpha, 1e-4) * exposure * 0.9))
        if dusk:
            out = out * np.array([1.04, 0.84, 0.80])
        # под прозрачным краем тот же цвет, что на гребне: без каймы
        h, w = alpha.shape[:2]
        fade = np.clip((h - np.arange(h)) / 120, 0, 1)[:, None] * np.clip(np.minimum(np.arange(w), w - np.arange(w)) / 260, 0, 1)[None]
        image = np.dstack([out[..., ::-1], alpha * fade[..., None]])
        cv2.imwrite(os.path.join(OUT, f"ararat_{name}.webp"), (np.clip(image, 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 86])


def night():
    """Синее небо со звёздами и тёплым заревом города у горизонта."""
    w, h = 2048, 900
    rng = np.random.default_rng(5)
    el = ((1 - (np.arange(h) + 0.5) / h) * 1.15 - 0.05)[:, None, None]
    t = np.clip(el / 0.75, 0, 1)
    top, low, glow = np.array([0.0035, 0.0065, 0.021]), np.array([0.026, 0.036, 0.075]), np.array([0.085, 0.052, 0.042])
    sky = np.repeat(low * (1 - t) ** 1.6 + top * (1 - (1 - t) ** 1.6) + glow * np.exp(-np.maximum(el, 0) * 11), w, axis=1).astype(np.float32)
    for size, count in ((1, 1500), (1.5, 170), (2.2, 26)):
        for x, y, k in zip(rng.random(count) * w, rng.random(count) ** 1.2 * h * 0.86, rng.uniform(0.15, 0.9, count)):
            tone = np.array([1.0, 0.95, 0.88]) if rng.random() < 0.4 else np.array([0.85, 0.92, 1.0])
            cv2.circle(sky, (int(x * 8), int(y * 8)), int(size * 4), tuple(float(v) for v in tone * k), -1, cv2.LINE_AA, 3)
    clouds = np.zeros((h, w), np.float32)
    for i in range(5):
        n = 2 ** (i + 2)
        clouds += cv2.resize(rng.random((n, n * 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * 0.55**i
    clouds = np.clip((clouds / 2.0 - 0.52) * 2.6, 0, 1)[..., None] * np.clip(1.1 - el, 0, 1)
    sky = sky * (1 - 0.55 * clouds) + clouds * np.array([0.022, 0.024, 0.04])
    cv2.imwrite(os.path.join(OUT, "sky_night.webp"), (np.clip(encode(sky), 0, 1) * 255).astype(np.uint8)[..., ::-1], [cv2.IMWRITE_WEBP_QUALITY, 90])


if __name__ == "__main__":
    if sys.argv[1] == "night":
        sys.exit(night())
    make(sys.argv[1], sys.argv[2:] or ["sky", "ararat"])
