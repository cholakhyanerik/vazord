"""Сцена Blender: свет Еревана, материалы и сборщик сеток.

Дом стоит вдоль оси X, фасад смотрит в −Y, вверх — Z, размеры в метрах.
"""

import math

import bpy
import numpy as np


# ---------- сборщик сеток ----------
class Build:
    """Копит грани, потом отдаёт одну сетку с материалами."""

    def __init__(self):
        self.verts, self.faces, self.slots, self.names = [], [], [], []
        self.soft = False  # сглаживать ли округлые поверхности
        self.uvs = {}  # номер грани → координаты картинки (вывески, ветки, решётки)

    def slot(self, name):
        if name not in self.names:
            self.names.append(name)
        return self.names.index(name)

    def face(self, points, mat, uv=None):
        n = len(self.verts)
        self.verts += [tuple(p) for p in points]
        if uv:
            self.uvs[len(self.faces)] = uv
        self.faces.append(tuple(range(n, n + len(points))))
        self.slots.append(self.slot(mat))

    def box(self, x0, x1, y0, y1, z0, z1, mat, skip=""):
        """Ящик. skip — какие стороны не нужны: l r f b t d."""
        p = lambda x, y, z: (x, y, z)  # noqa: E731
        sides = {
            "f": (p(x0, y0, z0), p(x1, y0, z0), p(x1, y0, z1), p(x0, y0, z1)),
            "b": (p(x1, y1, z0), p(x0, y1, z0), p(x0, y1, z1), p(x1, y1, z1)),
            "l": (p(x0, y1, z0), p(x0, y0, z0), p(x0, y0, z1), p(x0, y1, z1)),
            "r": (p(x1, y0, z0), p(x1, y1, z0), p(x1, y1, z1), p(x1, y0, z1)),
            "t": (p(x0, y0, z1), p(x1, y0, z1), p(x1, y1, z1), p(x0, y1, z1)),
            "d": (p(x0, y1, z0), p(x1, y1, z0), p(x1, y0, z0), p(x0, y0, z0)),
        }
        for key, quad in sides.items():
            if key not in skip:
                self.face(quad, mat)

    def along(self, profile, x0, x1, mat, caps=True):
        """Тянет профиль [(вынос вперёд, высота), …] вдоль фасада: карниз, пояс, подоконник."""
        for (a, z0), (b, z1) in zip(profile, profile[1:]):
            self.face([(x0, -a, z0), (x1, -a, z0), (x1, -b, z1), (x0, -b, z1)], mat)
        if caps:
            low, high = profile[0][1], profile[-1][1]
            ring = [(0, low), *profile, (0, high)]
            self.face([(x0, -a, z) for a, z in reversed(ring)], mat)
            self.face([(x1, -a, z) for a, z in ring], mat)

    def tube(self, x, y, z0, z1, r0, r1, mat, sides=10, cap=False):
        ring = [(math.cos(2 * math.pi * i / sides), math.sin(2 * math.pi * i / sides)) for i in range(sides)]
        for (c0, s0), (c1, s1) in zip(ring, ring[1:] + ring[:1]):
            self.face([(x + c0 * r0, y + s0 * r0, z0), (x + c1 * r0, y + s1 * r0, z0),
                       (x + c1 * r1, y + s1 * r1, z1), (x + c0 * r1, y + s0 * r1, z1)], mat)
        if cap:
            self.face([(x + c * r1, y + s * r1, z1) for c, s in ring], mat)

    def lathe(self, x, y, profile, mat, sides=10):
        for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
            self.tube(x, y, z0, z1, r0, r1, mat, sides)

    def add(self, other, move=(0, 0, 0), turn=0.0, scale=1.0):
        c, s = math.cos(turn), math.sin(turn)
        n = len(self.verts)
        for x, y, z in other.verts:
            x, y, z = x * scale, y * scale, z * scale
            self.verts.append((x * c - y * s + move[0], x * s + y * c + move[1], z + move[2]))
        shift = len(self.faces)
        for i, face in enumerate(other.faces):
            self.faces.append(tuple(n + k for k in face))
            self.slots.append(self.slot(other.names[other.slots[i]]))
            if i in other.uvs:
                self.uvs[shift + i] = other.uvs[i]

    def mesh(self, name, materials):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts, [], self.faces)
        for slot in self.names:
            mesh.materials.append(materials[slot])
        mesh.polygons.foreach_set("material_index", self.slots)
        if self.uvs:
            layer = mesh.uv_layers.new(name="picture")
            for i, uv in self.uvs.items():
                for loop, point in zip(mesh.polygons[i].loop_indices, uv):
                    layer.data[loop].uv = point
        if self.soft:
            import bmesh

            bm = bmesh.new()
            bm.from_mesh(mesh)
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
            bm.to_mesh(mesh)
            bm.free()
            mesh.shade_smooth_by_angle(angle=math.radians(38)) if hasattr(mesh, "shade_smooth_by_angle") else mesh.shade_smooth()
        mesh.update()
        thing = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(thing)
        return thing


