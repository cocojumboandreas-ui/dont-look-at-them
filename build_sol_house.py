# -*- coding: utf-8 -*-
"""build_sol_house.py — Sol_House: solny dom. Pionowa scian (flat = czyta sie jako sciana)
+ waski gzyms/okap + gladka kopula-sklep (smooth). Twarda linia dachu (osobne petle wierzch.
+ per-face smoothing wg wysokosci). Lukowe wejscie (boolean). ~13 sred x ~13 wys."""
import sys, math
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib, kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa
import bpy, bmesh

reset_scene()
N = 24
RW = 6.0
WH = 8.0
LIP = 6.5          # gzyms nieco szerszy niz sciana
DOME_H = 5.4

bm = bmesh.new()
def ring(r, z):
    return [bm.verts.new((r*math.cos(2*math.pi*i/N), r*math.sin(2*math.pi*i/N), z)) for i in range(N)]

wb, wt = ring(RW, 0.0), ring(RW, WH)
for i in range(N):
    j = (i+1) % N
    bm.faces.new((wb[i], wb[j], wt[j], wt[i]))     # sciana
bm.faces.new(list(reversed(wb)))                   # podloga

lip = ring(LIP, WH)
for i in range(N):
    j = (i+1) % N
    bm.faces.new((wt[i], wt[j], lip[j], lip[i]))   # gzyms (plaski)

# kopula-sklep od gzymsu
rings = [lip]
steps = 6
for k in range(1, steps+1):
    t = k/steps
    z = WH + DOME_H*math.sin(t*math.pi/2)
    r = LIP*math.cos(t*math.pi/2)
    if k == steps:
        rings.append([bm.verts.new((0, 0, z))]); break
    rings.append(ring(r, z))
for k in range(len(rings)-1):
    cur, nxt = rings[k], rings[k+1]
    if len(nxt) == 1:
        for i in range(len(cur)):
            bm.faces.new((cur[i], cur[(i+1) % len(cur)], nxt[0]))
    else:
        for i in range(len(cur)):
            j = (i+1) % len(cur)
            bm.faces.new((cur[i], cur[j], nxt[j], nxt[i]))
bm.normal_update()
hm = bpy.data.meshes.new("Sol_House"); bm.to_mesh(hm); bm.free()
house = bpy.data.objects.new("Sol_House", hm)
bpy.context.collection.objects.link(house)

# --- lukowe wejscie: box UNION cylinder -> cutter, jedno DIFFERENCE
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -4.0, 2.6))
door = bpy.context.active_object
door.scale = (4.2, 14.0, 5.2)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=2.1, depth=14.0, location=(0, -4.0, 5.2),
                                    rotation=(math.radians(90), 0, 0))
arch = bpy.context.active_object
mu = door.modifiers.new("u", 'BOOLEAN'); mu.operation = 'UNION'; mu.object = arch; mu.solver = 'EXACT'
bpy.context.view_layer.objects.active = door
bpy.ops.object.modifier_apply(modifier="u")
bpy.data.objects.remove(arch, do_unlink=True)
md = house.modifiers.new("d", 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = door; md.solver = 'EXACT'
bpy.context.view_layer.objects.active = house
bpy.ops.object.modifier_apply(modifier="d")
bpy.data.objects.remove(door, do_unlink=True)

# per-face: tylko kopula gladka; sciany+gzyms plaskie -> twarda linia dachu, sciana czyta sie
for poly in house.data.polygons:
    poly.use_smooth = poly.center.z > (WH + 0.15)

origin_bottom_center(house); apply_transforms(house)
register("Sol_House", material="Glacier", color_rgb=(230, 232, 229),
         note="Sol: okragly solny dom — pionowe sciany + gzyms + gladka kopula-sklep + lukowe wejscie.")
print("SOL_HOUSE_DONE:", export_fbx(house, "Sol_House"))
