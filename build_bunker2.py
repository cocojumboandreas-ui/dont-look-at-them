# -*- coding: utf-8 -*-
"""
build_bunker2.py — HERO v2: bunkier wjazdowy wg qa.png.
Battered pillars (skosne filary z przyporami u podstawy), pogrubiona rama wjazdu,
attyka dachu. Front = -Y (w Roblox +Z po fix). Wysokosc = Z. Study 1:1.
"""
import sys, bmesh
from mathutils import Vector
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib, kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa
import bpy

W, D, H = 48.0, 32.0, 22.0
OPEN_W, OPEN_H, BASE_H = 22.0, 16.0, 2.0
WALL_W = (W - OPEN_W) / 2.0
wall_cx = OPEN_W / 2.0 + WALL_W / 2.0
LINTEL_H = H - OPEN_H - BASE_H

def prism(name, profile, width_x, loc):
    """Trojkatny/wielokatny pryzmat: profil (y,z) wyciagniety wzdluz X."""
    bm = bmesh.new(); half = width_x / 2.0
    front = [bm.verts.new((-half, y, z)) for (y, z) in profile]
    back  = [bm.verts.new(( half, y, z)) for (y, z) in profile]
    bm.faces.new(front); bm.faces.new(list(reversed(back)))
    n = len(profile)
    for i in range(n):
        bm.faces.new([front[i], front[(i+1) % n], back[(i+1) % n], back[i]])
    bm.normal_update()
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = Vector(loc)
    bpy.context.collection.objects.link(o); return o

reset_scene()
parts = []
fy = -D / 2.0   # plaszczyzna frontu (-Y)

# fundament
parts.append(box("base", (W, D, BASE_H), (0, 0, BASE_H/2.0)))
# filary boczne
sz = BASE_H + (H - BASE_H)/2.0
parts.append(box("pL", (WALL_W, D, H-BASE_H), (-wall_cx, 0, sz)))
parts.append(box("pR", (WALL_W, D, H-BASE_H), ( wall_cx, 0, sz)))
# nadproze
parts.append(box("lintel", (OPEN_W + 2*0, D, LINTEL_H), (0, 0, H - LINTEL_H/2.0)))
# tylna sciana wneki
parts.append(box("back", (OPEN_W, 6.0, OPEN_H), (0, D/2.0 - 3.0, BASE_H + OPEN_H/2.0)))
# okap dachu
parts.append(box("roof", (W + 3.0, D + 3.0, 1.6), (0, 0, H + 0.8)))
# ATTYKA (niski murek na krawedzi dachu: front + boki)
rt = H + 1.6
parts.append(box("par_f", (W + 3.0, 1.6, 3.0), (0, -(D+3)/2.0 + 0.8, rt + 1.5)))
parts.append(box("par_L", (1.6, D + 3.0, 3.0), (-(W+3)/2.0 + 0.8, 0, rt + 1.5)))
parts.append(box("par_R", (1.6, D + 3.0, 3.0), ( (W+3)/2.0 - 0.8, 0, rt + 1.5)))
# PRZYPORY (battered) u podstawy filarow, na froncie
for sx in (-1, 1):
    profile = [(fy, 0.0), (fy - 5.0, 0.0), (fy, 12.0)]  # flara 5 w przod, 12 wys
    parts.append(prism("butt", profile, WALL_W - 1.0, (sx*wall_cx, 0, 0)))
# RAMA wjazdu: proud pilastry po bokach otworu
for sx in (-1, 1):
    parts.append(box("frm", (2.0, 2.0, OPEN_H + 1.0),
                     (sx*(OPEN_W/2.0 + 1.0), fy + 1.0, BASE_H + (OPEN_H+1)/2.0)))
# prog rama gora (nad otworem, proud)
parts.append(box("frm_top", (OPEN_W + 4.0, 2.0, 2.0), (0, fy + 1.0, BASE_H + OPEN_H + 1.0)))

shell = join(parts, "Bunker_Shell")
bevel(shell, width=0.5, segments=3, angle_deg=40.0)
origin_bottom_center(shell)
apply_transforms(shell)
register("Bunker_Shell", material="Concrete", color_rgb=(150, 146, 138),
         note="v2 battered portal + attyka; emblem w Studio.")
p = export_fbx(shell, "Bunker_Shell")
print("BUNKER2_DONE:", p)
