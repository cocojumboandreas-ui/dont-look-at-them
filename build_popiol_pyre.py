# -*- coding: utf-8 -*-
"""build_popiol_pyre.py — Popiol_Pyre: centralny stos pogrzebowy (hero).
Stozkowy stos zwęglonych bali (teepee) + poprzeczne wiazania + MISA OGNIA na szczycie.
Zwęglone czarne drewno (Slate, wegiel). Ogien dokladany silnikiem przy montazu.
~11 sred x ~24 wys."""
import sys, math
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib, kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa
from mathutils import Vector


def add_log(bm, p0, p1, r, n=6):
    axis = (p1 - p0)
    axis.normalize()
    up = Vector((0, 0, 1))
    if abs(axis.z) > 0.9:
        up = Vector((1, 0, 0))
    side = axis.cross(up); side.normalize()
    fwd = axis.cross(side); fwd.normalize()
    r0, r1 = [], []
    for i in range(n):
        a = 2 * math.pi * i / n
        off = side * (math.cos(a) * r) + fwd * (math.sin(a) * r)
        r0.append(bm.verts.new(p0 + off))
        r1.append(bm.verts.new(p1 + off))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    bm.faces.new(r0)
    bm.faces.new(list(reversed(r1)))


reset_scene()
bm = bmesh.new()
N = 10
for i in range(N):
    th = 2 * math.pi * i / N
    p0 = Vector((5.0 * math.cos(th), 5.0 * math.sin(th), 0.0))
    p1 = Vector((1.7 * math.cos(th + 0.18), 1.7 * math.sin(th + 0.18), 18.5))
    add_log(bm, p0, p1, 0.72)
# poprzeczne bale (wiazania)
add_log(bm, Vector((-4.5, -0.5, 9.5)), Vector((4.5, 0.5, 10.2)), 0.5)
add_log(bm, Vector((0.5, -4.5, 6.8)), Vector((-0.5, 4.5, 7.4)), 0.5)
add_log(bm, Vector((-3.6, 2.2, 13.5)), Vector((3.6, -2.2, 14.0)), 0.45)

# MISA OGNIA na szczycie: czara flarowana (r1.8@z18.5 -> r3.8@z23), otwarta
mrings = [(18.5, 1.8), (20.0, 2.6), (21.5, 3.3), (23.0, 3.8)]
ringv = []
for (z, r) in mrings:
    ringv.append([bm.verts.new((r * math.cos(2 * math.pi * i / 12), r * math.sin(2 * math.pi * i / 12), z)) for i in range(12)])
for k in range(len(ringv) - 1):
    cur, nxt = ringv[k], ringv[k + 1]
    for i in range(12):
        j = (i + 1) % 12
        bm.faces.new((cur[i], cur[j], nxt[j], nxt[i]))
bm.faces.new(list(reversed(ringv[0])))  # dno misy
bm.normal_update()

mesh = bpy.data.meshes.new("Popiol_Pyre")
bm.to_mesh(mesh); bm.free()
obj = bpy.data.objects.new("Popiol_Pyre", mesh)
bpy.context.collection.objects.link(obj)
bevel(obj, width=0.14, segments=1, angle_deg=40)   # lekko obly, zwęglony mid-poly

origin_bottom_center(obj); apply_transforms(obj)
register("Popiol_Pyre", material="Slate", color_rgb=(46, 42, 40),
         note="Popiol: hero stos pogrzebowy — zwęglone bale + misa ognia. Ogien silnikiem (Fire+Light) na szczycie.")
print("POPIOL_PYRE_DONE:", export_fbx(obj, "Popiol_Pyre"))
