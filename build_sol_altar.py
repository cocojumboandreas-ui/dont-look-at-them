# -*- coding: utf-8 -*-
"""build_sol_altar.py — Sol_Altar: oltarz matriarchy ze stosu plaskich, ostrych
solnych slabow + krysztaly na naroznikach. Ceremonialny, kanciasty. ~10 szer x ~8 wys."""
import sys, math
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib, kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa


def add_crystal(bm, cx, cy, base_r, top_r, shaft_h, tip_h, nsides, rot, z0):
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


reset_scene()
parts = []
z = 0.0
for (w, h) in ((10.0, 1.4), (7.6, 1.2), (5.6, 1.0), (6.2, 0.8)):  # ostatni = przewieszony slab ofiarny
    parts.append(box("slab_%.0f" % (w * 10), size=(w, w, h), loc=(0.0, 0.0, z + h / 2.0)))
    z += h
top_z = z  # 4.4

bm = bmesh.new()
for (x, y) in ((2.4, 2.4), (-2.4, 2.4), (2.4, -2.4), (-2.4, -2.4)):
    add_crystal(bm, x, y, 0.5, 0.3, 2.3, 1.5, 5, 0.3, top_z)
add_crystal(bm, 0.0, 0.0, 0.85, 0.5, 2.2, 1.8, 6, 0.0, top_z)  # centralna iglica
bm.normal_update()
cmesh = bpy.data.meshes.new("altar_crystals")
bm.to_mesh(cmesh); bm.free()
cobj = bpy.data.objects.new("altar_crystals", cmesh)
bpy.context.collection.objects.link(cobj)
parts.append(cobj)

altar = join(parts, "Sol_Altar")
origin_bottom_center(altar); apply_transforms(altar)
register("Sol_Altar", material="Glacier", color_rgb=(228, 232, 232),
         note="Sol: oltarz matriarchy, stos ostrych slabow + krysztaly narozne.")
print("SOL_ALTAR_DONE:", export_fbx(altar, "Sol_Altar"))
