# -*- coding: utf-8 -*-
"""build_mech_treeoflife.py — Mech_TreeOfLife: czyste majestatyczne drzewo — gruby pien
+ wielkie korzenie + duza omszala korona NA GORZE. BEZ srodkowych galezi (platforma-
sanktuarium ma byc czysta). ~48 sred x ~72 wys. Material Wood, omszaly kolor."""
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
# PIEN wysoki, zbiezny, lekko wygiety (BEZ galezi bocznych)
tp = [((0,0,0),5.2),((0.6,0.4,16),4.2),((0.2,-0.4,32),3.2),((-0.4,0.3,46),2.3),((0.0,0.1,56),1.6)]
for i in range(len(tp)-1):
    add_log(bm, Vector(tp[i][0]), Vector(tp[i+1][0]), (tp[i][1]+tp[i+1][1])/2, 9)
# WIELKIE KORZENIE u podstawy (flare)
for k in range(7):
    a = 2*math.pi*k/7
    add_log(bm, Vector((3.8*math.cos(a),3.8*math.sin(a),2.0)), Vector((9.5*math.cos(a),9.5*math.sin(a),-1.5)), 1.9, 6)
# kilka gornych konarow tuz pod korona (z48+, wysoko — nie zawadzaja platformie)
for k in range(6):
    a = 2*math.pi*k/6 + 0.4
    add_log(bm, Vector((2.0*math.cos(a),2.0*math.sin(a),48)), Vector((14*math.cos(a),14*math.sin(a),54)), 1.1, 6)
# WIELKA KORONA na gorze (z50..74)
crings=[(50,20),(56,24),(62,22),(68,15),(72,6)]
rv=[]
for (z,r) in crings:
    rv.append([bm.verts.new((r*math.cos(2*math.pi*i/14), r*math.sin(2*math.pi*i/14), z)) for i in range(14)])
for a in range(len(rv)-1):
    for i in range(14):
        j=(i+1)%14; bm.faces.new((rv[a][i],rv[a][j],rv[a+1][j],rv[a+1][i]))
top=bm.verts.new((0,0,74))
for i in range(14):
    bm.faces.new((rv[-1][i],rv[-1][(i+1)%14],top))
bm.faces.new(rv[0])
bm.normal_update()
mesh=bpy.data.meshes.new("Mech_TreeOfLife"); bm.to_mesh(mesh); bm.free()
obj=bpy.data.objects.new("Mech_TreeOfLife", mesh); bpy.context.collection.objects.link(obj)
bevel(obj, width=0.12, segments=1, angle_deg=46)
origin_bottom_center(obj); apply_transforms(obj)
register("Mech_TreeOfLife", material="Wood", color_rgb=(70, 84, 46),
         note="Mech: czyste Drzewo Zycia — pien+korzenie+wielka korona, BEZ srodkowych galezi (czysta platforma-sanktuarium).")
print("MECH_TREEOFLIFE_DONE:", export_fbx(obj, "Mech_TreeOfLife"))
