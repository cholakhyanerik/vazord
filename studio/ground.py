"""Покрытия улиц: бесшовные плитки асфальта, базальта, гранита."""

import os

import cv2
import numpy as np
from scipy.ndimage import gaussian_filter

from finish import OUT, encode

rng = np.random.default_rng(7)


def soft(size, sigma):
    """Бесшовный шум с пятнами размера sigma точек, среднее 0, разброс 1."""
    a = gaussian_filter(rng.normal(size=(size, size)), sigma, mode="wrap")
    return ((a - a.mean()) / a.std()).astype(np.float32)


def fractal(size, sigma, levels=5):
    return sum(soft(size, max(0.6, sigma / 2**i)) * 0.6**i for i in range(levels)) / 1.6


def relief(height, power):
    """Подсветка мелкого рельефа солнцем игры (справа спереди)."""
    gx, gy = np.roll(height, -1, 1) - np.roll(height, 1, 1), np.roll(height, -1, 0) - np.roll(height, 1, 0)
    return np.clip(1 + power * (-gx * 0.5 + gy * 0.8), 0.45, 1.7)[..., None]


def save(name, albedo, quality=84):
    os.makedirs(os.path.join(OUT, "ground"), exist_ok=True)
    path = os.path.join(OUT, "ground", f"{name}.webp")
    cv2.imwrite(path, (np.clip(encode(np.clip(albedo, 0, 1)), 0, 1) * 255).astype(np.uint8)[..., ::-1], [cv2.IMWRITE_WEBP_QUALITY, quality])
    print(name, os.path.getsize(path) // 1024, "КБ")


def asphalt(n=1024):
    grain, stones = soft(n, 0.9), soft(n, 2.0)
    wide = fractal(n, 90, 4)
    base = 0.088 + 0.017 * grain + 0.013 * np.clip(stones - 0.6, 0, 2) - 0.012 * np.clip(-stones - 0.7, 0, 2) + 0.007 * wide
    # светлые крошки гравия
    base += 0.05 * np.clip(soft(n, 1.1) - 2.0, 0, 1)
    color = base[..., None] * np.array([1.03, 1.0, 0.955])
    save("asphalt", color * relief(stones + grain * 0.5, 0.10))


def slabs(name, n, rows, cols, light, dark, joint, spread=0.16, offset=0.5, rough=0.05, border=None):
    """Каменные плиты rows × cols на плитку."""
    yy, xx = np.mgrid[0:n, 0:n]
    h, w = n / rows, n / cols
    row = (yy // h).astype(int)
    shift = (row % 2) * offset * w
    col = (((xx + shift) % n) // w).astype(int)
    tone = rng.random((rows, cols))
    warm = rng.random((rows, cols))
    fx, fy = ((xx + shift) % w), (yy % h)
    edge = np.minimum(np.minimum(fx, w - fx), np.minimum(fy, h - fy))
    gap = np.clip((edge - joint) / 1.6, 0, 1)
    t = tone[row, col][..., None]
    base = np.array(dark) * (1 - t) + np.array(light) * t
    base = base * (1 + spread * (warm[row, col][..., None] - 0.5) * np.array([1.2, 1.0, 0.7]))
    base = base * (1 + rough * (soft(n, 0.8) + 0.8 * soft(n, 2.5)) + 0.07 * fractal(n, 70, 4))[..., None]
    dirt = np.clip(1 - edge / (joint + 9), 0, 1) * np.clip(fractal(n, 40, 3) * 0.5 + 0.5, 0, 1)
    base = base * (1 - 0.35 * dirt[..., None])
    base = base * (0.32 + 0.68 * gap[..., None])
    save(name, base * relief(gap * 2.2 + 0.25 * soft(n, 1.0), 0.16))


def carpet(n=1024):
    """Плиты Площади Республики: светлые квадраты в тёмных рамах."""
    yy, xx = np.mgrid[0:n, 0:n] / n
    d = np.maximum(np.abs(xx - 0.5), np.abs(yy - 0.5)) * 2
    rose = np.abs(xx - 0.5) + np.abs(yy - 0.5)
    grey, pale, red = np.array([0.15, 0.145, 0.14]), np.array([0.42, 0.37, 0.32]), np.array([0.26, 0.15, 0.115])
    base = np.where((d > 0.86)[..., None], grey, np.where((d > 0.74)[..., None], pale, np.where((rose < 0.24)[..., None], grey, np.where((rose < 0.33)[..., None], pale, red))))
    k = 12
    fx, fy = (xx * k) % 1, (yy * k) % 1
    edge = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy)) * n / k
    gap = np.clip((edge - 0.6) / 1.6, 0, 1)
    tone = rng.random((k, k))[(yy * k).astype(int), (xx * k).astype(int)]
    base = base * (0.84 + 0.32 * tone)[..., None] * (1 + 0.06 * soft(n, 0.9) + 0.07 * fractal(n, 60, 4))[..., None] * (0.4 + 0.6 * gap)[..., None]
    save("carpet", base * relief(gap * 2 + 0.2 * soft(n, 1), 0.14))


if __name__ == "__main__":
    asphalt()
    # тротуар Маштоца и Таманяна: базальт и туф
    slabs("basalt", 1024, 9, 6, (0.27, 0.255, 0.24), (0.15, 0.143, 0.137), 1.4)
    # Северный проспект: полированный светлый гранит
    slabs("granite", 1024, 6, 6, (0.47, 0.42, 0.36), (0.33, 0.295, 0.255), 1.0, spread=0.1, offset=0.0, rough=0.035)
    slabs("kerb", 512, 4, 1, (0.33, 0.32, 0.31), (0.24, 0.235, 0.23), 1.5)
    carpet()
