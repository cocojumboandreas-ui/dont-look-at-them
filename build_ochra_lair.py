# -*- coding: utf-8 -*-
"""
build_ochra_lair.py — Ochra_Lair_Entrance: brama legowiska. v3: otwor lukowy
schodzi DO SAMEJ ZIEMI (zero progu) — battered flare tylko po BOKACH otworu, nie
w przejsciu. Wchodzisz wprost, a schody zaraz za progiem. Front = -Y. Study 1:1.
"""
import sys, math
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib, kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa
import bpy

W, D, H = 26.0, 8.0, 24.0
OPEN_W = 12.0
ARCH_R = OPEN_W / 2.0            # 6
OPEN_STRAIGHT = 12.0            # prosta czesc; luk siada na niej (otwor ~0..18)
straight_top = OPEN_STRAIGHT
WALL_W = (W - OPEN_W) / 2.0     # 7
wall_cx = OPEN_W / 2.0 + WALL_W / 2.0   # 9.5

reset_scene()

# czysta fasada
facade = box("Ochra_Lair_Entrance", (W, D, H), (0, 0, H / 2.0))

# cutter przejscia: prostokat OD PONIZEJ ZIEMI (z=-2) + luk -> otwor siega podlogi
cut_box = box("cb", (OPEN_W, D + 4, OPEN_STRAIGHT + 4), (0, 0, (OPEN_STRAIGHT + 4) / 2.0 - 2.0))
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=ARCH_R, depth=D + 4, location=(0, 0, straight_top))
cyl = bpy.context.active_object; cyl.name = "ca"
cyl.rotation_euler = (math.radians(90), 0, 0)
bpy.ops.object.transform_apply(rotation=True)
bpy.context.view_layer.objects.active = cut_box
mu = cut_box.modifiers.new("u", 'BOOLEAN'); mu.operation = 'UNION'; mu.object = cyl
try:
    mu.solver = 'EXACT'
except Exception:
    pass
bpy.ops.object.modifier_apply(modifier="u")
bpy.data.objects.remove(cyl, do_unlink=True)
bpy.context.view_layer.objects.active = facade
md = facade.modifiers.new("door", 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = cut_box
try:
    md.solver = 'EXACT'
except Exception:
    pass
bpy.ops.object.modifier_apply(modifier="door")
bpy.data.objects.remove(cut_box, do_unlink=True)

# battered flare TYLKO po bokach otworu (przy filarach) + garb na gorze
flL = box("flL", (WALL_W + 2.0, D + 2.0, 6.0), (-wall_cx, 0, 3.0))
flR = box("flR", (WALL_W + 2.0, D + 2.0, 6.0), (wall_cx, 0, 3.0))
crest = box("crest", (W - 6.0, D - 2.0, 4.0), (0, 0, H + 1.5))
shell = join([facade, flL, flR, crest], "Ochra_Lair_Entrance")

bevel(shell, width=0.6, segments=2, angle_deg=40.0)
origin_bottom_center(shell)
apply_transforms(shell)

register("Ochra_Lair_Entrance", material="Sandstone", color_rgb=(200, 140, 70),
         note="Ochra brama v3: otwor do ziemi (zero progu), flare tylko po bokach.")
p = export_fbx(shell, "Ochra_Lair_Entrance")
print("OCHRA_LAIR_DONE:", p)
