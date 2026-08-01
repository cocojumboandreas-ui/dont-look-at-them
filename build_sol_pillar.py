# -*- coding: utf-8 -*-
"""
build_sol_pillar.py — Sol_Salt_Pillar: fasetowana iglica solnego krysztalu.

Rodzina SOL (Heretycy): ostre, krystaliczne, przeciwienstwo oblej Ochry.
Krystalicznosc = GEOMETRIA (fasety), nie tekstura -> flat shading, ZERO smooth/bevel.
Sygnatura obozu: wysokie bialy krysztaly wyrastajace z solniska.

Ten mesh = jedna dominujaca iglica + 2 mniejsze u podstawy (naturalna druza),
~5 szer x ~17 wys. Duplikowany masowo + skalowany/obracany przy montazu = las krysztalow.
"""

import sys
import math

KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib
import kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa: bpy, bmesh, math, Vector, box, register, export_fbx, ...


def add_crystal(bm, cx, cy, base_r, top_r, shaft_h, tip_h, nsides, rot, z0=0.0):
    """Jeden fasetowany krysztal wzdluz +Z: pryzma (base_r->top_r) + ostry czubek.
    Dolny pierscien na z=z0 (>=0), czubek na z0+shaft_h+tip_h."""
    ring_b, ring_t = [], []
    for i in range(nsides):
        a = rot + 2.0 * math.pi * i / nsides
        ring_b.append(bm.verts.new((cx + base_r * math.cos(a),
                                     cy + base_r * math.sin(a), z0)))
    for i in range(nsides):
        a = rot + 2.0 * math.pi * i / nsides
        ring_t.append(bm.verts.new((cx + top_r * math.cos(a),
                                    cy + top_r * math.sin(a), z0 + shaft_h)))
    apex = bm.verts.new((cx, cy, z0 + shaft_h + tip_h))
    for i in range(nsides):
        j = (i + 1) % nsides
        bm.faces.new((ring_b[i], ring_b[j], ring_t[j], ring_t[i]))  # trzon
        bm.faces.new((ring_t[i], ring_t[j], apex))                  # czubek
    if z0 <= 0.001:
        bm.faces.new(list(reversed(ring_b)))                        # dno


reset_scene()

bm = bmesh.new()
# dominujaca iglica (lekko szescioboczna, delikatny zbieg ku gorze)
add_crystal(bm, 0.0, 0.0, base_r=2.1, top_r=1.45, shaft_h=12.0, tip_h=5.2, nsides=6, rot=0.0)
# dwie mlodsze druzy u podstawy, obrocone i przesuniete
add_crystal(bm, 2.3, 0.4, base_r=1.05, top_r=0.7, shaft_h=5.0, tip_h=2.6, nsides=5, rot=0.35, z0=0.0)
add_crystal(bm, -1.7, 1.2, base_r=0.85, top_r=0.55, shaft_h=7.2, tip_h=3.1, nsides=5, rot=0.8, z0=0.0)
bm.normal_update()

mesh = bpy.data.meshes.new("Sol_Salt_Pillar")
bm.to_mesh(mesh)
bm.free()
obj = bpy.data.objects.new("Sol_Salt_Pillar", mesh)
bpy.context.collection.objects.link(obj)

# ostre fasety: NIE wolamy bevel()/shade_smooth -> zostaja flat
origin_bottom_center(obj)
apply_transforms(obj)

register("Sol_Salt_Pillar", material="Glacier", color_rgb=(235, 235, 228),
         note="Sol: fasetowana iglica solna (druza). Flat-shaded, ostra. Duplikowana + skalowana.")

path = export_fbx(obj, "Sol_Salt_Pillar")
print("SOL_PILLAR_DONE:", path)
