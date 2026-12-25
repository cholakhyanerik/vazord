"""Просчёт света на здании: из сцены Blender получается лёгкая сетка и картинка с готовым светом."""

import math
import os
import time

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import meshfile
from letters import cast_letters
from palette import materials
from stage import SUN_GAME, Build, daylight, local_sun, reset

ONLY_MESH = bool(os.environ.get("VAZORD_ONLY_MESH"))  # только сетки, без просчёта: для проверки
RAW = os.environ.get("VAZORD_RAW", "/tmp/bake")
WALL = 11.3  # м от середины улицы до фасада
FLAT = {"iron": "rail"}  # прутья в игре заменяет одна плоскость с узором


def eyes(side, wall=WALL, ahead=70.0, width=0.0):
    """Откуда бегун видит здание, в осях здания. Он всегда смотрит вперёд и приходит издалека."""
    points = []
    for lane in (-3.5, 0.0, 3.5):
        for back in (1.0, 5.0, 10.0, 18.0, 32.0, ahead):
            for up in (1.6, 4.5, 7.0):
                # вдоль X дома: слева от дороги бегун приходит со стороны −X, справа — со стороны +X
                near = -width / 2 if side < 0 else width / 2
                for inside in (0.0, 0.35, 0.7):
                    x = near + side * back - side * inside * width
                    points.append(Vector((x, -(wall + side * -lane), up)))
    return points


def street_eyes(place):
    """То же для вещей на улице: X вправо, Y вперёд, вещь стоит на расстоянии place от середины."""
    return [Vector((lane - place, -back, up)) for lane in (-3.6, -1.2, 1.2, 3.6) for back in (0.0, 2.0, 4.5, 8.0, 14.0, 30.0, 70.0) for up in (1.7, 3.4, 6.0)]


def street_context(place):
    """Улица вокруг вещи: дорога и дома с двух сторон."""
    walls, ground = Build(), Build()
    for side in (-1, 1):
        a, b = sorted((side * WALL - place, side * (WALL + 9) - place))
        walls.box(a, b, -60, 60, 0, 17, "tuff")
    ground.box(-6.1 - place, 6.1 - place, -60, 90, -0.3, 0, "asphalt")
    for side in (-1, 1):
        a, b = sorted((side * 6.1 - place, side * WALL - place))
        ground.box(a, b, -60, 90, -0.3, 0.16, "paving")
    return [walls, ground]


def cull(thing, points):
    """Выбрасывает грани, которых бегун никогда не увидит."""
    mesh = thing.data
    tree = BVHTree.FromPolygons([v.co for v in mesh.vertices], [tuple(p.vertices) for p in mesh.polygons], epsilon=0.0)
    keep = np.zeros(len(mesh.polygons), bool)
    for p in mesh.polygons:
        corners = [mesh.vertices[i].co for i in p.vertices]
        spots = [p.center] + [p.center.lerp(c, 0.9) for c in corners[:8]]
        for spot in spots:
            for eye in points:
                ray = eye - spot
                if p.normal.dot(ray) <= 0.02 * ray.length:
                    continue
                away = ray.normalized()
                if tree.ray_cast(spot + p.normal * 0.004 + away * 0.004, away, ray.length)[0] is None:
                    keep[p.index] = True
                    break
            if keep[p.index]:
                break
    return keep


def face_viewer(thing, points):
    """Переворачивает грани, которые видны только с изнанки: иначе на их месте в игре будет дыра."""
    mesh = thing.data
    front = cull(thing, points)
    mesh.flip_normals()
    back = cull(thing, points)
    mesh.flip_normals()
    wrong = back & ~front
    for p in mesh.polygons:
        if wrong[p.index]:
            p.flip()
    mesh.update()
    return front | back


def join(things):
    bpy.ops.object.select_all(action="DESELECT")
    for thing in things:
        thing.select_set(True)
    bpy.context.view_layer.objects.active = things[0]
    bpy.ops.object.join()
    return things[0]


def unwrap(thing, eye, facade=True):
    """Раскладывает грани на листе: ближним и обращённым к бегуну — больше места."""
    mesh = thing.data
    layer = mesh.uv_layers.new(name="atlas")
    mesh.uv_layers.active = layer
    bpy.ops.object.select_all(action="DESELECT")
    thing.select_set(True)
    bpy.context.view_layer.objects.active = thing
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=0.0005)
    bpy.ops.mesh.normals_make_consistent(inside=False) if False else None
    bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=0.0, area_weight=0.0, correct_aspect=False, scale_to_bounds=False)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode="OBJECT")
    rescale(thing, eye, facade)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, rotate_method="AXIS_ALIGNED", scale=True, margin_method="FRACTION", margin=0.0011, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")


