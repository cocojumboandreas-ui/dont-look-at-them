# -*- coding: utf-8 -*-
"""build_sol_fence.py — Sol_Fence: segment krystalicznej palisady solnej.
Niski mur z solnej skorupy + rzad ostrych kolcow-krysztalow. Ustawiany w pierscien
= plot dookola obozu (kontrast do drewnianej palisady+czaszek Ochry). ~10 dl x ~6 wys."""
import sys, math
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib, kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa


def add_crystal(bm, cx, cy, br, tr, sh, th, ns, rot, z0):
    rb, rt = [], []
    for i in range(ns):
        a = rot + 2.0*math.pi*i/ns
        rb.append(bm.verts.new((cx+br*math.cos(a), cy+br*math.sin(a), z0)))
    for i in range(ns):
        a = rot + 2.0*math.pi*i/ns
        rt.append(bm.verts.new((cx+tr*math.cos(a), cy+tr*math.sin(a), z0+sh)))
    ap = bm.verts.new((cx, cy, z0+sh+th))
    for i in range(ns):
        j = (i+1) % ns
        bm.faces.new((rb[i], rb[j], rt[j], rt[i]))
        bm.faces.new((rt[i], rt[j], ap))


reset_scene()
parts = []
parts.append(box("wall", size=(10.0, 1.8, 3.2), loc=(0.0, 0.0, 1.6)))
bm = bmesh.new()
for k in range(4):
    x = -3.45 + k*2.3
    tall = 2.0 + (k % 2) * 0.9
    add_crystal(bm, x, 0.0, 0.55, 0.32, tall, 1.5, 5, k*0.5, 3.2)
bm.normal_update()
smesh = bpy.data.meshes.new("fence_spikes"); bm.to_mesh(smesh); bm.free()
sp = bpy.data.objects.new("fence_spikes", smesh)
bpy.context.collection.objects.link(sp)
parts.append(sp)

fence = join(parts, "Sol_Fence")
origin_bottom_center(fence); apply_transforms(fence)
register("Sol_Fence", material="Glacier", color_rgb=(228, 231, 228),
         note="Sol: segment palisady — niski solny mur + kolce-krysztaly. Ustawiany w pierscien.")
print("SOL_FENCE_DONE:", export_fbx(fence, "Sol_Fence"))
