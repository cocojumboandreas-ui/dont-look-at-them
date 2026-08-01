# -*- coding: utf-8 -*-
"""
build_ochra_pigment.py — Ochra dol z pigmentem: rim (gliniany pierscien) + pool
(plaski dysk pomaranczowego pigmentu). Centralny obiekt obozu Ochry (referka 1).

Dwa MeshParty (1 mesh = 1 kolor): rim = Sandstone ochra, pool = Sand pomaranczowy.
Rim = cylinder outer minus inner (boolean) -> pierscien. Pool siada w srodku.
"""
import sys
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib, kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa
import bpy

RO, RI, HR = 9.0, 7.0, 3.0     # rim: promien zewn/wewn, wysokosc
POOL_H = 0.8                    # grubosc dysku pigmentu

reset_scene()

# --- rim: pierscien gliniany (cylinder - cylinder) ------------------------
bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=RO, depth=HR, location=(0, 0, HR / 2.0))
rim = bpy.context.active_object
rim.name = "Ochra_Pigment_Pit"
bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=RI, depth=HR + 2.0, location=(0, 0, HR / 2.0))
cut = bpy.context.active_object
cut.name = "rim_cut"
bpy.context.view_layer.objects.active = rim
mod = rim.modifiers.new("ring", 'BOOLEAN')
mod.operation = 'DIFFERENCE'
mod.object = cut
try:
    mod.solver = 'EXACT'
except Exception:
    pass
bpy.ops.object.modifier_apply(modifier="ring")
bpy.data.objects.remove(cut, do_unlink=True)
bevel(rim, width=0.4, segments=2, angle_deg=35.0)
origin_bottom_center(rim)
apply_transforms(rim)

# --- pool: plaski dysk pigmentu w srodku ----------------------------------
bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=RI - 0.4, depth=POOL_H, location=(0, 0, POOL_H / 2.0))
pool = bpy.context.active_object
pool.name = "Ochra_Pigment_Pool"
bevel(pool, width=0.2, segments=1, angle_deg=35.0)
origin_bottom_center(pool)
apply_transforms(pool)

register("Ochra_Pigment_Pit", material="Sandstone", color_rgb=(200, 140, 70),
         note="Ochra: gliniany rim dolu z pigmentem.")
register("Ochra_Pigment_Pool", material="Sand", color_rgb=(232, 104, 36),
         note="Ochra: powierzchnia pomaranczowego pigmentu; siada w srodku rim.")

pr = export_fbx(rim, "Ochra_Pigment_Pit")
pp = export_fbx(pool, "Ochra_Pigment_Pool")
print("OCHRA_PIGMENT_DONE:", pr, "|", pp)
