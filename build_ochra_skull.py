# -*- coding: utf-8 -*-
"""
build_ochra_skull.py — Ochra_Skull: uproszczona czaszka na czubek pala palisady.
Puszka mozgowa (elipsoida) + szczeka (box) MINUS dwa oczodoly + nos. Kosc.
"""
import sys
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib, kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa
import bpy


def sphere(name, r, loc, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=r, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    return o


def diff(target, cutter):
    bpy.context.view_layer.objects.active = target
    m = target.modifiers.new("d", 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = cutter
    try:
        m.solver = 'EXACT'
    except Exception:
        pass
    bpy.ops.object.modifier_apply(modifier="d")
    bpy.data.objects.remove(cutter, do_unlink=True)


reset_scene()

# puszka mozgowa (front = -Y)
cran = sphere("Ochra_Skull", 1.3, (0, 0, 1.6), scale=(1.0, 1.05, 1.15))
# szczeka: maly box u dolu z przodu
jaw = box("jaw", (1.6, 1.4, 0.9), (0, -0.3, 0.55))
skull = join([cran, jaw], "Ochra_Skull")

# oczodoly (2) + nos — kula/box odjete z frontu (-Y)
diff(skull, sphere("eyeL", 0.42, (-0.55, -1.15, 1.7)))
diff(skull, sphere("eyeR", 0.42, (0.55, -1.15, 1.7)))
diff(skull, box("nose", (0.34, 0.6, 0.5), (0.0, -1.15, 1.15)))

bevel(skull, width=0.08, segments=1, angle_deg=35.0)
origin_bottom_center(skull)
apply_transforms(skull)

register("Ochra_Skull", material="Plaster", color_rgb=(222, 214, 194),
         note="Ochra: czaszka na czubek pala palisady.")
p = export_fbx(skull, "Ochra_Skull")
print("OCHRA_SKULL_DONE:", p)