def rescale(thing, eye, facade=True):
    """Верхним этажам, торцам и мелочи хватает картинки пореже."""
    mesh = thing.data
    uv = mesh.uv_layers["atlas"].data
    points = np.zeros(len(uv) * 2)
    uv.foreach_get("uv", points)
    points = points.reshape(-1, 2)
    # острова — связные куски развёртки
    key = {}
    parent = list(range(len(mesh.polygons)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for p in mesh.polygons:
        loops = list(p.loop_indices)
        for a, b in zip(loops, loops[1:] + loops[:1]):
            ends = sorted((mesh.loops[a].vertex_index, *np.round(points[a], 5)) for a in (a, b))
            edge = (tuple(ends[0]), tuple(ends[1]))
            if edge in key:
                parent[find(p.index)] = find(key[edge])
            else:
                key[edge] = p.index
    islands = {}
    for p in mesh.polygons:
        islands.setdefault(find(p.index), []).append(p)
    for faces in islands.values():
        loops = [i for p in faces for i in p.loop_indices]
        area = sum(p.area for p in faces) or 1e-9
        center = sum((p.center * p.area for p in faces), Vector()) / area
        normal = sum((p.normal * p.area for p in faces), Vector()).normalized()
        distance = max(9.0, (eye - center).length)
        k = min(1.0, 14.0 / distance) ** 0.6
        k *= 0.55 + 0.45 * (abs(normal.y) if facade else max(0.0, normal.dot((eye - center).normalized())))
        if area < 0.03:
            k *= 0.8
        a = points[loops].mean(axis=0)
        points[loops] = a + (points[loops] - a) * k
    uv.foreach_set("uv", points.ravel())


def context(side, width, high, wall=WALL):
    """Соседи и дом напротив: от них отражается свет, они же дают тень."""
    b = Build()
    b.box(-420, 420, -2 * wall - 8, -2 * wall, 0, high * 0.92, "tuff")  # длинный: он отражается в стёклах
    ground = Build()
    ground.box(-420, 420, -wall - 6.1, -wall + 6.1, -0.2, 0, "asphalt")
    ground.box(-420, 420, -wall + 6.1, 0.02, -0.2, 0.16, "paving")
    ground.box(-420, 420, -2 * wall, -wall - 6.1, -0.2, 0.16, "paving")
    near, far = Build(), Build()
    near.box(-width / 2 - 24, -width / 2 - 1.2, 0.0, 11, 0, high * 0.95, "tuff")
    far.box(width / 2 + 1.2, width / 2 + 24, 0.0, 11, 0, high * 0.95, "tuff")
    return [b, ground, near, far]


def smooth(pixels):
    """Убирает шум просчёта встроенным в Blender фильтром."""
    size = pixels.shape[0]
    scene = bpy.data.scenes.new("smooth")
    tree = bpy.data.node_groups.new("smooth", "CompositorNodeTree")
    scene.compositing_node_group = tree
    tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    image = bpy.data.images.new("noisy", size, size, float_buffer=True, alpha=False)
    image.colorspace_settings.name = "Linear Rec.709"
    full = np.ones((size, size, 4), np.float32)
    full[..., :3] = pixels
    image.pixels.foreach_set(full.ravel())
    image.update()
    source, clean, out = (tree.nodes.new(k) for k in ("CompositorNodeImage", "CompositorNodeDenoise", "NodeGroupOutput"))
    source.image = image
    tree.links.new(source.outputs[0], clean.inputs[0])
    tree.links.new(clean.outputs[0], out.inputs[0])
    scene.render.resolution_x = scene.render.resolution_y = size
    scene.render.resolution_percentage = 100
    scene.render.use_compositing = True
    scene.render.image_settings.file_format = "OPEN_EXR"
    scene.render.image_settings.color_depth = "32"
    path = os.path.join(RAW, f"smooth{os.getpid()}.exr")
    scene.render.filepath = path
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 1
    bpy.ops.render.render(write_still=True, scene=scene.name)
    result = bpy.data.images.load(path, check_existing=False)
    values = np.zeros(size * size * 4, np.float32)
    result.pixels.foreach_get(values)
    bpy.data.images.remove(result)
    bpy.data.images.remove(image)
    bpy.data.scenes.remove(scene)
    return values.reshape(size, size, 4)[..., :3]


def raster(mesh, size):
    """Для каждой точки листа: какой материал и куда смотрит грань."""
    import cv2

    uv = np.zeros(len(mesh.loops) * 2, np.float32)
    mesh.uv_layers["atlas"].data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2) * size
    slots = np.full((size, size), -1, np.int16)
    normals = np.zeros((size, size, 3), np.float32)
    for grow in (3, 0):  # сначала с запасом на швы, потом точно
        for p in mesh.polygons:
            shape = np.round((uv[list(p.loop_indices)] - 0.5) * 16).astype(np.int32)
            if grow:
                cv2.polylines(slots, [shape], True, int(p.material_index), grow * 2, shift=4)
                cv2.polylines(normals, [shape], True, tuple(float(v) for v in p.normal), grow * 2, shift=4)
            cv2.fillPoly(slots, [shape], int(p.material_index), shift=4)
            cv2.fillPoly(normals, [shape], tuple(float(v) for v in p.normal), shift=4)
    return slots, normals


def picture(target, kind, size, samples):
    """Одна запечённая картинка, строки снизу вверх, линейный цвет."""
    scene = bpy.context.scene
    image = bpy.data.images.new(kind, size, size, float_buffer=True, alpha=False)
    image.colorspace_settings.name = "Non-Color" if kind == "NORMAL" else "Linear Rec.709"
    for slot in target.material_slots:
        tree = slot.material.node_tree
        node = tree.nodes.get("bake target") or tree.nodes.new("ShaderNodeTexImage")
        node.name, node.image = "bake target", image
        tree.nodes.active = node
    scene.cycles.samples = samples
    options = {"type": kind, "use_clear": True, "margin": 8 * size // 1024}
    if kind == "DIFFUSE":
        options["pass_filter"] = {"COLOR"}
    if kind == "NORMAL":
        options["normal_space"] = "OBJECT"
    bpy.ops.object.bake(**options)
    pixels = np.zeros(size * size * 4, np.float32)
    image.pixels.foreach_get(pixels)
    bpy.data.images.remove(image)
    return pixels.reshape(size, size, 4)[..., :3].copy()


def bake(b, name, side, *, size=2048, samples=32, wall=WALL, around=True, high=18.0, width=None, extra=None, sun=None, place=None, paints=None, blob=False, direct=False):
    """b — сборщик здания, side — сторона улицы. Лист с цветом и светом ложится в RAW, сетка — в игру.

    direct — для лака и стекла: свет считается сразу с отражениями, без разделения на цвет и свет.
    place задают вещам, которые стоят на самой улице (машины, фонари): это их расстояние от середины дороги.
    """
    import bmesh

    if ONLY_MESH:
        samples = 1
    started = time.time()
    said = lambda *what: print(name, *what, f"{time.time() - started:.0f} c", flush=True)  # noqa: E731
    scene = reset(samples)
    scene.cycles.use_denoising = False
    scene.cycles.use_adaptive_sampling = False
    mats = {**materials(), **(paints() if paints else {})}
    xs = [v[0] for v in b.verts]
    width = width or max(xs) - min(xs)
    direction = sun or (local_sun(side) if place is None else tuple(np.array([SUN_GAME[0], -SUN_GAME[2], SUN_GAME[1]]) / np.linalg.norm(SUN_GAME)))
    daylight(direction)
    thing = b.mesh(name, mats)
    letters = cast_letters(b, thing, mats)
    if letters:
        for item in letters:
            matrix = item.matrix_basis.copy()
            item.parent = None
            item.data.transform(matrix)
            item.matrix_basis.identity()
        thing = join([thing, *letters])
    for i, item in enumerate([*((context(side, width, high, wall) if place is None else street_context(place)) if around else []), *(extra() if extra else [])]):
        item.mesh(f"around{i}", mats)

    # полная модель остаётся в сцене ради теней, а в игру идёт урезанная копия
    mesh = thing.data
    keep = face_viewer(thing, eyes(side, wall, width=width) if place is None else street_eyes(place))
    flat = [i for i, m in enumerate(mesh.materials) if m.name.split(".")[0] in FLAT]
    keep &= ~np.isin(np.array([p.material_index for p in mesh.polygons]), flat)
    target = thing.copy()
    target.data = mesh.copy()
    target.name = "target"
    scene.collection.objects.link(target)

    def drop(item, mask):
        bm = bmesh.new()
        bm.from_mesh(item.data)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if not mask[f.index]], context="FACES")
        bm.to_mesh(item.data)
        bm.free()

    drop(target, keep)
    drop(thing, ~keep)
    near = -width / 2 if side < 0 else width / 2
    eye = Vector((near + side * 7.0, -wall, 3.6)) if place is None else Vector((-place, -7.0, 3.4))
    unwrap(target, eye, place is None)
    said("граней", len(target.data.polygons), "из", len(keep))
    write_mesh(target, name, rails=[[round(float(v), 3) for v in (xa, z, -ya, xb, z, -yb, h)] for xa, ya, xb, yb, z, h in getattr(b, "rails", [])], **({"blob": True} if blob else {}))

    if ONLY_MESH:
        return
    cam = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
    cam.location = eye
    scene.collection.objects.link(cam)
    scene.camera = cam
    bpy.ops.object.select_all(action="DESELECT")
    target.select_set(True)
    bpy.context.view_layer.objects.active = target
    scene.render.bake.margin_type = "EXTEND"
    scene.render.bake.view_from = "ACTIVE_CAMERA"

    color = picture(target, "DIFFUSE", size, 6)
    said("цвет")
    bumps = picture(target, "NORMAL", size, 3) * 2 - 1
    said("рельеф")
    # свет считаем на гладких одноцветных копиях материалов: так быстрее и без шума
    names = [slot.material.name.split(".")[0] for slot in target.material_slots]
    mean = np.ones((len(names), 3), np.float32)
    glossy = np.zeros(len(names), bool)
    for i, (key, slot) in enumerate(zip(names, target.material_slots)):
        glossy[i] = direct or "glass" in key
        mean[i] = slot.material["mean"][:3]
    for mat in bpy.data.materials:
        if not direct and "mean" in mat and "glass" not in mat.name:
            shader = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            for key in ("Base Color", "Normal", "Roughness"):
                for link in list(shader.inputs[key].links):
                    mat.node_tree.links.remove(link)
            shader.inputs["Base Color"].default_value = tuple(mat["mean"])
            shader.inputs["Metallic"].default_value = 0
            shader.inputs["Roughness"].default_value = 1
            shader.inputs["Specular IOR Level"].default_value = 0
            shader.inputs["Coat Weight"].default_value = 0
    half = size if direct else size // 2
    total = smooth(picture(target, "COMBINED", half, samples))
    said("свет")
    back = scene.world.node_tree.nodes["Background"].inputs[1]
    power, back.default_value = back.default_value, 0.0
    bounces, scene.cycles.max_bounces = scene.cycles.max_bounces, 0
    sunny = picture(target, "COMBINED", half, 10)
    back.default_value, scene.cycles.max_bounces = power, bounces
    slots, normals = raster(target.data, size)
    np.savez_compressed(os.path.join(RAW, f"{name}.npz"), color=color.astype(np.float16), bumps=(bumps * 127).astype(np.int8),
                        total=total.astype(np.float16), sunny=sunny.astype(np.float16), slots=slots, normals=(normals * 127).astype(np.int8),
                        mean=mean, glossy=glossy, sun=np.array(direction), names=np.array(names))
    said("готово")


