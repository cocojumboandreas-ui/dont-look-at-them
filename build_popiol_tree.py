# -*- coding: utf-8 -*-
"""build_popiol_tree.py — Popiol_DeadTree: martwe spalone drzewo (sygnatura obozu).
Wysoki zwęglony pien (zbiezny, lekko wygiety) + kolczaste gole galezie (bez lisci).
Ustawiane masowo w pierscien = spalony las. Wegiel-czern (Slate). ~10 sred x ~30 wys."""
import sys, math
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib, kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa
from mathutils import Vector


def add_log(bm, p0, p1, r, n=6):
    axis = (p1 - p0); axis.normalize()
    up = Vector((0, 0, 1))
    if abs(axis.z) > 0.9:
        up = Vector((1, 0, 0))
    side = axis.cross(up); side.normalize()
    fwd = axis.cross(side); fwd.normalize()
    r0, r1 = [], []
    for i in range(n):
        a = 2 * math.pi * i / n
        off = side * (math.cos(a) * r) + fwd * (math.sin(a) * r)
        r0.append(bm.verts.new(p0 + off)); r1.append(bm.verts.new(p1 + off))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    bm.faces.new(r0); bm.faces.new(list(reversed(r1)))


reset_scene()
bm = bmesh.new()
# PIEN: 3 segmenty, zbiezny, lekko wygiety
add_log(bm, Vector((0, 0, 0)), Vector((0.4, 0.2, 11)), 1.0, 7)
add_log(bm, Vector((0.4, 0.2, 11)), Vector((0.2, -0.3, 21)), 0.66, 7)
add_log(bm, Vector((0.2, -0.3, 21)), Vector((-0.4, 0.1, 30)), 0.38, 6)
# GALEZIE gole, kolczaste (up-out), rozne wysokosci/katy
branches = [
    ((0.3, 0.1, 15), (4.5, 1.5, 20), 0.28),
    ((0.2, -0.1, 18), (-3.8, 2.0, 23), 0.26),
    ((0.1, -0.2, 21), (2.5, -3.5, 25), 0.24),
    ((-0.1, 0.0, 24), (-2.2, -1.8, 28), 0.2),
    ((0.0, 0.1, 26), (1.8, 2.2, 30), 0.18),
    ((0.1, 0.0, 13), (-3.5, -1.0, 16.5), 0.24),
]
for (a, b, r) in branches:
    mid = Vector(((a[0]+b[0])*0.5, (a[1]+b[1])*0.5, (a[2]+b[2])*0.5 + 0.8))
    add_log(bm, Vector(a), mid, r, 5)
    add_log(bm, mid, Vector(b), r*0.6, 5)   # zalamanie galezi (kolczaste)
bm.normal_update()

mesh = bpy.data.meshes.new("Popiol_DeadTree")
bm.to_mesh(mesh); bm.free()
obj = bpy.data.objects.new("Popiol_DeadTree", mesh)
bpy.context.collection.objects.link(obj)
bevel(obj, width=0.08, segments=1, angle_deg=40)

origin_bottom_center(obj); apply_transforms(obj)
register("Popiol_DeadTree", material="Slate", color_rgb=(38, 35, 34),
         note="Popiol: martwe spalone drzewo, zbiezny pien + gole kolczaste galezie. Masowo = spalony las.")
print("POPIOL_TREE_DONE:", export_fbx(obj, "Popiol_DeadTree"))
