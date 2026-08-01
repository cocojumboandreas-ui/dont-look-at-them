# -*- coding: utf-8 -*-
"""build_mech_bigtree.py — Mech_BigTree: WIELKIE omszale drzewo z grubymi galeziami
(pod chodliwe pomosty) + korona. Pien + wiazka grubych konarow na poziomie ~z18 (deck)
+ gorne galezie + omszala korona. ~40 sred x ~46 wys. Material Wood, omszaly kolor.
Deck/pomosty/domki-pody dokladane Partami przy montazu (galezie = wizualne podparcie)."""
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
bm = bmesh.new()
# PIEN: zbiezne segmenty, lekko wygiety
tp = [((0,0,0),4.2),((0.5,0.3,12),3.2),((0.1,-0.3,22),2.5),((-0.3,0.2,32),1.9),((0.0,0.1,40),1.2)]
for i in range(len(tp)-1):
    add_log(bm, Vector(tp[i][0]), Vector(tp[i+1][0]), (tp[i][1]+tp[i+1][1])/2, 8)
# KORZENIE u podstawy (flare)
for k in range(6):
    a=2*math.pi*k/6
    add_log(bm, Vector((3.2*math.cos(a),3.2*math.sin(a),1.0)), Vector((7.5*math.cos(a),7.5*math.sin(a),-1.0)), 1.4, 5)
# GRUBE KONARY na poziomie deck ~z17-20 (5 kierunkow) — pod pomosty
DECK_Z = 18.0
branch_ends = []
for k in range(5):
    a = 2*math.pi*k/5 + 0.2
    x0,y0 = 2.6*math.cos(a), 2.6*math.sin(a)
    x1,y1 = 17.0*math.cos(a), 17.0*math.sin(a)
    add_log(bm, Vector((x0,y0,DECK_Z-1)), Vector((x1,y1,DECK_Z+1.5)), 1.7, 6)  # gruby konar, lekko w gore
    branch_ends.append((x1,y1))
# GORNE galezie z28
for k in range(5):
    a = 2*math.pi*k/5 + 0.9
    add_log(bm, Vector((1.8*math.cos(a),1.8*math.sin(a),27)), Vector((11*math.cos(a),11*math.sin(a),31)), 0.9, 5)
# KORONA: splaszczona omszala kopula z rings z30..44
crings=[(30,15.5),(34,17.5),(38,15),(41,10),(44,3)]
rv=[]
for (z,r) in crings:
    rv.append([bm.verts.new((r*math.cos(2*math.pi*i/12), r*math.sin(2*math.pi*i/12), z)) for i in range(12)])
for a in range(len(rv)-1):
    for i in range(12):
        j=(i+1)%12; bm.faces.new((rv[a][i],rv[a][j],rv[a+1][j],rv[a+1][i]))
top=bm.verts.new((0,0,46))
for i in range(12):
    bm.faces.new((rv[-1][i],rv[-1][(i+1)%12],top))
bm.faces.new(rv[0])  # spod korony
bm.normal_update()
mesh=bpy.data.meshes.new("Mech_BigTree"); bm.to_mesh(mesh); bm.free()
obj=bpy.data.objects.new("Mech_BigTree", mesh); bpy.context.collection.objects.link(obj)
bevel(obj, width=0.12, segments=1, angle_deg=46)
origin_bottom_center(obj); apply_transforms(obj)
register("Mech_BigTree", material="Wood", color_rgb=(72, 82, 48),
         note="Mech: wielkie omszale drzewo, grube konary @deck z18 (5 kierunkow, konce ~r17) + korona. Deck/pomosty/pody Partami przy montazu.")
print("MECH_BIGTREE_DONE:", export_fbx(obj, "Mech_BigTree"))
