"""Дальние виды в конце улицы: Опера, Каскад, Матенадаран. Снимок на прозрачном фоне."""

import math
import os
import random
import sys

import bpy
import cv2
import numpy as np

import landmarks
from finish import OUT, encode, film
from letters import cast_letters
from palette import materials
from stage import SUN_GAME, Build, Nodes, camera, daylight, reset, rgb
from trees import CELLS, TILE, cypress, plane


def foliage():
    """Материал листвы: карточки со снимков веток."""
    raw = np.load("/tmp/cards.npy")
    h, w = raw.shape[:2]
    image = bpy.data.images.new("cards", w, h, float_buffer=True, alpha=True)
    image.colorspace_settings.name = "Linear Rec.709"
    data = raw.copy()
    data[..., :3] = np.clip(data[..., :3] / np.maximum(data[..., 3:], 1e-3) * 0.42, 0, 1)
    image.pixels.foreach_set(data[::-1].astype(np.float32).ravel())
    image.pack()
    n = Nodes("foliage")
    picture = n("ShaderNodeTexImage")
    picture.image = image
    shader = n("ShaderNodeBsdfPrincipled", Base_Color=picture.outputs[0], Roughness=0.7, Alpha=picture.outputs[1])
    n.tree.links.new(shader.outputs[0], n.out.inputs[0])
    n.mat["mean"] = rgb("#4a6a2c")
    return n.mat


def tree_mesh(tree, mat):
    mesh = bpy.data.meshes.new("tree")
    mesh.from_pydata([tuple(map(float, p)) for p in tree.where], [], [tuple(tree.index[i : i + 3]) for i in range(0, len(tree.index), 3)])
    layer = mesh.uv_layers.new(name="uv")
    for loop in mesh.loops:
        layer.data[loop.index].uv = tree.uv[loop.vertex_index]
    mesh.materials.append(mat)
    return mesh


def grove(spots, mat, seed=1, kinds=("plane", "plane", "cypress")):
    rng = random.Random(seed)
    made = {"plane": [tree_mesh(plane(k, 9.5, 2.4, 2.9, count=230), mat) for k in (31, 32, 33)], "cypress": [tree_mesh(cypress(k, 8.5, 1.0), mat) for k in (41, 42)]}
    for x, y, z, size in spots:
        thing = bpy.data.objects.new("tree", rng.choice(made[rng.choice(kinds)]))
        thing.location, thing.scale = (x, y, z), (size,) * 3
        thing.rotation_euler[2] = rng.uniform(0, 6.28)
        bpy.context.scene.collection.objects.link(thing)


def hill(height_at, x0, x1, y0, y1, mats, step=2.0):
    b = Build()
    nx, ny = int((x1 - x0) / step), int((y1 - y0) / step)
    at = lambda i, j: (x0 + i * step, y0 + j * step, height_at(x0 + i * step, y0 + j * step))  # noqa: E731
    for i in range(nx):
        for j in range(ny):
            b.face([at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)], "lawn")
    b.soft = True
    return b.mesh("hill", mats)


