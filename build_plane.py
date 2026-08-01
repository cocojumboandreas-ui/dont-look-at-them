# -*- coding: utf-8 -*-
"""build_plane.py v3 — Plane_Wreck: DUZY, MOCNO ROZWALONY wysokoplat. JEDEN mesh:
- kadlub przod (kokpit+kabina), zmiazdzony nos wbity w piach, poszarpane ZERWANIE za kabina
- SEKCJA OGONOWA odlamana i wygieta ostro w gore+skrecona (wisi na strzepie)
- PRAWE skrzydlo zlamane w polowie (zewnetrzna czesc opada, poszarpana)
- LEWE skrzydlo CALKIEM URWANE, lezy plasko w piachu OBOK (zlamane na 2), modelowane w mesh
- kaptur silnika rozprute + spinner + 3 powyginane lopaty, odsloniete zebra/panele
~28 dl. Nos +Y (mesh local +Z). Detale (cylindry/szyby/opony) + wieksze pole szczatkow w Studio."""
import sys, math
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib, kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa
from mathutils import Vector


def add_log(bm, p0, p1, r, n=8):
    axis = (p1 - p0)
    if axis.length < 1e-5:
        return
    axis = axis.normalized()
    up = Vector((0, 0, 1))
    if abs(axis.z) > 0.9:
        up = Vector((1, 0, 0))
    side = axis.cross(up).normalized()
    fwd = axis.cross(side).normalized()
    a0, a1 = [], []
    for i in range(n):
        a = 2 * math.pi * i / n
        off = side * (math.cos(a) * r) + fwd * (math.sin(a) * r)
        a0.append(bm.verts.new(p0 + off))
        a1.append(bm.verts.new(p1 + off))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a0[i], a0[j], a1[j], a1[i]))
    bm.faces.new(a0)
    bm.faces.new(list(reversed(a1)))


def add_box(bm, sx, sy, sz, cx, cy, cz):
    hx, hy, hz = sx / 2, sy / 2, sz / 2
    v = [bm.verts.new((cx - hx, cy - hy, cz - hz)), bm.verts.new((cx + hx, cy - hy, cz - hz)),
         bm.verts.new((cx + hx, cy + hy, cz - hz)), bm.verts.new((cx - hx, cy + hy, cz - hz)),
         bm.verts.new((cx - hx, cy - hy, cz + hz)), bm.verts.new((cx + hx, cy - hy, cz + hz)),
         bm.verts.new((cx + hx, cy + hy, cz + hz)), bm.verts.new((cx - hx, cy + hy, cz + hz))]
    for f in [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]:
        bm.faces.new([v[i] for i in f])


def add_slab(bm, corners, t, updir=Vector((0, 0, 1))):
    tv = [bm.verts.new(c) for c in corners]
    bv = [bm.verts.new(c - updir * t) for c in corners]
    bm.faces.new(tv)
    bm.faces.new(list(reversed(bv)))
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((tv[i], tv[j], bv[j], bv[i]))


reset_scene()
bm = bmesh.new()

# --- KADLUB PRZOD (wiekszy): loft, zmiazdzony nos, poszarpane zerwanie za kabina ---
RINGS = [
    (-3.2, 4.0, 2.0, 2.4),   # zerwanie (poszarpane)
    (-0.6, 4.1, 2.5, 3.0),   # kabina tyl
    (2.0, 4.1, 2.4, 2.9),    # kabina
    (4.2, 3.9, 2.15, 2.55),  # windshield
    (6.0, 3.5, 1.95, 2.05),  # firewall
    (7.6, 3.2, 1.9, 2.0),    # kaptur
    (8.8, 2.9, 1.7, 1.75),   # przod kaptura
    (9.7, 2.1, 1.0, 1.1),    # zmiazdzony czub w piach
]
N = 12
rings_v = []
for idx, (y, cz, rx, rz) in enumerate(RINGS):
    ring = []
    for i in range(N):
        a = 2 * math.pi * i / N
        rr = 1.0 + (0.2 * math.sin(i * 2.3) + 0.13 * math.cos(i * 1.7) if idx == 0 else 0.0)
        ring.append(bm.verts.new((rx * rr * math.cos(a), y, cz + rz * rr * math.sin(a))))
    rings_v.append(ring)
for s in range(len(rings_v) - 1):
    for i in range(N):
        j = (i + 1) % N
        bm.faces.new((rings_v[s][i], rings_v[s][j], rings_v[s + 1][j], rings_v[s + 1][i]))
bm.faces.new(list(reversed(rings_v[0])))
bm.faces.new(rings_v[-1])

# odsloniete zebra / rozprute panele przy zerwaniu
for k in range(5):
    add_box(bm, 3.8 - k * 0.4, 0.2, 0.6, 0.0, -3.1 + (k % 2) * 0.5, 1.6 + k * 1.1)
add_box(bm, 0.5, 1.4, 2.8, 1.7, -3.4, 3.6)   # rozdarty panel
add_box(bm, 0.4, 1.2, 2.2, -1.4, -3.6, 3.0)  # panel odgiety

