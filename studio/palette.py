"""Все материалы города по именам."""

from stage import dirt, Nodes, paint, rgb, stone, tuff, wall_space, window


def asphalt(name="asphalt"):
    n = Nodes(name)
    position = n("ShaderNodeNewGeometry").outputs["Position"]
    fine = n.noise(position, 90.0, 3.0, 0.8)
    wide = n.noise(position, 0.5, 6.0, 0.6)
    base = n.mix(n.ramp(fine, 0.3, 0.75), (0.035, 0.036, 0.038, 1), (0.13, 0.13, 0.128, 1))
    base = n.mix(n.ramp(wide, 0.35, 0.7, 0, 0.6), base, (0.1, 0.098, 0.093, 1))
    return n.finish(base, 0.85, fine, 0.004, mean=(0.075, 0.074, 0.072, 1))


def paving(name="paving"):
    n = Nodes(name)
    position = n("ShaderNodeNewGeometry").outputs["Position"]
    brick = n("ShaderNodeTexBrick", {"offset": 0.5}, Vector=position, Color1=(0.2, 0.185, 0.18, 1), Color2=(0.36, 0.335, 0.32, 1), Mortar=(0.08, 0.075, 0.07, 1),
              Scale=1.0, Mortar_Size=0.006, Brick_Width=0.6, Row_Height=0.4)
    base = n.mix(n.ramp(n.noise(position, 0.8, 6.0, 0.65), 0.35, 0.75, 0, 0.5), brick.outputs[0], (0.17, 0.155, 0.145, 1))
    return n.finish(base, 0.8, n.math("SUBTRACT", n.noise(position, 40.0), brick.outputs[1]), 0.004, mean=(0.24, 0.225, 0.21, 1))


def roof_tin(name="roof"):
    n = Nodes(name)
    position = n("ShaderNodeNewGeometry").outputs["Position"]
    base = n.mix(n.ramp(n.noise(position, 1.2, 6.0, 0.7), 0.35, 0.7), rgb("#7d4a36"), rgb("#9c6a4e"))
    return n.finish(base, 0.6, mean=rgb("#8c5a42"))


def shop_glass(name="shopglass"):
    """Витрина: в глубине тёплый свет, полки и тёмный товар."""
    n = Nodes(name)
    p = n("ShaderNodeSeparateXYZ", Vector=n("ShaderNodeNewGeometry").outputs["Position"])
    along, up = n.math("ADD", p.outputs[0], p.outputs[1]), p.outputs[2]
    goods = n("ShaderNodeTexBrick", {"offset": 0.37, "offset_frequency": 1}, Vector=n("ShaderNodeCombineXYZ", X=along, Y=up).outputs[0],
              Color1=(0, 0, 0, 1), Color2=(1, 1, 1, 1), Mortar=(0, 0, 0, 1), Scale=1.0, Mortar_Size=0.025, Mortar_Smooth=0.6, Brick_Width=0.16, Row_Height=0.42)
    tone = n("ShaderNodeSeparateColor", Color=goods.outputs[0]).outputs[0]
    things = n("ShaderNodeValToRGB", **{"0": tone})
    stops = things.color_ramp
    for i, (at, code) in enumerate(((0.0, "#1a1410"), (0.3, "#4a3524"), (0.5, "#6e5136"), (0.68, "#8a7a5e"), (0.8, "#5b2f28"), (0.92, "#3d4a48"))):
        stop = stops.elements[i] if i < 2 else stops.elements.new(at)
        stop.position, stop.color = at, rgb(code)
    shelves = n.mix(goods.outputs[1], things.outputs[0], rgb("#120e0c"))
    lit = n.ramp(up, 0.5, 3.4, 0.25, 1.0)
    lamps = n("ShaderNodeTexVoronoi", Vector=n("ShaderNodeCombineXYZ", X=n.math("MULTIPLY", along, 0.8), Y=n.math("MULTIPLY", up, 0.8)).outputs[0], Scale=1.0).outputs[0]
    lit = n.math("MULTIPLY", lit, n.ramp(lamps, 0.0, 0.9, 1.5, 0.35))
    glow = n.mix(1.0, shelves, n("ShaderNodeCombineColor", **{"0": lit, "1": n.math("MULTIPLY", lit, 0.8), "2": n.math("MULTIPLY", lit, 0.58)}).outputs[0], "MULTIPLY")
    return n.finish(rgb("#0b0b0c"), 0.03, IOR=1.55, Emission_Color=glow, Emission_Strength=0.9, mean=rgb("#0b0b0c"))