def make(name, light):
    scene = reset(56)
    scene.render.film_transparent = True
    mats = materials()
    leaves = foliage()
    d = SUN_GAME / np.linalg.norm(SUN_GAME)
    rng = random.Random(8)
    night = light == "night"
    # на дальнем виде солнце сбоку: здание не прячется в собственной тени
    sun = (0.55, -0.55, 0.63)
    daylight(sun, strength=0.25 if night else 11.0, sky=0.045 if night else 0.2, color=(0.6, 0.7, 1.0) if night else (1.0, 0.93, 0.83))
    del d

    def lamp(x, y, z, power, size=2.0, color=(1.0, 0.62, 0.3)):
        data = bpy.data.lights.new("lamp", "AREA")
        data.energy, data.size, data.color = power, size, color
        thing = bpy.data.objects.new("lamp", data)
        thing.location = (x, y, z)
        thing.rotation_euler = (math.radians(118), 0, 0)
        scene.collection.objects.link(thing)

    if name == "opera":
        b = landmarks.opera(lake=False)
        spots = [(rng.uniform(-60, 60), rng.uniform(-14, -5), 0, rng.uniform(0.8, 1.1)) for _ in range(26)]
        grove([s for s in spots if abs(s[0]) > 17], leaves, 2, ("plane",))
        ground = Build()
        ground.box(-150, 150, -60, 60, -0.3, 0, "paving")
        ground.mesh("ground", mats)
        view, frame = (0, -150, 12), (0, 0, 13.5, 92.0, 34.0)
    elif name == "cascade":
        b = landmarks.cascade_tiers(9, 34.0, 5.4, 6.6, 0.93)
        slope = lambda x, y: max(-0.3, (y - 2) * 0.80 - 1.2 - 0.00035 * x * x * max(0, y) ** 0.5) + 0.6 * math.sin(x * 0.21) * math.cos(y * 0.17)  # noqa: E731
        hill(slope, -100, 100, -6, 78, mats)
        spots = []
        while len(spots) < 210:
            x, y = rng.uniform(-95, 95), rng.uniform(0, 74)
            if abs(x) > 34 * 0.93 ** (y / 6.6) / 2 + 6.5:
                spots.append((x, y, slope(x, y) - 0.3, rng.uniform(0.55, 0.95)))
        grove(spots, leaves, 3, ("plane", "cypress"))
        if night:
            for level in range(9):
                w = 34 * 0.93**level * 0.28
                for x in (-w, 0, w):
                    lamp(x, level * 6.6 - 1.5, level * 5.4 + 0.6, 420)
        view, frame = (0, -190, 8), (0, 0, 32.0, 150.0, 76.0)
    else:
        b = landmarks.matenadaran()
        slope = lambda x, y: max(-9.2, min(16.0, -9 + max(0, y + 14) * 0.42 + max(0, abs(x) - 26) * 0.16)) if abs(x) > 31 or y > 13 else -9.2  # noqa: E731
        hill(slope, -100, 100, -14, 80, mats)
        spots = []
        while len(spots) < 130:
            x, y = rng.uniform(-95, 95), rng.uniform(-12, 60)
            if abs(x) > 34 or y > 17:
                spots.append((x, y, slope(x, y) - 0.3, rng.uniform(0.6, 1.0)))
        grove(spots, leaves, 4, ("plane", "cypress"))
        view, frame = (0, -170, -4), (0, 0, 6.0, 120.0, 40.0)
    thing = b.mesh(name, mats)
    cast_letters(b, thing, mats)
    x, y, z, wide, tall = frame
    cam = camera(view, (view[0], y, view[2]), 50)
    distance = y - view[1]
    cam.data.sensor_width = 36
    cam.data.lens = 36 * distance / wide
    width = 1536
    scene.render.resolution_x, scene.render.resolution_y = width, round(width * tall / wide)
    cam.data.shift_y = (z - view[2]) / wide  # вертикали остаются прямыми
    scene.render.image_settings.file_format = "OPEN_EXR"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.filepath = f"/tmp/view_{name}.exr"
    bpy.ops.render.render(write_still=True)
    image = bpy.data.images.load(f"/tmp/view_{name}.exr", check_existing=False)
    px = np.zeros(image.size[0] * image.size[1] * 4, np.float32)
    image.pixels.foreach_get(px)
    px = px.reshape(image.size[1], image.size[0], 4)[::-1]
    alpha = np.clip(px[..., 3:], 0, 1)
    color = encode(film(px[..., :3] / np.maximum(alpha, 1e-3) * (1.5 if night else 0.42)))
    h, w = alpha.shape[:2]
    # дымка: вдали всё светлее и холоднее, у земли сильнее
    haze = np.array([0x3B, 0x41, 0x58] if night else [0xC3, 0xD3, 0xDC]) / 255
    k = (0.16 + 0.34 * (np.arange(h) / h) ** 1.6)[:, None, None]
    color = color * (1 - k) + haze * k
    fade = np.clip(np.minimum(np.arange(w), w - np.arange(w)) / 170, 0, 1)[None, :, None]
    out = np.dstack([color[..., ::-1], alpha * fade])
    path = os.path.join(OUT, f"view_{name}_{light}.webp")
    cv2.imwrite(path, (np.clip(out, 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 88])
    print("VIEW", path, w, h, os.path.getsize(path) // 1024, "КБ", flush=True)


if __name__ == "__main__":
    for item in sys.argv[1:] or ["opera:day", "cascade:day", "matenadaran:day", "cascade:night"]:
        make(*item.split(":"))
