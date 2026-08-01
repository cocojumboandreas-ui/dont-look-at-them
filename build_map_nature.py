# -*- coding: utf-8 -*-
"""build_map_nature.py - kit natury do mapy RNG (styl 'Build a base RNG').
Buduje mid-poly: Tree_Trunk + Tree_Canopy (akacja, wspolny origin),
Cliff_Block (kanciasty taras skalny), Boulder (glaz), Bush (krzak).
Kazdy = osobny FBX w out/. Z-up w Blenderze, 1 jednostka = 1 stud.
Pien i korona maja WSPOLNY origin (0,0,0) -> w Studio klada sie w ten sam CFrame i pasuja."""
import sys, bmesh, math, random
from mathutils import Vector, Matrix
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path: sys.path.insert(0, KIT_DIR)
import importlib, kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa
import bpy

random.seed(11)

def _obj(bm, name, loc=(0,0,0)):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = Vector(loc)
    bpy.context.collection.objects.link(o); return o

def ico(name, radius, subdiv, jitter, loc=(0,0,0), flatten=1.0):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=radius)
    for v in bm.verts:
        v.co.x += random.uniform(-jitter, jitter) * radius
        v.co.y += random.uniform(-jitter, jitter) * radius
        v.co.z += random.uniform(-jitter, jitter) * radius
        v.co.z *= flatten
    bm.normal_update()
    return _obj(bm, name, loc)

def cone(name, r1, r2, depth, seg, loc=(0,0,0), rot=None):
    bm = bmesh.new()
    mat = Matrix.Identity(4)
    if rot is not None:
        mat = Matrix.Rotation(rot[0], 4, 'X') @ Matrix.Rotation(rot[2], 4, 'Z')
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg,
                          radius1=r1, radius2=r2, depth=depth, matrix=mat)
    bm.normal_update()
    return _obj(bm, name, loc)

def set_origin_world0(obj):
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.select_all(action='DESELECT'); obj.select_set(True)
    bpy.context.scene.cursor.location = Vector((0,0,0))
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

def rock_block(name, sx, sy, sz, cuts=2, jit=0.18, loc=(0,0,0)):
    """Kanciasty blok skalny: cube -> subdivide -> jitter bokow (top plaski)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= sx; v.co.y *= sy; v.co.z *= sz
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    top = sz/2.0
    for v in bm.verts:
        if v.co.z < top - 0.05:          # nie ruszaj gornej powierzchni (trawa siada)
            v.co.x += random.uniform(-jit, jit) * sx
            v.co.y += random.uniform(-jit, jit) * sy
            if v.co.z > -sz/2.0 + 0.05:
                v.co.z += random.uniform(-jit, jit) * sz * 0.5
    bm.normal_update()
    return _obj(bm, name, loc)

# ================= TREE (akacja) =================
# --- pien (brazowy) ---
reset_scene()
trunk = cone("trunk", 1.3, 0.75, 12.0, 8, loc=(0,0,6.0))
P = [trunk]
# 2 galezie rozchodzace sie u gory (charakter akacji)
for i,(ang,tilt) in enumerate([(0.6, 0.9), (3.7, 0.8)]):
    br = cone("br", 0.55, 0.2, 6.0, 6, loc=(0,0,0),
              rot=(tilt, 0, ang))
    br.location = Vector((math.cos(ang)*1.5, math.sin(ang)*1.5, 10.0))
    P.append(br)
trunkobj = join(P, "Tree_Trunk")
bevel(trunkobj, width=0.25, segments=2, angle_deg=35)
set_origin_world0(trunkobj); apply_transforms(trunkobj)
register("Tree_Trunk", material="Wood", color_rgb=(94,64,42))
p_trunk = export_fbx(trunkobj, "Tree_Trunk")

# --- korona (ciemnozielona, plaski parasol) ---
reset_scene()
C = []
C.append(ico("can0", 9.0, 2, 0.10, loc=(0,0,13.5), flatten=0.34))
C.append(ico("can1", 6.0, 2, 0.12, loc=(-4,2,14.6), flatten=0.32))
C.append(ico("can2", 5.5, 2, 0.12, loc=(4,-2,14.4), flatten=0.32))
canopy = join(C, "Tree_Canopy")
bevel(canopy, width=0.4, segments=2, angle_deg=40)
set_origin_world0(canopy); apply_transforms(canopy)
register("Tree_Canopy", material="Grass", color_rgb=(66,116,52))
p_can = export_fbx(canopy, "Tree_Canopy")

# ================= CLIFF BLOCK (kanciasty taras) =================
reset_scene()
cliff = rock_block("Cliff_Block", 18.0, 18.0, 12.0, cuts=2, jit=0.16)
bevel(cliff, width=0.35, segments=2, angle_deg=30)
origin_bottom_center(cliff); apply_transforms(cliff)
register("Cliff_Block", material="Slate", color_rgb=(80,84,92))
p_cliff = export_fbx(cliff, "Cliff_Block")

# ================= BOULDER (glaz) =================
reset_scene()
b = ico("Boulder", 4.0, 1, 0.28, loc=(0,0,3.2), flatten=0.85)
bevel(b, width=0.3, segments=2, angle_deg=40)
origin_bottom_center(b); apply_transforms(b)
register("Boulder", material="Slate", color_rgb=(98,102,108))
p_boul = export_fbx(b, "Boulder")

# ================= BUSH (krzak) =================
reset_scene()
B = []
B.append(ico("bu0", 3.2, 1, 0.22, loc=(0,0,2.2), flatten=0.8))
B.append(ico("bu1", 2.4, 1, 0.24, loc=(1.6,0.6,2.6), flatten=0.8))
B.append(ico("bu2", 2.2, 1, 0.24, loc=(-1.4,-0.8,2.5), flatten=0.8))
bush = join(B, "Bush")
bevel(bush, width=0.3, segments=2, angle_deg=45)
origin_bottom_center(bush); apply_transforms(bush)
register("Bush", material="Grass", color_rgb=(72,126,54))
p_bush = export_fbx(bush, "Bush")

print("MAP_NATURE_DONE:", p_trunk, p_can, p_cliff, p_boul, p_bush)