# ---------- материалы ----------
class Nodes:
    """Короткая запись узлов: n('ShaderNodeTexNoise', Scale=3, Vector=x)."""

    def __init__(self, name):
        self.mat = bpy.data.materials.new(name)
        self.mat.use_nodes = True
        self.tree = self.mat.node_tree
        self.tree.nodes.clear()
        self.out = self.tree.nodes.new("ShaderNodeOutputMaterial")

    def __call__(self, kind, _props=None, **inputs):
        node = self.tree.nodes.new(kind)
        for key, value in (_props or {}).items():
            setattr(node, key, value)
        for key, value in inputs.items():
            self.set(node, key.replace("_", " "), value)
        return node

    def set(self, node, key, value):
        socket = node.inputs[int(key)] if key.isdigit() else node.inputs[key]
        if isinstance(value, bpy.types.NodeSocket):
            self.tree.links.new(value, socket)
        else:
            socket.default_value = value

    def math(self, op, a, b=0.0, c=0.0, clamp=False):
        node = self.tree.nodes.new("ShaderNodeMath")
        node.operation, node.use_clamp = op, clamp
        for i, value in enumerate((a, b, c)):
            self.set(node, str(i), value)
        return node.outputs[0]

    def mix(self, factor, a, b, blend="MIX"):
        node = self.tree.nodes.new("ShaderNodeMix")
        node.data_type, node.blend_type, node.clamp_factor = "RGBA", blend, True
        self.set(node, "0", factor)
        for i, value in ((6, a), (7, b)):
            self.set(node, str(i), value)
        return node.outputs[2]

    def ramp(self, value, low, high, a=0.0, b=1.0):
        node = self("ShaderNodeMapRange", {"clamp": True, "interpolation_type": "SMOOTHSTEP"})
        for i, v in enumerate((value, low, high, a, b)):
            self.set(node, str(i), v)
        return node.outputs[0]

    def noise(self, vector, scale, detail=4.0, rough=0.55):
        return self("ShaderNodeTexNoise", Vector=vector, Scale=scale, Detail=detail, Roughness=rough).outputs[0]

    def finish(self, color, rough=0.85, bump=None, height=0.01, metal=0.0, mean=None, **more):
        """height — на сколько метров выступает рисунок рельефа."""
        shader = self("ShaderNodeBsdfPrincipled", Base_Color=color, Roughness=rough, Metallic=metal, **more)
        if bump is not None:
            self.set(shader, "Normal", self("ShaderNodeBump", Height=bump, Distance=height, Strength=1.0).outputs[0])
        self.tree.links.new(shader.outputs[0], self.out.inputs[0])
        # средний цвет: им материал отражает свет на соседей при просчёте
        self.mat["mean"] = tuple(mean or (color if isinstance(color, tuple) else (0.4, 0.35, 0.32, 1.0)))
        return self.mat


