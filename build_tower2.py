# -*- coding: utf-8 -*-
"""build_tower2.py — Watchtower v2 wg qa.png: nogi+skosy, zamknieta kabina z pasem okien,
ladder z boku (Body, Wood) + daszek czterospadowy (Roof, Metal). Z=wysokosc."""
import sys, bmesh
from mathutils import Vector
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path: sys.path.insert(0, KIT_DIR)
import importlib, kit_common, math
importlib.reload(kit_common)
from kit_common import *  # noqa
import bpy

def pyramid(name, bx, by, h, loc):
    bm = bmesh.new()
    v0=bm.verts.new((-bx/2,-by/2,0)); v1=bm.verts.new((bx/2,-by/2,0))
    v2=bm.verts.new((bx/2,by/2,0)); v3=bm.verts.new((-bx/2,by/2,0))
    ap=bm.verts.new((0,0,h))
    bm.faces.new((v3,v2,v1,v0))
    bm.faces.new((v0,v1,ap)); bm.faces.new((v1,v2,ap)); bm.faces.new((v2,v3,ap)); bm.faces.new((v3,v0,ap))
    bm.normal_update()
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); o.location=Vector(loc); bpy.context.collection.objects.link(o); return o

# ---- BODY ----
reset_scene()
P=[]
for sx in (-1,1):
    for sy in (-1,1):
        P.append(box("leg",(0.9,0.9,20),(sx*4.2,sy*4.2,10)))
# skosy (X-bracing) na 2 poziomach, 4 boki
for z in (6,14):
    P.append(box("br",(9.5,0.5,0.6),(0,-4.2,z))); P.append(box("br",(9.5,0.5,0.6),(0,4.2,z)))
    P.append(box("br",(0.5,9.5,0.6),(-4.2,0,z))); P.append(box("br",(0.5,9.5,0.6),(4.2,0,z)))
P.append(box("platform",(11,11,1),(0,0,20.5)))
# kabina: dolny pelny pas + slupki + gorny pas (miedzy nimi = okna/ciemny pas w Studio)
P.append(box("cab_low",(10,10,2.4),(0,0,22.2)))         # parapet
for sx in (-1,1):
    for sy in (-1,1):
        P.append(box("cpost",(0.7,0.7,4.5),(sx*4.6,sy*4.6,24.5)))
P.append(box("cab_top",(10.4,10.4,1.6),(0,0,27.6)))     # gzyms pod dach
# ladder z boku (front -Y)
for sx in (-1,1):
    P.append(box("lad_rail",(0.3,0.3,20),(sx*1.4,-4.9,10)))
for z in range(2,20,2):
    P.append(box("lad_rung",(3.1,0.25,0.25),(0,-4.9,z)))
body=join(P,"Watchtower_Body")
bevel(body,width=0.18,segments=2,angle_deg=40)
origin_bottom_center(body); apply_transforms(body)
register("Watchtower_Body",material="Wood",color_rgb=(104,90,62))
p1=export_fbx(body,"Watchtower_Body")

# ---- ROOF (czterospadowy) ----
reset_scene()
P=[]
P.append(box("eave",(12.5,12.5,0.8),(0,0,0.4)))
roofp=pyramid("Watchtower_Roof",12.5,12.5,4.2,(0,0,0.8)); P.append(roofp)
roof=join(P,"Watchtower_Roof")
bevel(roof,width=0.12,segments=2,angle_deg=50)
origin_bottom_center(roof); apply_transforms(roof)
register("Watchtower_Roof",material="Metal",color_rgb=(72,78,60))
p2=export_fbx(roof,"Watchtower_Roof")
print("TOWER2_DONE:",p1,"|",p2)
