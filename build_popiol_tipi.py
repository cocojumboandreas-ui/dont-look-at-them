# -*- coding: utf-8 -*-
"""build_popiol_tipi.py — Popiol_Tipi: SZPICZASTY szalas-tipi ze zwęglonych bali.
Stozkowa powloka (zwęglona) + tyczki wystajace nad szczyt (krzyzujace sie czubki) +
lukowe wejscie. Ostry, wysoki. Wegiel-czern (Slate). ~12 sred x ~17 wys. Duplikowany."""
import sys, math
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib, kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa
from mathutils import Vector


def add_log(bm, p0, p1, r, n=5):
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
        j = (i + 1) % n; bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    bm.faces.new(r0); bm.faces.new(list(reversed(r1)))


reset_scene()
N = 12
base = -math.pi/2 - math.pi/N   # segment i=0 na -Y (wejscie)
rings_def = [(0.5, 6.0), (6.5, 4.2), (11.5, 2.1), (15.0, 0.7)]
bm = bmesh.new()
def ring(r, z):
    return [bm.verts.new((r*math.cos(base+2*math.pi*i/N), r*math.sin(base+2*math.pi*i/N), z)) for i in range(N)]
rv = [ring(r, z) for (z, r) in rings_def]
DOOR = {0, 1}   # DUZE wejscie: 2 segmenty szer, wysokie (band0 + band1)
for b in range(len(rv)-1):
    for i in range(N):
        j = (i+1) % N
        if (b == 0 and i in DOOR) or (b == 1 and i in DOOR):  # otwor od ziemi do ~z11
            continue
        bm.faces.new((rv[b][i], rv[b][j], rv[b+1][j], rv[b+1][i]))

# TYCZKI wystajace nad szczyt (krzyzujace sie czubki tipi)
for k in range(7):
    th = 2*math.pi*k/7 + 0.3
    p0 = Vector((5.3*math.cos(th), 5.3*math.sin(th), 0.4))
    p1 = Vector((0.6*math.cos(th+0.5), 0.6*math.sin(th+0.5), 16.6))
    add_log(bm, p0, p1, 0.28, 4)
bm.normal_update()

mesh = bpy.data.meshes.new("Popiol_Tipi")
bm.to_mesh(mesh); bm.free()
obj = bpy.data.objects.new("Popiol_Tipi", mesh)
bpy.context.collection.objects.link(obj)
bevel(obj, width=0.06, segments=1, angle_deg=44)

origin_bottom_center(obj); apply_transforms(obj)
register("Popiol_Tipi", material="Slate", color_rgb=(44, 40, 38),
         note="Popiol: szpiczaste tipi ze zwęglonych bali + tyczki nad szczytem + wejscie. Duplikowane.")
print("POPIOL_TIPI_DONE:", export_fbx(obj, "Popiol_Tipi"))