def tiles_roof(name="tiles"):
    """Черепица."""
    n = Nodes(name)
    p = n("ShaderNodeSeparateXYZ", Vector=n("ShaderNodeNewGeometry").outputs["Position"])
    along, up = n.math("ADD", p.outputs[0], n.math("MULTIPLY", p.outputs[1], 0.0)), n.math("ADD", p.outputs[1], p.outputs[2])
    brick = n("ShaderNodeTexBrick", {"offset": 0.5}, Vector=n("ShaderNodeCombineXYZ", X=along, Y=up).outputs[0], Color1=rgb("#a9603a"), Color2=rgb("#c47c4e"), Mortar=rgb("#5a2f1e"),
              Scale=1.0, Mortar_Size=0.02, Brick_Width=0.24, Row_Height=0.36)
    return n.finish(brick.outputs[0], 0.8, n.math("SUBTRACT", 1.0, brick.outputs[1]), 0.03, mean=rgb("#b56c45"))


def faience(name, colors, scale=1.0, rough=0.25):
    """Изразцы: узор из трёх цветов."""
    n = Nodes(name)
    wall, z = wall_space(n)
    v = n("ShaderNodeVectorMath", {"operation": "SCALE"}, **{"0": wall}, Scale=3.2 * scale).outputs[0]
    p = n("ShaderNodeSeparateXYZ", Vector=v)
    fx, fy = (n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", p.outputs[i]), 0.5)) for i in (0, 1))
    star = n.math("ADD", fx, fy)
    cross = n.math("MINIMUM", fx, fy)
    base = n.mix(n.math("LESS_THAN", star, 0.3), rgb(colors[0]), rgb(colors[1]))
    base = n.mix(n.math("LESS_THAN", star, 0.14), base, rgb(colors[2]))
    base = n.mix(n.math("LESS_THAN", cross, 0.03), base, rgb(colors[2]))
    return n.finish(dirt(n, base, z, 0.25), rough, mean=rgb(colors[0]))


def brickwork(name="brick"):
    n = Nodes(name)
    wall, z = wall_space(n)
    brick = n("ShaderNodeTexBrick", {"offset": 0.5}, Vector=wall, Color1=rgb("#b98a62"), Color2=rgb("#9a6a48"), Mortar=rgb("#8d7f6c"), Scale=1.0, Mortar_Size=0.007, Brick_Width=0.25, Row_Height=0.075)
    return n.finish(dirt(n, brick.outputs[0], z, 0.5), 0.9, n.math("SUBTRACT", 1.0, brick.outputs[1]), 0.006, mean=rgb("#a97a55"))


def turf(name="lawn"):
    n = Nodes(name)
    p = n("ShaderNodeNewGeometry").outputs["Position"]
    k = n.noise(p, 30.0, 5.0, 0.8)
    return n.finish(n.mix(n.ramp(k, 0.3, 0.7), rgb("#343f1e"), rgb("#5a6632")), 0.9, k, 0.04, mean=rgb("#48532a"))


def pond(name="pond"):
    n = Nodes(name)
    p = n("ShaderNodeNewGeometry").outputs["Position"]
    return n.finish(rgb("#1f3f42"), 0.05, n.noise(p, 2.4, 4.0), 0.03, mean=rgb("#1f3f42"), IOR=1.33)


def materials():
    return {
        "tiles": tiles_roof(), "brick": brickwork(), "lawn": turf(), "pond": pond(),
        "tuff_square": tuff("tuff_square", "#dcaa8e", "#c08a72", "#cf9d84", block=(0.9, 0.45), joint=0.005, wear=0.4),
        "tuff_square_rustic": tuff("tuff_square_rustic", "#c9957c", "#a87460", "#b98872", block=(1.2, 0.6), joint=0.014, wear=0.45),
        "tuff_square_dark": tuff("tuff_square_dark", "#a87460", "#8a5c4c", "#96695a", block=(0.9, 0.45), wear=0.5),
        "trim_square": stone("trim_square", "#e0bda4", wear=0.4),
        "ivory": tuff("ivory", "#e6d3ac", "#d2bb91", "#dcc6a0", block=(0.95, 0.45), joint=0.004, wear=0.4),
        "ivory_light": stone("ivory_light", "#ece0c6", wear=0.4), "ivory_dark": stone("ivory_dark", "#a8987a", wear=0.6),
        "ivory_tuff": tuff("ivory_tuff", "#ddd2be", "#c8bba4", "#d2c4ab", block=(0.8, 0.4), joint=0.005, wear=0.5),
        "travertine": tuff("travertine", "#ddceb2", "#cdbc9c", "#d6c5a6", block=(1.1, 0.55), joint=0.004, wear=0.3),
        "travertine_light": stone("travertine_light", "#eadfc8", wear=0.3),
        "terra": tuff("terra", "#c58a68", "#ab7050", "#b67c5c", block=(1.0, 0.5), joint=0.004, wear=0.3),
        "terra_light": stone("terra_light", "#e2bd9c", wear=0.3),
        "stucco": stone("stucco", "#cfc2ac", grain=12, speckle=0.08, wear=0.4),
        "basalt_light": stone("basalt_light", "#b3aea4", wear=0.5), "basalt_dark": stone("basalt_dark", "#55524e", wear=0.6),
        "roof_dark": paint("roof_dark", "#3f4244", 0.5, 0.3, 0.4),
        "door_red": paint("door_red", "#6b2a1e", 0.4, wear=0.3),
        "tile_blue": faience("tile_blue", ("#1f6f9c", "#e2dcc4", "#d8a52c")), "tile_band": faience("tile_band", ("#1b4f8a", "#d8a52c", "#e9e4d2"), 0.8),
        "tile_yellow": faience("tile_yellow", ("#d2a02a", "#1f6f9c", "#efe8d0"), 1.4), "tile_turquoise": faience("tile_turquoise", ("#2b9a9c", "#1f7f92", "#c9dccb"), 1.3),
        "minaret": faience("minaret", ("#b98a62", "#2b8f9c", "#1b4f8a"), 0.9, 0.5),
        "clock": paint("clock", "#173a78", 0.25), "gilt": paint("gilt", "#e3c98a", 0.3, 0.3),
        "spray": paint("spray", "#eef4f6", 0.2),
        "flag_red": paint("flag_red", "#b3101c", 0.8), "flag_blue": paint("flag_blue", "#12308c", 0.8), "flag_orange": paint("flag_orange", "#e08a10", 0.8),
        # туф: розово-лиловый, бурый, охристый, чёрный
        "tuff": tuff("tuff", "#d3a48b", "#b07f69", "#95705f"),
        "tuff_brown": tuff("tuff_brown", "#b58a6e", "#8b654d", "#c8a184"),
        "tuff_ochre": tuff("tuff_ochre", "#cf9f72", "#b07c52", "#93674c"),
        "tuff_black": tuff("tuff_black", "#6d6360", "#4e4745", "#8a6a5e"),
        "rustic": tuff("rustic", "#a58272", "#85655a", "#6f5a55", block=(1.05, 0.52), joint=0.016),
        "trim": stone("trim", "#c9ab98", seams=(1.2, 2.0)),
        "trim_light": stone("trim_light", "#d8c8b4"),
        "trim_dark": stone("trim_dark", "#8f7f76", seams=(1.2, 2.0)),
        "plinth": stone("plinth", "#5b5652", seams=(0.9, 0.6), wear=0.7),
        "basalt": stone("basalt", "#8d8a84", seams=(0.95, 0.48), wear=0.6),
        "asphalt": asphalt(),
        "paving": paving(),
        "roof": roof_tin(),
        "glass": window("glass"),
        "shopglass": shop_glass(),
        "frame": paint("frame", "#5a3d2b", 0.5, wear=0.3),
        "white": paint("white", "#d9d6cf", 0.45, wear=0.4),
        "shopframe": paint("shopframe", "#1d1c1e", 0.35),
        "tin": paint("tin", "#8b8a86", 0.45, 0.4, 0.5),
        "iron": paint("iron", "#17181a", 0.45, 0.3),
        "grille": paint("grille", "#4a4b4d", 0.5),
        "siding": paint("siding", "#cfc6b4", 0.6, wear=0.5),
        "siding2": paint("siding2", "#8fa3a6", 0.6, wear=0.5),
        "terracotta": paint("terracotta", "#a8583a", 0.8),
        "leaf": paint("leaf", "#4d6b2c", 0.6),
        "flower": paint("flower", "#c4243b", 0.6),
        "cloth1": paint("cloth1", "#dfe3e6", 0.9),
        "cloth2": paint("cloth2", "#5b7fa6", 0.9),
        "cloth3": paint("cloth3", "#b9473f", 0.9),
        "cloth4": paint("cloth4", "#d8c69a", 0.9),
        "carglass": window("carglass", "#0d1113", curtain=False),
        "trimblack": paint("trimblack", "#131314", 0.55),
        "tyre": paint("tyre", "#1b1b1c", 0.9),
        "rim": paint("rim", "#a9adb0", 0.3, 0.8),
        "rimface": paint("rimface", "#55595c", 0.35, 0.7),
        "taillight": paint("taillight", "#8e0f12", 0.15),
        "headlight": paint("headlight", "#cfd4d8", 0.1),
        "plate": paint("plate", "#e8e8e4", 0.4),
        "chrome": paint("chrome", "#b9bcbf", 0.2, 0.9),
        "taxi": paint("taxi", "#e8b21c", 0.4),
        "sign_dark": paint("sign_dark", "#22201f", 0.4),
        "sign_white": paint("sign_white", "#e6e4df", 0.4),
        "sign_red": paint("sign_red", "#a51c25", 0.4),
        "sign_green": paint("sign_green", "#1f5a3a", 0.4),
        "sign_blue": paint("sign_blue", "#1c3d78", 0.4),
        "letter_light": paint("letter_light", "#f4ead2", 0.4),
        "sign_brown": paint("sign_brown", "#4a2a1a", 0.4),
        "letter_dark": paint("letter_dark", "#2a2320", 0.4),
        "letter_green": paint("letter_green", "#157a45", 0.4),
        "awning_red": paint("awning_red", "#a3262c", 0.8),
        "awning_green": paint("awning_green", "#2d6044", 0.8),
        "awning_white": paint("awning_white", "#dcd6c8", 0.8),
    }
