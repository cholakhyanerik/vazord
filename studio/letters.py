"""Армянские буквы на вывесках."""

import os

import bpy

FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "armenian.ttf")


def cast_letters(b, thing, mats):
    """Превращает надписи сборщика в сетки и крепит их к дому."""
    made = []
    for text, x, y, z, wide, high, mat in getattr(b, "texts", []):
        curve = bpy.data.curves.new("text", "FONT")
        if any(ord(c) > 0x500 for c in text):  # цифры есть только в обычном шрифте Blender
            curve.font = bpy.data.fonts.load(FONT, check_existing=True)
        curve.body, curve.align_x, curve.align_y = text, "CENTER", "CENTER"
        curve.extrude, curve.resolution_u = 0.02, 2
        letters = bpy.data.objects.new("text", curve)
        bpy.context.scene.collection.objects.link(letters)
        bpy.context.view_layer.update()
        size = min(wide / max(letters.dimensions.x, 0.01), high / max(letters.dimensions.y, 0.01))
        mesh = bpy.data.meshes.new_from_object(letters.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(letters)
        solid = bpy.data.objects.new("letters", mesh)
        mesh.materials.clear()
        mesh.materials.append(mats[mat])
        solid.scale = (size, size, 1)
        solid.rotation_euler[0] = 1.5707963
        solid.location = (x, y - 0.02, z)
        solid.parent = thing
        bpy.context.scene.collection.objects.link(solid)
        made.append(solid)
    return made
