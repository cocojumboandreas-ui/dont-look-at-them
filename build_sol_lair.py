# -*- coding: utf-8 -*-
"""
build_sol_lair.py — Sol_Lair_Entrance: ostry krystaliczny portal solny.

SOL = ostre fasety, przeciwienstwo oblej bramy Ochry. Portal to szpiczasty luk
(pointed arch): dwie masywne solne kolumny-jamby + dwie pochylone plyty schodzace
sie w wierzcholek, obsadzone krysztalami. Otwor miedzy jambami = wejscie (przy
insercie CollisionFidelity=PreciseConvexDecomposition, zeby luk nie zapchal sie kolizja).
Skala monumentalna ~26 szer x ~24 wys (jak brama Ochry, ale KANCIASTA).
"""

import sys
import math

KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib
import kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa
import mathutils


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

# --- baza / prog (plaska solna plyta)
parts.append(box("base", size=(26.0, 10.0, 2.0), loc=(0.0, 0.0, 1.0)))

# --- jamby (masywne kolumny po bokach otworu). Otwor ~11 szer.
# lekki zbieg: buduje z dwoch boxow (dolny szerszy, gorny wezszy) -> kanciasty taper
for sx in (-1, 1):
    x = sx * 8.5
    parts.append(box("jamb_lo_%d" % sx, size=(7.0, 9.0, 9.0), loc=(x, 0.0, 2.0 + 4.5)))
    parts.append(box("jamb_hi_%d" % sx, size=(5.2, 7.5, 6.0), loc=(x, 0.0, 2.0 + 9.0 + 3.0)))

# --- szpiczasty luk: dwie pochylone plyty schodzace sie w wierzcholek nad srodkiem
lintL = box("lintL", size=(3.4, 7.5, 13.0), loc=(0, 0, 0))
lintL.location = mathutils.Vector((-4.3, 0.0, 17.5))
lintL.rotation_euler = (0.0, math.radians(40.0), 0.0)   # gora do srodka
lintR = box("lintR", size=(3.4, 7.5, 13.0), loc=(0, 0, 0))
lintR.location = mathutils.Vector((4.3, 0.0, 17.5))
lintR.rotation_euler = (0.0, math.radians(-40.0), 0.0)
parts += [lintL, lintR]

# --- korona krysztalow: czubek + druzy na jambach
bm = bmesh.new()
add_crystal(bm, 0.0, 0.0, 2.0, 1.2, 4.0, 4.5, 6, 0.0, z0=21.5)      # centralny nad apexem
add_crystal(bm, -8.5, 1.0, 1.3, 0.8, 3.5, 3.0, 5, 0.4, z0=13.5)     # lewy jamb
add_crystal(bm, 8.5, -1.0, 1.3, 0.8, 3.5, 3.0, 5, 0.9, z0=13.5)     # prawy jamb
add_crystal(bm, -6.0, -3.0, 0.9, 0.5, 5.0, 2.5, 5, 0.2, z0=0.0)     # przyziemna druza L
add_crystal(bm, 7.2, 3.0, 0.9, 0.5, 4.2, 2.2, 5, 0.7, z0=0.0)       # przyziemna druza R
bm.normal_update()
cmesh = bpy.data.meshes.new("sol_shards")
bm.to_mesh(cmesh)
bm.free()
cobj = bpy.data.objects.new("sol_shards", cmesh)
bpy.context.collection.objects.link(cobj)
parts.append(cobj)

lair = join(parts, "Sol_Lair_Entrance")
# ostre fasety -> bez bevel/smooth
origin_bottom_center(lair)
apply_transforms(lair)

register("Sol_Lair_Entrance", material="Glacier", color_rgb=(235, 235, 228),
         note="Sol: ostry krystaliczny portal (pointed arch) z jambami + korona krysztalow. Otwor = wejscie; insert PreciseConvexDecomposition.")

path = export_fbx(lair, "Sol_Lair_Entrance")
print("SOL_LAIR_DONE:", path)
