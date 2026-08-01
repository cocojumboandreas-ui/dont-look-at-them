# -*- coding: utf-8 -*-
"""build_mech_fungus.py — Mech_Fungus: kepka bladych grzybow (biolumin.). Trzon + kapelusz,
kilka sztuk. Przy montazu dostaje swiecacy PointLight (subtelny zielony blask). ~7 sred x ~5 wys.
Material Grass/blade; kolor porost jasny."""
import sys, math
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib, kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa

reset_scene()
bm = bmesh.new()
def mushroom(cx, cy, h, capr, n=8):
    # trzon (cienki walec) + kapelusz (kopulka)
    sr = capr * 0.28
    b = [bm.verts.new((cx+sr*math.cos(2*math.pi*i/n), cy+sr*math.sin(2*math.pi*i/n), 0.0)) for i in range(n)]
    t = [bm.verts.new((cx+sr*0.8*math.cos(2*math.pi*i/n), cy+sr*0.8*math.sin(2*math.pi*i/n), h*0.62)) for i in range(n)]
    for i in range(n):
        j=(i+1)%n; bm.faces.new((b[i],b[j],t[j],t[i]))
    bm.faces.new(b)
    # kapelusz: brzeg (capr) -> szczyt
    rim = [bm.verts.new((cx+capr*math.cos(2*math.pi*i/n), cy+capr*math.sin(2*math.pi*i/n), h*0.62)) for i in range(n)]
    top = bm.verts.new((cx, cy, h))
    for i in range(n):
        j=(i+1)%n
        bm.faces.new((rim[i], rim[j], top))
        bm.faces.new((t[i], t[j], rim[j], rim[i]))  # spod kapelusza

mushroom(0.0, 0.0, 4.6, 2.2)
mushroom(2.0, 0.6, 3.0, 1.5)
mushroom(-1.7, 0.8, 2.4, 1.2)
mushroom(0.7, -1.8, 3.6, 1.7)
mushroom(-1.0, -1.4, 1.8, 0.9)
bm.normal_update()
mesh = bpy.data.meshes.new("Mech_Fungus"); bm.to_mesh(mesh); bm.free()
obj = bpy.data.objects.new("Mech_Fungus", mesh); bpy.context.collection.objects.link(obj)
bevel(obj, width=0.06, segments=1, angle_deg=44)
origin_bottom_center(obj); apply_transforms(obj)
register("Mech_Fungus", material="Grass", color_rgb=(158, 172, 118),
         note="Mech: kepka bladych grzybow biolumin.; PointLight (zielony blask) przy montazu.")
print("MECH_FUNGUS_DONE:", export_fbx(obj, "Mech_Fungus"))
