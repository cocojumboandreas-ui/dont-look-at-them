# -*- coding: utf-8 -*-
"""
build_ochra_pot.py — Ochra_Pot: maly gliniany dzban. Duplikowany masowo w Studio
(dziesiatki wokol dolu z pigmentem i miedzy chatami -> "zycie obozu").
Body (elipsoida) + szyjka (cylinder). Terakota do manifestu.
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

# body: elipsoida (brzuch dzbana)
bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=1.5, location=(0, 0, 1.6))
body = bpy.context.active_object
body.name = "Ochra_Pot"
body.scale = (1.0, 1.0, 1.15)
bpy.ops.object.transform_apply(scale=True)

# szyjka: krotki cylinder u gory
bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.78, depth=1.0, location=(0, 0, 3.1))
neck = bpy.context.active_object
neck.name = "pot_neck"

pot = join([body, neck], "Ochra_Pot")
bevel(pot, width=0.12, segments=1, angle_deg=35.0)
origin_bottom_center(pot)
apply_transforms(pot)

register("Ochra_Pot", material="Sandstone", color_rgb=(178, 104, 54),
         note="Ochra: maly gliniany dzban terakota; duplikowany masowo.")
p = export_fbx(pot, "Ochra_Pot")
print("OCHRA_POT_DONE:", p)
