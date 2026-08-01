# -*- coding: utf-8 -*-
"""build_heli.py v3 — Heli_Body: CYWILNY HELIKOPTER BADAWCZY (ekspedycja naukowcow),
NIE wojskowy. JEDEN zgrany mesh: bulwiasty cywilny kokpit + roomy kabina + zwezajaca sie
belka ogonowa + poklad turbiny + owiewka masztu + 3-lopatowy wirnik + fin + wirnik ogonowy
+ plozy. BEZ wysiegnikow/uzbrojenia. Kolor bialy (livery pomaranczowa + szyby + drzwi +
sensor Partami w Studio). Nos +Y. ~18 dl x ~28 rozpietosc lopat."""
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

# --- KADLUB cywilny: bulwiasty kokpit -> roomy kabina -> zwezajaca sie belka --
RINGS = [
    (-14.0, 8.5, 0.4, 0.5),   # koniuszek belki
    (-11.0, 8.4, 0.6, 0.78),
    (-8.5, 8.1, 0.95, 1.15),
    (-6.0, 7.6, 1.45, 1.75),  # nasada belki
    (-4.0, 7.0, 2.7, 3.0),    # tyl kabiny
    (-1.5, 6.7, 3.35, 3.65),
    (1.0, 6.6, 3.55, 3.85),   # kabina (roomy, badacze)
    (3.5, 6.6, 3.35, 3.6),
    (5.5, 6.3, 2.95, 3.1),    # kokpit
    (7.0, 5.3, 2.45, 2.55),   # nasada szyby
    (8.3, 4.0, 1.75, 1.85),   # bulwiasty nos (duza szyba)
    (9.2, 3.1, 0.9, 1.0),     # koniuszek nosa
]
N = 14
rings_v = []
for (y, cz, rx, rz) in RINGS:
    rings_v.append([bm.verts.new((rx * math.cos(2 * math.pi * i / N), y, cz + rz * math.sin(2 * math.pi * i / N)))
                    for i in range(N)])
for s in range(len(rings_v) - 1):
    for i in range(N):
        j = (i + 1) % N
        bm.faces.new((rings_v[s][i], rings_v[s][j], rings_v[s + 1][j], rings_v[s + 1][i]))
bm.faces.new(list(reversed(rings_v[0])))
bm.faces.new(rings_v[-1])

# --- POKLAD TURBINY (gladki hump na dachu) + owiewka masztu -------------------
add_box(bm, 3.0, 4.6, 1.6, 0.0, -2.6, 8.7)     # obudowa turbiny
add_box(bm, 2.6, 3.2, 1.5, 0.0, 0.8, 9.0)      # owiewka masztu (doghouse)
add_box(bm, 1.6, 1.0, 0.9, 0.0, -0.4, 9.2)     # wlot
add_log(bm, Vector((0, -4.6, 8.9)), Vector((0.8, -6.2, 8.5)), 0.4, 7)  # wydech

# --- WIRNIK GLOWNY (3-lopatowy, cywilny) -------------------------------------
add_log(bm, Vector((0, 0.8, 9.6)), Vector((0, 0.8, 11.9)), 0.4, 8)   # maszt
add_log(bm, Vector((0, 0.8, 11.7)), Vector((0, 0.8, 12.3)), 1.1, 12)  # piasta
for k in range(3):
    a = 2 * math.pi * k / 3 + 0.2
    root = Vector((math.cos(a) * 1.2, math.sin(a) * 1.2 + 0.8, 12.1))
    tip = Vector((math.cos(a) * 13.5, math.sin(a) * 13.5 + 0.8, 11.7))  # lekki droop
    add_slab(bm, [root + Vector((math.cos(a + 1.57) * 0.7, math.sin(a + 1.57) * 0.7, 0)),
                  root - Vector((math.cos(a + 1.57) * 0.7, math.sin(a + 1.57) * 0.7, 0)),
                  tip - Vector((math.cos(a + 1.57) * 0.6, math.sin(a + 1.57) * 0.6, 0)),
                  tip + Vector((math.cos(a + 1.57) * 0.6, math.sin(a + 1.57) * 0.6, 0))], 0.16)

# --- BELKA: fin + statecznik + wirnik ogonowy --------------------------------
add_slab(bm, [Vector((-0.45, -11.6, 8.8)), Vector((0.45, -11.6, 8.8)),
              Vector((0.45, -13.8, 11.8)), Vector((-0.45, -13.8, 11.8))], 0.5)  # swept fin
add_box(bm, 0.5, 2.4, 3.0, 0.0, -12.4, 9.6)     # fin baza
add_box(bm, 6.0, 1.5, 0.4, 0.0, -10.6, 8.4)     # statecznik poziomy
add_box(bm, 0.2, 3.0, 0.5, -1.6, -12.9, 9.4)    # wirnik ogonowy lopaty
add_box(bm, 0.2, 0.5, 3.0, -1.6, -12.9, 9.4)
add_log(bm, Vector((-1.3, -12.9, 9.4)), Vector((-1.85, -12.9, 9.4)), 0.5, 8)

# --- PLOZY (cywilne, proste rury + poprzeczki) -------------------------------
for sx in (-3.2, 3.2):
    add_log(bm, Vector((sx, -5.5, 0.6)), Vector((sx, 6.2, 0.6)), 0.5, 8)
    add_log(bm, Vector((sx, 6.2, 0.6)), Vector((sx, 8.0, 2.2)), 0.5, 7)  # curl przod
    add_log(bm, Vector((sx, -3.0, 0.9)), Vector((sx * 0.55, -3.0, 4.6)), 0.34, 6)  # podpora tyl
    add_log(bm, Vector((sx, 3.5, 0.9)), Vector((sx * 0.55, 3.5, 4.6)), 0.34, 6)    # podpora przod
add_log(bm, Vector((-3.2, -3.0, 0.6)), Vector((3.2, -3.0, 0.6)), 0.26, 6)
add_log(bm, Vector((-3.2, 3.5, 0.6)), Vector((3.2, 3.5, 0.6)), 0.26, 6)

bm.normal_update()
mesh = bpy.data.meshes.new("Heli_Body")
bm.to_mesh(mesh)
bm.free()
obj = bpy.data.objects.new("Heli_Body", mesh)
bpy.context.collection.objects.link(obj)
bevel(obj, width=0.1, segments=1, angle_deg=44)
origin_bottom_center(obj)
apply_transforms(obj)
register("Heli_Body", material="SmoothPlastic", color_rgb=(228, 228, 224),
         note="Cywilny helikopter BADAWCZY (bialy). Nos +Y. Szyby/drzwi/rozsuwane drzwi/livery/sensor Partami w Studio.")
print("HELI_DONE:", export_fbx(obj, "Heli_Body"))
