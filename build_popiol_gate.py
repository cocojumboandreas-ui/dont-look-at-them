# -*- coding: utf-8 -*-
"""build_popiol_gate.py — Popiol_Gate: brama ze zwęglonych bali.
Dwa slupy-wiazki zwęglonych bali + poprzeczny nadprozny bal + rzad ostrych koli na gorze
+ zwisajace czaszki-maski. Przejscie ~16. ~30 szer x ~22 wys. Wegiel-czern (Slate)."""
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
        off = side*(math.cos(a)*r) + fwd*(math.sin(a)*r)
        r0.append(bm.verts.new(p0+off)); r1.append(bm.verts.new(p1+off))
    for i in range(n):
        j = (i+1) % n; bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    bm.faces.new(r0); bm.faces.new(list(reversed(r1)))


reset_scene()
parts = []
parts.append(box("base", size=(34.0, 8.0, 1.6), loc=(0.0, 0.0, 0.8)))
# SLUPY: wiazki po 3 zwęglone bale, po bokach (wewn. sciana ~x=+-8)
bm = bmesh.new()
for sx in (-1, 1):
    for d in (-1, 0, 1):
        x = sx*11 + d*1.6
        add_log(bm, Vector((x, d*1.2, 0.0)), Vector((x + sx*0.6, d*1.2, 17.5)), 1.15, 6)
# NADPROZE: gruby poprzeczny bal
add_log(bm, Vector((-13.5, 0.0, 18.5)), Vector((13.5, 0.0, 19.2)), 1.6, 7)
# ostre kole na nadprozu
for k in range(9):
    x = -12 + k*3.0
    ring = [bm.verts.new((x+0.7*math.cos(2*math.pi*i/5), 0.7*math.sin(2*math.pi*i/5), 20.0)) for i in range(5)]
    ap = bm.verts.new((x, 0.0, 20.0 + 3.0 + (1.5 if k % 2 else 0.0)))
    for i in range(5):
        j = (i+1) % 5; bm.faces.new((ring[i], ring[j], ap))
    bm.faces.new(list(reversed(ring)))
bm.normal_update()
gm = bpy.data.meshes.new("gate_logs"); bm.to_mesh(gm); bm.free()
gl = bpy.data.objects.new("gate_logs", gm); bpy.context.collection.objects.link(gl)
parts.append(gl)
# zwisajace czaszki-maski na nadprozu
for x in (-6, 0, 6):
    parts.append(box("skull_%d" % x, size=(1.6, 1.4, 2.0), loc=(x, -0.6, 16.2)))

gate = join(parts, "Popiol_Gate")
bevel(gate, width=0.1, segments=1, angle_deg=42)
origin_bottom_center(gate); apply_transforms(gate)
register("Popiol_Gate", material="Slate", color_rgb=(44, 40, 38),
         note="Popiol: brama ze zwęglonych bali + nadproze + kole + czaszki. Przejscie ~16. Insert PCD.")
print("POPIOL_GATE_DONE:", export_fbx(gate, "Popiol_Gate"))
