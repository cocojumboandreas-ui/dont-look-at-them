# -*- coding: utf-8 -*-
"""
build_ochra_altar.py — Ochra_Altar: kamienny oltarz ofiarny. Schodkowy blok +
plyta wierzchnia z plytka misa. Stawiany przed idolem. Kamien (Slate), ciemniejszy
niz glina obozu -> kontrast ceremonialny.
"""
import sys
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib, kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa
import bpy

reset_scene()

s1 = box("s1", (16.0, 11.0, 3.0), (0, 0, 1.5))
s2 = box("s2", (13.0, 8.5, 3.0), (0, 0, 4.5))
top = box("top", (14.0, 9.5, 2.2), (0, 0, 7.1))
altar = join([s1, s2, top], "Ochra_Altar")

# plytka misa w plycie wierzchniej (boolean cylinder)
bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=3.4, depth=3.0, location=(0, 0, 8.6))
bowl = bpy.context.active_object; bowl.name = "bowl_cut"
bpy.context.view_layer.objects.active = altar
m = altar.modifiers.new("bowl", 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = bowl
try:
    m.solver = 'EXACT'
except Exception:
    pass
bpy.ops.object.modifier_apply(modifier="bowl")
bpy.data.objects.remove(bowl, do_unlink=True)

bevel(altar, width=0.25, segments=1, angle_deg=35.0)
origin_bottom_center(altar)
apply_transforms(altar)

register("Ochra_Altar", material="Slate", color_rgb=(120, 112, 104),
         note="Ochra: kamienny oltarz ofiarny z misa; przed idolem.")
p = export_fbx(altar, "Ochra_Altar")
print("OCHRA_ALTAR_DONE:", p)
