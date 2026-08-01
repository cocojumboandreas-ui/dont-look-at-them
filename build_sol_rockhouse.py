# -*- coding: utf-8 -*-
"""build_sol_rockhouse.py — Sol_RockHouse: DUZY dom-skala z wydrazona DZIUPLA (jaskinia).
Bryla z fasetowanych chunkow soli/skaly (union kilku ico-sfer flat) + luk-wejscie
wydrazone w glab (boolean) = mieszkalna dziupla. Kanciasta, chunky, duza. ~20 szer x ~14 wys."""
import sys, math
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib, kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa
import bpy

reset_scene()

# ---- BRYLA SKALY: glowna ico-sfera (flat, fase+towana) + zrosniete chunki (union)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=9.5, location=(0, 0, 7.5))
rock = bpy.context.active_object
rock.name = "rock"
rock.scale = (1.05, 0.95, 0.82)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

def union_chunk(r, loc, rot=None):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r, location=loc)
    c = bpy.context.active_object
    if rot:
        c.rotation_euler = rot
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    m = rock.modifiers.new("u", 'BOOLEAN'); m.operation = 'UNION'; m.object = c; m.solver = 'EXACT'
    bpy.context.view_layer.objects.active = rock
    bpy.ops.object.modifier_apply(modifier="u")
    bpy.data.objects.remove(c, do_unlink=True)

union_chunk(5.6, (6.0, 2.0, 4.5))
union_chunk(4.8, (-5.5, -1.5, 9.0))
union_chunk(4.2, (2.5, -4.5, 3.6))

# ---- DZIUPLA: luk-wejscie wydrazone w glab (box + arch cylinder) -> DIFFERENCE
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -3.0, 4.6))
ent = bpy.context.active_object
ent.scale = (6.5, 15.0, 7.6)   # tunel w glab (-Y), wejscie ~6.5 szer x 7.6 wys
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=3.25, depth=15.0, location=(0, -3.0, 8.4),
                                    rotation=(math.radians(90), 0, 0))
arch = bpy.context.active_object
mu = ent.modifiers.new("u", 'BOOLEAN'); mu.operation = 'UNION'; mu.object = arch; mu.solver = 'EXACT'
bpy.context.view_layer.objects.active = ent
bpy.ops.object.modifier_apply(modifier="u")
bpy.data.objects.remove(arch, do_unlink=True)
md = rock.modifiers.new("d", 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = ent; md.solver = 'EXACT'
bpy.context.view_layer.objects.active = rock
bpy.ops.object.modifier_apply(modifier="d")
bpy.data.objects.remove(ent, do_unlink=True)

# flat = chunky skala (bez smooth)
rock.name = "Sol_RockHouse"
rock.data.name = "Sol_RockHouse"
origin_bottom_center(rock); apply_transforms(rock)
register("Sol_RockHouse", material="Glacier", color_rgb=(202, 210, 218),
         note="Sol: duzy dom-skala z wydrazona dziupla (luk-jaskinia). Fasetowany, chunky. Insert PreciseConvexDecomposition.")
print("SOL_ROCKHOUSE_DONE:", export_fbx(rock, "Sol_RockHouse"))