def write_mesh(thing, name, **more):
    """Свой простой формат: заголовок JSON, потом координаты, развёртка и треугольники."""
    mesh = thing.data
    mesh.calc_loop_triangles()
    count = len(mesh.loops)
    where, spots = np.zeros(len(mesh.vertices) * 3, np.float32), np.zeros(count, np.int32)
    mesh.vertices.foreach_get("co", where)
    mesh.loops.foreach_get("vertex_index", spots)
    where = where.reshape(-1, 3)[spots]
    uv = np.zeros(count * 2, np.float32)
    mesh.uv_layers["atlas"].data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    corners = np.zeros(len(mesh.loop_triangles) * 3, np.int32)
    mesh.loop_triangles.foreach_get("loops", corners)
    where = np.stack([where[:, 0], where[:, 2], -where[:, 1]], axis=1)  # в оси игры
    packed = np.concatenate([np.round(where * 500) / 500, np.round(uv * 65535)], axis=1)
    unique, back = np.unique(packed, axis=0, return_inverse=True)
    index = back.ravel()[corners]
    save_mesh(name, unique[:, :3], unique[:, 3:], index, **more)


def save_mesh(name, where, uv, index, **more):
    low, high = where.min(axis=0), where.max(axis=0)
    span = np.maximum(high - low, 1e-6)
    head = {"low": [round(float(v), 4) for v in low], "span": [round(float(v), 4) for v in span], **more}
    meshfile.write(name, head, np.round((where - low) / span * 65535), uv, index)
    print(name, "вершин", len(where), "треугольников", len(index) // 3, flush=True)
