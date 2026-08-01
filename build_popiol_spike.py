# -*- coding: utf-8 -*-
"""build_popiol_spike.py — Popiol_Spike: zwęglone ostrza-pale (palisada).
Grupka zaostrzonych zwęglonych koli (jak spalone szpikulce z referki). ~4 sred x ~11 wys.
Ustawiane w pierscien = palisada. Wegiel-czern (Slate)."""
import sys, math
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib, kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa

reset_scene()
bm = bmesh.new()
def spike(cx, cy, rb, ztop, tipx, tipy, n=6):
    ring = [bm.verts.new((cx+rb*math.cos(2*math.pi*i/n), cy+rb*math.sin(2*math.pi*i/n), 0.0)) for i in range(n)]
    ap = bm.verts.new((tipx, tipy, ztop))
    for i in range(n):
        j = (i+1) % n; bm.faces.new((ring[i], ring[j], ap))
    bm.faces.new(list(reversed(ring)))

spike(0.0, 0.0, 1.0, 11.0, 0.5, 0.2)
spike(1.9, 0.7, 0.6, 6.8, 2.3, 1.0)
spike(-1.6, 0.9, 0.55, 5.6, -1.9, 1.2)
spike(0.6, -1.7, 0.5, 4.6, 0.9, -2.1)
bm.normal_update()
mesh = bpy.data.meshes.new("Popiol_Spike"); bm.to_mesh(mesh); bm.free()
obj = bpy.data.objects.new("Popiol_Spike", mesh); bpy.context.collection.objects.link(obj)
bevel(obj, width=0.05, segments=1, angle_deg=44)
origin_bottom_center(obj); apply_transforms(obj)
register("Popiol_Spike", material="Slate", color_rgb=(40, 37, 35),
         note="Popiol: grupka zwęglonych ostrzy-koli; ustawiana w pierscien = palisada.")
print("POPIOL_SPIKE_DONE:", export_fbx(obj, "Popiol_Spike"))
