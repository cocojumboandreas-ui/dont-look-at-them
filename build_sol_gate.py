# -*- coding: utf-8 -*-
"""build_sol_gate.py — Sol_Gate v2: czysta brama-SKLEPIENIE (luk rzymski) z soli.
Dwa masywne pylony + gladki polokragly luk nad przejsciem + subtelne finiale krysztalu.
Bez spiczastego balaganu. Przejscie ~18 szer x ~25 wys. ~34 szer."""
import sys, math
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib, kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa


def add_crystal(bm, cx, cy, br, tr, sh, th, ns, rot, z0):
    b = [bm.verts.new((cx+br*math.cos(rot+2*math.pi*i/ns), cy+br*math.sin(rot+2*math.pi*i/ns), z0)) for i in range(ns)]
    t = [bm.verts.new((cx+tr*math.cos(rot+2*math.pi*i/ns), cy+tr*math.sin(rot+2*math.pi*i/ns), z0+sh)) for i in range(ns)]
    ap = bm.verts.new((cx, cy, z0+sh+th))
    for i in range(ns):
        j = (i+1) % ns; bm.faces.new((b[i], b[j], t[j], t[i])); bm.faces.new((t[i], t[j], ap))


reset_scene()
parts = []
SPRING = 16.0   # wysokosc naroza luku (top pylonow)
Ri, Ro = 9.0, 12.8
DEPTH = 8.0

parts.append(box("base", size=(34.0, 11.0, 2.0), loc=(0.0, 0.0, 1.0)))
# pylony (lekko zbiezne: 2 boxy), wewn. sciana na x=+-9
for sx in (-1, 1):
    x = sx * 11.0
    parts.append(box("pyl_lo_%d" % sx, size=(6.4, 9.0, 12.0), loc=(x, 0.0, 2.0 + 6.0)))
    parts.append(box("pyl_hi_%d" % sx, size=(5.6, 8.2, 4.5), loc=(x, 0.0, 2.0 + 12.0 + 2.25)))

# LUK (sklepienie): pasmo miedzy Ri i Ro, polokrag, wyciagniete na DEPTH
bm = bmesh.new()
hd = DEPTH/2.0
segs = 14
inF, ouF, inB, ouB = [], [], [], []
for k in range(segs+1):
    a = math.pi * k/segs
    ix, iz = Ri*math.cos(a), SPRING + Ri*math.sin(a)
    ox, oz = Ro*math.cos(a), SPRING + Ro*math.sin(a)
    inF.append(bm.verts.new((ix, -hd, iz))); ouF.append(bm.verts.new((ox, -hd, oz)))
    inB.append(bm.verts.new((ix, hd, iz))); ouB.append(bm.verts.new((ox, hd, oz)))
for k in range(segs):
    bm.faces.new((inF[k], ouF[k], ouF[k+1], inF[k+1]))     # przod
    bm.faces.new((inB[k+1], ouB[k+1], ouB[k], inB[k]))     # tyl
    bm.faces.new((ouF[k], ouB[k], ouB[k+1], ouF[k+1]))     # grzbiet (zewn)
    bm.faces.new((inF[k+1], inB[k+1], inB[k], inF[k]))     # podniebienie (wewn)
bm.faces.new((inF[0], inB[0], ouB[0], ouF[0]))             # kapsel L
bm.faces.new((ouF[segs], ouB[segs], inB[segs], inF[segs])) # kapsel R
# finiale: 3 krysztaly na zworniku + po jednym na pylonach
add_crystal(bm, 0.0, 0.0, 1.1, 0.6, 4.5, 3.5, 6, 0.0, SPRING + Ro - 0.5)
for sx in (-1, 1):
    add_crystal(bm, sx*11.0, 0.0, 1.2, 0.7, 3.2, 2.6, 5, 0.4, 2.0 + 16.5)
bm.normal_update()
am = bpy.data.meshes.new("arch"); bm.to_mesh(am); bm.free()
arch = bpy.data.objects.new("arch", am); bpy.context.collection.objects.link(arch)
parts.append(arch)

gate = join(parts, "Sol_Gate")
origin_bottom_center(gate); apply_transforms(gate)
register("Sol_Gate", material="Glacier", color_rgb=(233, 235, 231),
         note="Sol: brama-sklepienie (luk rzymski) + pylony + finiale. Przejscie ~18. Insert PreciseConvexDecomposition.")
print("SOL_GATE_DONE:", export_fbx(gate, "Sol_Gate"))
