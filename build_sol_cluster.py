# -*- coding: utf-8 -*-
"""build_sol_cluster.py — Sol_Crystal_Cluster: mala przyziemna druza solna.
Prop duplikowany masowo po posadzce solniska (jak dzbany Ochry). Fasety, flat."""
import sys, math
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib, kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa


def add_crystal(bm, cx, cy, base_r, top_r, shaft_h, tip_h, nsides, rot, z0=0.0):
    ring_b, ring_t = [], []
    for i in range(nsides):
        a = rot + 2.0 * math.pi * i / nsides
        ring_b.append(bm.verts.new((cx + base_r * math.cos(a), cy + base_r * math.sin(a), z0)))
    for i in range(nsides):
        a = rot + 2.0 * math.pi * i / nsides
        ring_t.append(bm.verts.new((cx + top_r * math.cos(a), cy + top_r * math.sin(a), z0 + shaft_h)))
    apex = bm.verts.new((cx, cy, z0 + shaft_h + tip_h))
    for i in range(nsides):
        j = (i + 1) % nsides
        bm.faces.new((ring_b[i], ring_b[j], ring_t[j], ring_t[i]))
        bm.faces.new((ring_t[i], ring_t[j], apex))
    if z0 <= 0.001:
        bm.faces.new(list(reversed(ring_b)))


reset_scene()
bm = bmesh.new()
add_crystal(bm, 0.0, 0.0, 1.15, 0.7, 4.4, 2.6, 6, 0.0)
add_crystal(bm, 1.7, 0.6, 0.7, 0.45, 2.8, 1.6, 5, 0.4)
add_crystal(bm, -1.4, 0.9, 0.62, 0.4, 3.5, 1.9, 5, 0.9)
add_crystal(bm, 0.8, -1.6, 0.55, 0.35, 2.1, 1.3, 5, 0.2)
add_crystal(bm, -1.0, -1.3, 0.5, 0.3, 1.7, 1.0, 5, 0.6)
bm.normal_update()
mesh = bpy.data.meshes.new("Sol_Crystal_Cluster")
bm.to_mesh(mesh); bm.free()
obj = bpy.data.objects.new("Sol_Crystal_Cluster", mesh)
bpy.context.collection.objects.link(obj)
origin_bottom_center(obj); apply_transforms(obj)
register("Sol_Crystal_Cluster", material="Glacier", color_rgb=(240, 242, 240),
         note="Sol: mala druza krysztalow przy ziemi; duplikowana po posadzce.")
print("SOL_CLUSTER_DONE:", export_fbx(obj, "Sol_Crystal_Cluster"))
