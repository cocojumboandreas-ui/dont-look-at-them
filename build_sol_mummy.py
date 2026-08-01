# -*- coding: utf-8 -*-
"""build_sol_mummy.py — Sol_Mummy_Niche: ostra nisza + stojaca owinieta mumia.
Endgame-zdjecie Soli. Nisza = szpiczasty luk (pointed arch) z tylna sciana i
bokami; w srodku pionowa zmumifikowana figura z opaskami. ~11 szer x ~17 wys.
Jeden mesh, jeden kolor (blada sol/bandaz) — mumia czyta sie forma."""
import sys, math
from mathutils import Vector
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib, kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa


def add_prism(bm, cx, cy, rb, rt, z0, z1, n, rot):
    rb_ring, rt_ring = [], []
    for i in range(n):
        a = rot + 2.0 * math.pi * i / n
        rb_ring.append(bm.verts.new((cx + rb * math.cos(a), cy + rb * math.sin(a), z0)))
    for i in range(n):
        a = rot + 2.0 * math.pi * i / n
        rt_ring.append(bm.verts.new((cx + rt * math.cos(a), cy + rt * math.sin(a), z1)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((rb_ring[i], rb_ring[j], rt_ring[j], rt_ring[i]))
    bm.faces.new(list(reversed(rb_ring)))
    bm.faces.new(rt_ring)


reset_scene()
parts = []
# nisza: prog + tylna sciana + boki
parts.append(box("base", size=(11.0, 7.0, 1.6), loc=(0.0, 0.0, 0.8)))
parts.append(box("back", size=(9.0, 1.8, 15.0), loc=(0.0, 2.6, 1.6 + 7.5)))
parts.append(box("sideL", size=(1.8, 6.6, 14.0), loc=(-4.1, 0.0, 1.6 + 7.0)))
parts.append(box("sideR", size=(1.8, 6.6, 14.0), loc=(4.1, 0.0, 1.6 + 7.0)))
# szpiczasty luk nad nisza
lintL = box("lintL", size=(2.2, 6.6, 9.0), loc=(0, 0, 0))
lintL.location = Vector((-2.7, 0.0, 15.8)); lintL.rotation_euler = (0.0, math.radians(43.0), 0.0)
lintR = box("lintR", size=(2.2, 6.6, 9.0), loc=(0, 0, 0))
lintR.location = Vector((2.7, 0.0, 15.8)); lintR.rotation_euler = (0.0, math.radians(-43.0), 0.0)
parts += [lintL, lintR]

# mumia: pionowa figura wysunieta do przodu (-Y), lekko zbieznie
bm = bmesh.new()
add_prism(bm, 0.0, -1.4, 1.5, 1.25, 1.6, 9.6, 6, 0.0)     # tulow
add_prism(bm, 0.0, -1.4, 1.05, 0.95, 9.6, 12.8, 6, math.radians(30))  # glowa
bm.normal_update()
mmesh = bpy.data.meshes.new("mummy")
bm.to_mesh(mmesh); bm.free()
mobj = bpy.data.objects.new("mummy", mmesh)
bpy.context.collection.objects.link(mobj)
parts.append(mobj)
# opaski-bandaze: cienkie boxy w poprzek tulowia
for zc in (3.2, 5.0, 6.8, 8.4):
    parts.append(box("wrap_%.0f" % (zc * 10), size=(3.2, 0.5, 0.55), loc=(0.0, -2.7, zc)))

niche = join(parts, "Sol_Mummy_Niche")
origin_bottom_center(niche); apply_transforms(niche)
register("Sol_Mummy_Niche", material="Glacier", color_rgb=(226, 220, 208),
         note="Sol: nisza z pointed-arch + stojaca owinieta mumia (opaski). Endgame-zdjecie.")
print("SOL_MUMMY_DONE:", export_fbx(niche, "Sol_Mummy_Niche"))