def rgb(code):
    """#rrggbb → линейный цвет."""
    values = [int(code[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    return (*(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in values), 1.0)


def wall_space(n):
    """(вдоль стены, вверх, 0): одинаково для фасада и торца."""
    p = n("ShaderNodeSeparateXYZ", Vector=n("ShaderNodeNewGeometry").outputs["Position"])
    along = n.math("ADD", p.outputs[0], p.outputs[1])
    return n("ShaderNodeCombineXYZ", X=along, Y=p.outputs[2]).outputs[0], p.outputs[2]


def dirt(n, color, z, amount=0.55):
    """Пыль в углах, потёки под карнизами, тёмный низ."""
    position = n("ShaderNodeNewGeometry").outputs["Position"]
    corner = n("ShaderNodeAmbientOcclusion", {"samples": 6, "only_local": True}, Distance=0.55).outputs["AO"]
    corner = n.ramp(corner, 0.25, 0.95, 1.0, 0.0)
    stretched = n("ShaderNodeVectorMath", {"operation": "MULTIPLY"}, **{"0": position, "1": (2.2, 2.2, 0.12)}).outputs[0]
    streaks = n.ramp(n.noise(stretched, 1.6, 5.0, 0.6), 0.5, 0.74)
    low = n.ramp(z, 0.0, 1.3, 0.75, 0.0)
    patches = n.ramp(n.noise(position, 0.35, 5.0, 0.6), 0.45, 0.8, 0.0, 0.5)
    total = n.math("ADD", n.math("MULTIPLY", corner, 0.75), n.math("MULTIPLY", streaks, 0.4))
    total = n.math("ADD", total, n.math("ADD", low, patches), 0)
    total = n.math("MULTIPLY", total, amount, clamp=True)
    return n.mix(total, color, n.mix(1.0, color, (0.36, 0.32, 0.29, 1), "MULTIPLY"))


def tuff(name, light, dark, odd, block=(0.62, 0.31), joint=0.006, wear=0.55):
    """Кладка из туфа: камни разного тона, поры, тонкие швы."""
    n = Nodes(name)
    wall, z = wall_space(n)
    size = dict(Scale=1.0, Mortar_Size=joint, Mortar_Smooth=0.3, Brick_Width=block[0], Row_Height=block[1])
    props = {"offset": 0.5, "offset_frequency": 2, "squash": 0.72, "squash_frequency": 3}
    brick = n("ShaderNodeTexBrick", props, Vector=wall, Color1=(0, 0, 0, 1), Color2=(1, 1, 1, 1), Mortar=(0.5, 0.5, 0.5, 1), Bias=0.0, **size)
    tone = n("ShaderNodeSeparateColor", Color=brick.outputs[0]).outputs[0]
    position = n("ShaderNodeNewGeometry").outputs["Position"]
    base = n.mix(tone, rgb(dark), rgb(light))
    # каждый восьмой камень — другого цвета, как в настоящей кладке
    special = n("ShaderNodeTexWhiteNoise", {"noise_dimensions": "1D"}, W=n.math("MULTIPLY", tone, 913.0)).outputs[0]
    base = n.mix(n.ramp(special, 0.84, 0.88), base, rgb(odd))
    base = n.mix(n.ramp(n.noise(position, 5.0, 6.0, 0.7), 0.35, 0.7, 0.0, 0.35), base, n.mix(1.0, base, (0.62, 0.58, 0.56, 1), "MULTIPLY"))
    grain = n.noise(position, 70.0, 3.0, 0.7)
    base = n.mix(n.ramp(grain, 0.3, 0.7, 0.0, 0.3), base, n.mix(1.0, base, (1.35, 1.32, 1.3, 1), "MULTIPLY"))
    pits = n("ShaderNodeTexVoronoi", Vector=position, Scale=26.0, Randomness=1.0).outputs[0]
    pits = n.ramp(pits, 0.1, 0.3)
    base = n.mix(n.ramp(pits, 0.0, 1.0, 0.45, 0.0), base, n.mix(1.0, base, (0.4, 0.36, 0.34, 1), "MULTIPLY"))
    base = n.mix(brick.outputs[1], base, n.mix(1.0, rgb(dark), (0.62, 0.6, 0.58, 1), "MULTIPLY"))
    seam = n.math("SUBTRACT", 1.0, brick.outputs[1])
    relief = n.math("ADD", n.math("MULTIPLY", seam, 0.7), n.math("MULTIPLY", pits, 0.18))
    relief = n.math("ADD", relief, n.math("MULTIPLY", grain, 0.12))
    relief = n.math("ADD", relief, n.math("MULTIPLY", tone, 0.25))  # камни чуть выступают вразнобой
    mean = tuple(0.42 * (a + b) for a, b in zip(rgb(light), rgb(dark)))
    return n.finish(dirt(n, base, z, wear), 0.92, relief, 0.012, mean=mean)


def stone(name, color, wear=0.5, grain=40.0, speckle=0.25, rough=0.85, seams=None):
    """Гладкий камень: наличники, карнизы, цоколь."""
    n = Nodes(name)
    wall, z = wall_space(n)
    position = n("ShaderNodeNewGeometry").outputs["Position"]
    small = n.noise(position, grain, 4.0, 0.7)
    base = n.mix(n.ramp(small, 0.3, 0.7), n.mix(1.0, rgb(color), (1 - speckle,) * 3 + (1,), "MULTIPLY"), rgb(color))
    base = n.mix(n.ramp(n.noise(position, 1.3, 5.0), 0.35, 0.75, 0, 0.4), base, n.mix(1.0, base, (0.75, 0.73, 0.7, 1), "MULTIPLY"))
    relief = n.math("MULTIPLY", small, 0.3)
    if seams:
        brick = n("ShaderNodeTexBrick", Vector=wall, Color1=(0.86, 0.86, 0.86, 1), Color2=(1.08, 1.08, 1.08, 1), Mortar=(0.45, 0.45, 0.45, 1),
                  Scale=1.0, Mortar_Size=0.005, Mortar_Smooth=0.2, Brick_Width=seams[0], Row_Height=seams[1])
        base = n.mix(1.0, base, brick.outputs[0], "MULTIPLY")
        relief = n.math("SUBTRACT", relief, brick.outputs[1])
    return n.finish(dirt(n, base, z, wear), rough, relief, 0.006, mean=tuple(0.8 * v for v in rgb(color)))


def paint(name, color, rough=0.5, metal=0.0, wear=0.0):
    n = Nodes(name)
    base = rgb(color)
    if wear:
        _, z = wall_space(n)
        base = dirt(n, n.mix(0.0, base, base), z, wear)
    return n.finish(base, rough, metal=metal, mean=rgb(color))


def window(name, tint="#1a2126", curtain=True):
    """Окно: тёмное стекло, за которым занавески у половины квартир."""
    n = Nodes(name)
    position = n("ShaderNodeNewGeometry").outputs["Position"]
    p = n("ShaderNodeSeparateXYZ", Vector=position)
    base = rgb(tint)
    if curtain:
        cell = n("ShaderNodeCombineXYZ", X=n.math("FLOOR", n.math("DIVIDE", p.outputs[0], 0.83)), Y=n.math("FLOOR", n.math("DIVIDE", p.outputs[2], 1.7)))
        luck = n("ShaderNodeTexWhiteNoise", {"noise_dimensions": "3D"}, Vector=cell.outputs[0]).outputs[0]
        folds = n.ramp(n.noise(n("ShaderNodeCombineXYZ", X=n.math("MULTIPLY", p.outputs[0], 9.0)).outputs[0], 1.0, 2.0), 0.3, 0.7, 0.25, 0.6)
        cloth = n.mix(folds, (0.05, 0.045, 0.04, 1), (0.42, 0.38, 0.33, 1))
        base = n.mix(n.math("MULTIPLY", n.ramp(luck, 0.45, 0.5), 0.75), base, cloth)
    return n.finish(base, 0.04, IOR=1.6)


# ---------- свет ----------
SUN_GAME = np.array([0.40, 0.72, -0.57])  # откуда светит солнце в игре: справа, сверху, спереди


def local_sun(side):
    """Солнце относительно дома: side −1 — левая сторона улицы, +1 — правая."""
    x, y, z = SUN_GAME / np.linalg.norm(SUN_GAME)
    return (side * z, side * x, y)


def daylight(direction, strength=4.6, sky=0.36, color=(1.0, 0.91, 0.79), angle=0.9):
    scene = bpy.context.scene
    lamp = bpy.data.lights.new("sun", "SUN")
    lamp.energy, lamp.angle, lamp.color = strength, math.radians(angle), color
    sun = bpy.data.objects.new("sun", lamp)
    from mathutils import Vector

    sun.rotation_euler = Vector(direction).to_track_quat("Z", "Y").to_euler()
    scene.collection.objects.link(sun)
    world = bpy.data.worlds.new("sky")
    world.use_nodes = True
    scene.world = world
    tree = world.node_tree
    texture = tree.nodes.new("ShaderNodeTexSky")
    texture.sky_type = "MULTIPLE_SCATTERING"
    texture.sun_disc = False
    x, y, z = direction
    texture.sun_elevation = math.asin(z)
    texture.sun_rotation = math.atan2(x, y)
    back = tree.nodes["Background"]
    # чистое небо слишком синее для теней города: приглушаем
    soft = tree.nodes.new("ShaderNodeHueSaturation")
    soft.inputs["Saturation"].default_value = 0.62
    tree.links.new(texture.outputs[0], soft.inputs["Color"])
    tree.links.new(soft.outputs[0], back.inputs[0])
    back.inputs[1].default_value = sky
    return sun


def reset(samples=64):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.03
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = 3
    scene.cycles.caustics_reflective = scene.cycles.caustics_refractive = False
    scene.render.threads_mode = "AUTO"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    return scene


def camera(place, target, lens=28.0):
    from mathutils import Vector

    data = bpy.data.cameras.new("camera")
    data.lens = lens
    data.clip_end = 5000
    thing = bpy.data.objects.new("camera", data)
    thing.location = place
    thing.rotation_euler = (Vector(target) - Vector(place)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(thing)
    bpy.context.scene.camera = thing
    return thing


def shoot(path, width=960, height=540):
    scene = bpy.context.scene
    scene.render.resolution_x, scene.render.resolution_y = width, height
    scene.render.image_settings.file_format = "JPEG" if path.endswith("jpg") else "PNG"
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
