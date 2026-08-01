# -*- coding: utf-8 -*-
"""build_sol_tent.py — Sol_Tent: centralny fasetowany bialy namiot (hero z obrazu #3).
Plisowany tepee: naprzemienne zebra (Ro) i doliny (Ri) w podstawie -> pionowe fasety
jak zaostrzone plotno. Trojkatne wejscie od frontu (-Y). ~17 szer x ~16 wys."""
import sys, math
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib, kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa

reset_scene()
twon = 12          # 6 zeber + 6 dolin
Ro, Ri = 8.5, 6.0  # promien zebra / doliny
H = 16.0
bm = bmesh.new()

verts = {}
for i in range(twon):
    if i == 0:
        continue  # front-srodek pominiety -> tam bedzie wejscie
    a = -math.pi / 2.0 + 2.0 * math.pi * i / twon
    r = Ri if (i % 2 == 0) else Ro
    verts[i] = bm.verts.new((r * math.cos(a), r * math.sin(a), 0.0))
apex = bm.verts.new((0.0, 0.0, H))
doorApex = bm.verts.new((0.0, -Ri, H * 0.42))

# plaszcz: trojkaty miedzy kolejnymi istniejacymi wierzcholkami
for i in range(1, twon - 1):
    bm.faces.new((verts[i], verts[i + 1], apex))
# front: dwie flapy do doorApex -> pod spodem otwarty trojkat = wejscie
bm.faces.new((verts[twon - 1], doorApex, apex))
bm.faces.new((doorApex, verts[1], apex))
bm.normal_update()

mesh = bpy.data.meshes.new("Sol_Tent")
bm.to_mesh(mesh); bm.free()
obj = bpy.data.objects.new("Sol_Tent", mesh)
bpy.context.collection.objects.link(obj)
origin_bottom_center(obj); apply_transforms(obj)
register("Sol_Tent", material="Glacier", color_rgb=(240, 241, 235),
         note="Sol: plisowany fasetowany namiot-tepee z trojkatnym wejsciem (-Y). Hero centrum obozu.")
print("SOL_TENT_DONE:", export_fbx(obj, "Sol_Tent"))
