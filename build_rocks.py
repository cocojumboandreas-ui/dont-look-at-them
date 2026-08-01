# -*- coding: utf-8 -*-
"""
build_rocks.py — skalne elementy mid-poly wg qa.png:
  Rock_Wall  : segment skarpy (blok z faliste/kanciasta sciana frontowa -Y), flat-shade
  Rock_Chunk : glaz (icosphere jittered), flat-shade
Faceted (shade_flat) = kanciasty kamien, nie gladki.
"""
import sys, bmesh, math, random
from mathutils import Vector
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib, kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa
import bpy

def rock_finish(obj, bevel_w=0.35):
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.select_all(action='DESELECT'); obj.select_set(True)
    m = obj.modifiers.new("Bevel", 'BEVEL'); m.width = bevel_w; m.segments = 1
    m.limit_method = 'ANGLE'; m.angle_limit = math.radians(25)
    bpy.ops.object.modifier_apply(modifier="Bevel")
    bpy.ops.object.shade_flat()

def finalize(obj, name, color):
    origin_bottom_center(obj); apply_transforms(obj)
    register(name, material="Slate", color_rgb=color)
    return export_fbx(obj, name)

# ---- ROCK_WALL: blok 22x4x14, front (-Y) rozbity na kanciasta powierzchnie ----
reset_scene()
random.seed(21)
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0)
for v in bm.verts:
    v.co.x *= 22.0; v.co.y *= 4.0; v.co.z *= 14.0
bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True)
for v in bm.verts:
    if v.co.y < -0.1:                      # sciana frontowa
        v.co.y -= random.uniform(0.0, 2.2)
        v.co.x += random.uniform(-0.6, 0.6)
        v.co.z += random.uniform(-0.8, 0.8)
bm.normal_update()
me = bpy.data.meshes.new("Rock_Wall"); bm.to_mesh(me); bm.free()
wall = bpy.data.objects.new("Rock_Wall", me); bpy.context.collection.objects.link(wall)
rock_finish(wall, 0.3)
p1 = finalize(wall, "Rock_Wall", (96, 90, 82))

# ---- ROCK_CHUNK: glaz ----
reset_scene()
random.seed(5)
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=1, radius=4.0)
for v in bm.verts:
    v.co += v.normal * random.uniform(-0.7, 1.0)
    v.co.x *= random.uniform(0.8, 1.4); v.co.y *= random.uniform(0.8, 1.4); v.co.z *= random.uniform(0.6, 1.05)
bm.normal_update()
me = bpy.data.meshes.new("Rock_Chunk"); bm.to_mesh(me); bm.free()
chunk = bpy.data.objects.new("Rock_Chunk", me); bpy.context.collection.objects.link(chunk)
rock_finish(chunk, 0.25)
p2 = finalize(chunk, "Rock_Chunk", (104, 100, 94))
print("ROCKS_DONE:", p1, "|", p2)