# --- KAPTUR SILNIKA rozprute + SPINNER + 3 POWYGINANE LOPATY -----------------
add_log(bm, Vector((0, 9.4, 2.1)), Vector((0, 10.2, 2.1)), 0.7, 10)  # spinner
add_log(bm, Vector((0, 10.2, 2.1)), Vector((0, 10.9, 2.1)), 0.25, 8)
proot = Vector((0, 10.2, 2.1))
for k in range(3):
    a = 2 * math.pi * k / 3 + 0.4
    mid = proot + Vector((math.cos(a) * 2.2, 0.0, math.sin(a) * 2.2))
    tip = proot + Vector((math.cos(a) * 4.3, 0.2, math.sin(a) * 4.3))
    add_log(bm, proot, mid, 0.28, 5)
    add_log(bm, mid, tip + Vector((math.cos(a + 0.6) * 0.6, 0.3, math.sin(a + 0.6) * 0.6)), 0.2, 5)

# --- PRAWE SKRZYDLO: zlamane w polowie (wewn. plaskie + zewn. opada, poszarpane) ---
add_slab(bm, [Vector((2.0, 4.6, 5.2)), Vector((2.0, -0.6, 5.2)),
              Vector((7.5, 0.0, 5.4)), Vector((7.5, 4.2, 5.4))], 0.6)  # wewnetrzna czesc
add_slab(bm, [Vector((7.5, 4.2, 5.3)), Vector((7.5, 0.0, 5.3)),
              Vector((12.5, 1.2, 2.6)), Vector((13.0, 4.0, 2.8))], 0.55)  # zewnetrzna OPADA (zlamana)
for k in range(3):
    add_box(bm, 0.8, 0.7, 0.6, 7.5, 1.0 + k * 1.1, 5.2 - k * 0.1)  # poszarpanie w zlamaniu

# --- LEWE SKRZYDLO CALKIEM URWANE — lezy plasko w piachu OBOK (z~0.4), zlamane 2 ---
add_slab(bm, [Vector((-6.0, 5.0, 0.6)), Vector((-6.0, 0.5, 0.5)),
              Vector((-13.5, 2.0, 0.5)), Vector((-14.0, 5.6, 0.6))], 0.5)  # glowna czesc lezy
add_slab(bm, [Vector((-13.5, 2.0, 0.5)), Vector((-13.5, 5.6, 0.55)),
              Vector((-17.0, 5.0, 0.4)), Vector((-16.5, 2.6, 0.4))], 0.45)  # odlamana koncowka obok
add_box(bm, 1.0, 3.0, 0.5, -6.2, 2.6, 0.6)  # poszarpany korzen urwanego skrzydla

# --- SEKCJA OGONOWA: odlamana, wygieta OSTRO w gore + skrecona (wisi na strzepie) --
tb0 = Vector((0.4, -3.0, 3.6))
tb1 = Vector((2.6, -8.5, 7.5))   # mocno w gore i w bok
tb2 = Vector((3.4, -12.5, 9.5))
add_log(bm, tb0, tb1, 1.0, 8)
add_log(bm, tb1, tb2, 0.8, 8)
tail = tb2
add_box(bm, 0.5, 2.4, 3.6, tail.x, tail.y - 0.4, tail.z + 1.8)  # fin+rudder (skrecony)
add_slab(bm, [Vector((tail.x - 4.0, tail.y + 0.6, tail.z + 0.4)), Vector((tail.x + 4.0, tail.y + 0.1, tail.z + 0.1)),
              Vector((tail.x + 3.8, tail.y - 1.3, tail.z + 0.0)), Vector((tail.x - 3.8, tail.y - 0.9, tail.z + 0.3))], 0.35)

# --- ZASTRZALY (do prawego skrzydla) + POLAMANE PODWOZIE ---------------------
add_log(bm, Vector((2.0, 2.0, 4.9)), Vector((1.2, 2.0, 1.8)), 0.2, 6)
add_log(bm, Vector((-1.4, 2.6, 1.4)), Vector((-3.6, 2.6, -0.8)), 0.32, 6)  # noga L wygieta w piach
add_log(bm, Vector((1.4, 2.4, 1.4)), Vector((2.4, 3.0, 0.6)), 0.3, 6)      # noga R zlamana

bm.normal_update()
mesh = bpy.data.meshes.new("Plane_Wreck")
bm.to_mesh(mesh)
bm.free()
obj = bpy.data.objects.new("Plane_Wreck", mesh)
bpy.context.collection.objects.link(obj)
bevel(obj, width=0.09, segments=1, angle_deg=44)
origin_bottom_center(obj)
apply_transforms(obj)
register("Plane_Wreck", material="Metal", color_rgb=(150, 148, 140),
         note="Rozwalony wysokoplat v3 (wiekszy, obie skrzydla zlamane, lewe urwane obok, ogon odlamany). Nos +Y.")
print("PLANE_DONE:", export_fbx(obj, "Plane_Wreck"))
