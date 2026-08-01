# -*- coding: utf-8 -*-
"""build_sol_hut.py — Sol_Hut: fasetowana solna kopula-chata z wejsciem.
KANCIASTA (osemkowe fasety), przeciwienstwo oblej kopuly-ula Ochry. Wejscie od -Y.
~14 szer x ~9.5 wys. Duplikowana + skalowana = osada."""
import sys, math
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib, kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa

reset_scene()
n = 8
rings = [(0.0, 7.0), (3.5, 6.0), (6.6, 4.2)]  # (z, promien)
apexZ = 9.4
base = -math.pi/2 - math.pi/n   # segment i=0 wysrodkowany na -Y (front/wejscie)
front = 0

bm = bmesh.new()
ringv = []
for (z, r) in rings:
    vs = []
    for i in range(n):
        a = base + 2.0*math.pi*i/n
        vs.append(bm.verts.new((r*math.cos(a), r*math.sin(a), z)))
    ringv.append(vs)
apex = bm.verts.new((0.0, 0.0, apexZ))

for b in range(len(rings)-1):
    for i in range(n):
        j = (i+1) % n
        if b <= 1 and i == front:   # otwor: pomin front dolnego i sredniego pasa
            continue
        bm.faces.new((ringv[b][i], ringv[b][j], ringv[b+1][j], ringv[b+1][i]))
top = ringv[-1]
for i in range(n):
    j = (i+1) % n
    bm.faces.new((top[i], top[j], apex))   # nadproze nad wejsciem zamyka gore
bm.normal_update()

mesh = bpy.data.meshes.new("Sol_Hut")
bm.to_mesh(mesh); bm.free()
obj = bpy.data.objects.new("Sol_Hut", mesh)
bpy.context.collection.objects.link(obj)
origin_bottom_center(obj); apply_transforms(obj)
register("Sol_Hut", material="Glacier", color_rgb=(232, 234, 230),
         note="Sol: fasetowana solna kopula-chata (osemkowa) z lukowym wejsciem -Y. Kanciasta, nie obla.")
print("SOL_HUT_DONE:", export_fbx(obj, "Sol_Hut"))
