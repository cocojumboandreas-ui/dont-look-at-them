# -*- coding: utf-8 -*-
"""build_popiol_totem.py — Popiol_Totem: zwęglony totem-idol z TWARZA + rogami.
Gruby zwęglony slup + rzezbiona maska (brew/oczy/nos/usta boolean) + rogi + poprzeczny
bal z wiszacymi maskami. Idol obozu Popiolu. ~7 szer x ~20 wys. Wegiel-czern (Slate)."""
import sys, math
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib, kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa
import bpy

reset_scene()
# SLUP (glowna kolumna) z rzezbiona twarza w gornej czesci
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 9.0))
post = bpy.context.active_object
post.scale = (5.2, 4.6, 18.0)   # slup 5.2x4.6x18 (z 0..18)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
FY = -2.3   # front (-Y)

def cut(name, loc, scale):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object; o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    m = post.modifiers.new(name, 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = o; m.solver = 'EXACT'
    bpy.context.view_layer.objects.active = post
    bpy.ops.object.modifier_apply(modifier=name)
    bpy.data.objects.remove(o, do_unlink=True)

cut("eyeL", (-1.3, FY+0.7, 13.5), (1.7, 1.8, 1.5))
cut("eyeR", (1.3, FY+0.7, 13.5), (1.7, 1.8, 1.5))
cut("mouth", (0.0, FY+0.7, 10.8), (2.8, 1.6, 1.6))

parts = [post]
parts.append(box("brow", size=(5.4, 1.6, 1.3), loc=(0.0, FY-0.2, 15.0)))
parts.append(box("nose", size=(1.4, 1.9, 3.6), loc=(0.0, FY-0.6, 12.4)))
# rogi na szczycie (skos w gore/boki)
import mathutils
for sx in (-1, 1):
    h = box("horn_%d" % sx, size=(0.9, 0.9, 5.0), loc=(0, 0, 0))
    h.location = mathutils.Vector((sx*2.0, 0.0, 19.0))
    h.rotation_euler = (0.0, math.radians(sx*32), 0.0)
    parts.append(h)
# poprzeczny bal z 2 wiszacymi maskami (male boxy)
parts.append(box("crossbeam", size=(11.0, 1.0, 1.0), loc=(0.0, FY-0.4, 7.0)))
for sx in (-1, 1):
    parts.append(box("mask_%d" % sx, size=(1.8, 0.5, 2.4), loc=(sx*4.2, FY-0.9, 5.2)))

totem = join(parts, "Popiol_Totem")
bevel(totem, width=0.08, segments=1, angle_deg=42)
origin_bottom_center(totem); apply_transforms(totem)
register("Popiol_Totem", material="Slate", color_rgb=(46, 42, 40),
         note="Popiol: zwęglony totem-idol z maska-twarza + rogi + wiszace maski. Idol obozu.")
print("POPIOL_TOTEM_DONE:", export_fbx(totem, "Popiol_Totem"))
