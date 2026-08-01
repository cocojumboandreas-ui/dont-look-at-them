# -*- coding: utf-8 -*-
"""build_mech_rootarch.py — Mech_RootArch: hero — niski szeroki LUK ZE SPLECIONYCH KORZENI
nad ciemnym wejsciem do tunelu. Omszaly, poplatany, przy ziemi. ~22 szer x ~13 wys.
Korzenie = lancuchy add_log (organiczne), bevel wygladza. Material Wood, kolor omszaly."""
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
    if axis.length < 1e-5:
        return
    axis.normalize()
    up = Vector((0, 0, 1))
    if abs(axis.z) > 0.9:
        up = Vector((1, 0, 0))
    side = axis.cross(up); side.normalize()
    fwd = axis.cross(side); fwd.normalize()
    r0v, r1v = [], []
    for i in range(n):
        a = 2 * math.pi * i / n
        off = side * (math.cos(a) * r) + fwd * (math.sin(a) * r)
        r0v.append(bm.verts.new(p0 + off)); r1v.append(bm.verts.new(p1 + off))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((r0v[i], r0v[j], r1v[j], r1v[i]))
    bm.faces.new(r0v); bm.faces.new(list(reversed(r1v)))


def root_chain(bm, pts, r):
    for i in range(len(pts) - 1):
        add_log(bm, Vector(pts[i]), Vector(pts[i + 1]), r, 6)


reset_scene()
bm = bmesh.new()

# 3 splecione luki (offset w Y i lekka falistosc), kazdy z ziemi po obu bokach nad wierzch
for b, (yoff, rad, wob) in enumerate([(-2.2, 1.5, 0.0), (0.0, 1.7, 0.6), (2.2, 1.4, -0.5)]):
    pts = []
    steps = 12
    for s in range(steps + 1):
        t = math.pi * s / steps                       # pi..0 -> lewa..prawa
        x = 10.0 * math.cos(t)
        z = 12.5 * math.sin(t)
        # falistosc korzenia
        x += wob * math.sin(t * 3.0)
        z += wob * 0.6 * math.cos(t * 4.0)
        pts.append((x, yoff + 0.8 * math.sin(t * 2.0), max(0.0, z)))
    root_chain(bm, pts, rad)

# grube podstawy korzeni (rozlazle przy ziemi)
for sx in (-1, 1):
    root_chain(bm, [(sx*10, -2.5, 0.0), (sx*12.5, -3.5, 0.0)], 1.8)
    root_chain(bm, [(sx*10, 2.5, 0.0), (sx*13.0, 3.8, 0.0)], 1.6)
    root_chain(bm, [(sx*9.5, 0.0, 0.0), (sx*11.5, 0.0, 3.0)], 1.4)

# zwisajace pnacza/korzenie z gory luku
for (x, y) in [(-3.5, 0.0), (0.0, 1.0), (2.8, -1.0), (-1.2, 2.0)]:
    root_chain(bm, [(x, y, 11.5), (x + 0.4, y, 8.5), (x - 0.3, y, 6.0)], 0.35)

bm.normal_update()
mesh = bpy.data.meshes.new("Mech_RootArch")
bm.to_mesh(mesh); bm.free()
obj = bpy.data.objects.new("Mech_RootArch", mesh)
bpy.context.collection.objects.link(obj)
bevel(obj, width=0.15, segments=2, angle_deg=50)   # organiczne, oble

origin_bottom_center(obj); apply_transforms(obj)
register("Mech_RootArch", material="Wood", color_rgb=(66, 68, 44),
         note="Mech: hero niski luk splecionych omszalych korzeni nad tunelem. Insert PCD; ciemny 'tunel' pod nim przy montazu.")
print("MECH_ROOTARCH_DONE:", export_fbx(obj, "Mech_RootArch"))
