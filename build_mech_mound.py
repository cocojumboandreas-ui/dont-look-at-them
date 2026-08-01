# -*- coding: utf-8 -*-
"""build_mech_mound.py — Mech_Mound: niska, wpol-zakopana omszala nora-kopula z korzennym
wejsciem. Ledwo wystaje z ziemi, porosnieta mchem. ~17 sred x ~8 wys. Material LeafyGrass."""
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
    if axis.length < 1e-5: return
    axis.normalize()
    up = Vector((0, 0, 1))
    if abs(axis.z) > 0.9: up = Vector((1, 0, 0))
    side = axis.cross(up); side.normalize()
    fwd = axis.cross(side); fwd.normalize()
    a0, a1 = [], []
    for i in range(n):
        a = 2*math.pi*i/n; off = side*(math.cos(a)*r)+fwd*(math.sin(a)*r)
        a0.append(bm.verts.new(p0+off)); a1.append(bm.verts.new(p1+off))
    for i in range(n):
        j=(i+1)%n; bm.faces.new((a0[i],a0[j],a1[j],a1[i]))
    bm.faces.new(a0); bm.faces.new(list(reversed(a1)))


reset_scene()
N = 14
base = -math.pi/2 - math.pi/N
rings_def = [(0.0, 8.6), (2.6, 8.0), (5.0, 6.2), (7.0, 3.2)]
bm = bmesh.new()
def ring(r, z):
    return [bm.verts.new((r*math.cos(base+2*math.pi*i/N), r*math.sin(base+2*math.pi*i/N), z)) for i in range(N)]
rv = [ring(r, z) for (z, r) in rings_def]
apex = bm.verts.new((0, 0, 8.2))
DOOR = {0, 1}
for b in range(len(rv)-1):
    for i in range(N):
        j = (i+1) % N
        if b == 0 and i in DOOR:      # niskie korzenne wejscie
            continue
        bm.faces.new((rv[b][i], rv[b][j], rv[b+1][j], rv[b+1][i]))
for i in range(N):
    bm.faces.new((rv[-1][i], rv[-1][(i+1) % N], apex))
# korzenne zebra po kopule (add_log luki)
for k in range(5):
    th = -1.0 + k*0.5
    root = [(8.4*math.cos(th), 8.4*math.sin(th), 0.2),
            (5.5*math.cos(th), 5.5*math.sin(th), 5.0),
            (1.5*math.cos(th), 1.5*math.sin(th), 8.0)]
    for s in range(len(root)-1):
        add_log(bm, Vector(root[s]), Vector(root[s+1]), 0.4, 5)
bm.normal_update()
mesh = bpy.data.meshes.new("Mech_Mound"); bm.to_mesh(mesh); bm.free()
obj = bpy.data.objects.new("Mech_Mound", mesh); bpy.context.collection.objects.link(obj)
bevel(obj, width=0.12, segments=2, angle_deg=48)
origin_bottom_center(obj); apply_transforms(obj)
register("Mech_Mound", material="LeafyGrass", color_rgb=(74, 92, 50),
         note="Mech: niska omszala nora-kopula + korzenne zebra + wejscie. Duplikowana. Insert PCD.")
print("MECH_MOUND_DONE:", export_fbx(obj, "Mech_Mound"))
