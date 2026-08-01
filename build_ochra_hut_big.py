# -*- coding: utf-8 -*-
"""
build_ochra_hut_big.py — Ochra_Hut_Big: WYDRAZONA kopula-ul z WEJSCIEM (mozna
wejsc, wsadzic NPC). Solidna zewnetrzna kopula MINUS wewnetrzna (hollow, otwarta
podloga) MINUS lukowe wejscie. Skalowana w gorze do rozmiaru olbrzymiego obozu.
"""
import sys, math
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib, kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa
import bpy, bmesh

R_OUT = 10.0      # promien zewnetrzny
WALL  = 1.6       # grubosc sciany
H     = 15.0      # wysokosc kopuly (beehive)
DOOR_W, DOOR_H = 7.0, 10.0
R_IN = R_OUT - WALL


def solid_dome(name, R, HH, at_z=0.0):
    """Solidna gorna polowa elipsoidy (dno domkniete)."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=16, radius=R, location=(0, 0, at_z))
    o = bpy.context.active_object
    o.name = name
    o.scale = (1.0, 1.0, HH / R)
    bpy.ops.object.transform_apply(scale=True)
    me = o.data
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if (o.matrix_world @ v.co).z < at_z - 1e-4], context='VERTS')
    boundary = [e for e in bm.edges if len(e.link_faces) == 1]
    if boundary:
        bmesh.ops.contextual_create(bm, geom=boundary)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    return o


reset_scene()

outer = solid_dome("Ochra_Hut_Big", R_OUT, H, at_z=0.0)

# --- hollow: odejmij wewnetrzna kopule zsunieta w dol (otwiera podloge) ------
inner = solid_dome("inner", R_IN, H - WALL, at_z=0.0)
inner.location.z = -3.0          # ponizej 0 -> difference usuwa tez podloge
bpy.context.view_layer.objects.active = outer
mh = outer.modifiers.new("hollow", 'BOOLEAN'); mh.operation = 'DIFFERENCE'; mh.object = inner
try:
    mh.solver = 'EXACT'
except Exception:
    pass
bpy.ops.object.modifier_apply(modifier="hollow")
bpy.data.objects.remove(inner, do_unlink=True)

# --- lukowe wejscie: box + cylinder(luk) zunione, jedno ciecie --------------
straight = DOOR_H - DOOR_W / 2.0
cut_box = box("cb", (DOOR_W, R_OUT * 2 + 4, straight), (0, 0, straight / 2.0))
bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=DOOR_W / 2.0, depth=R_OUT * 2 + 4, location=(0, 0, straight))
cyl = bpy.context.active_object; cyl.name = "ca"
cyl.rotation_euler = (math.radians(90), 0, 0)
bpy.ops.object.transform_apply(rotation=True)
bpy.context.view_layer.objects.active = cut_box
mu = cut_box.modifiers.new("u", 'BOOLEAN'); mu.operation = 'UNION'; mu.object = cyl
try:
    mu.solver = 'EXACT'
except Exception:
    pass
bpy.ops.object.modifier_apply(modifier="u")
bpy.data.objects.remove(cyl, do_unlink=True)
bpy.context.view_layer.objects.active = outer
md = outer.modifiers.new("door", 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = cut_box
try:
    md.solver = 'EXACT'
except Exception:
    pass
bpy.ops.object.modifier_apply(modifier="door")
bpy.data.objects.remove(cut_box, do_unlink=True)

bevel(outer, width=0.2, segments=1, angle_deg=30.0)
origin_bottom_center(outer)
apply_transforms(outer)

register("Ochra_Hut_Big", material="Sandstone", color_rgb=(205, 150, 85),
         note="Ochra: wydrazona kopula-ul z lukowym wejsciem; NPC wchodzi do srodka.")
p = export_fbx(outer, "Ochra_Hut_Big")
print("OCHRA_HUT_BIG_DONE:", p)
