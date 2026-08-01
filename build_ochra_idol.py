# -*- coding: utf-8 -*-
"""
build_ochra_idol.py — Ochra_Idol: monumentalny bozek. v2: LITY obelisk (gorny
korpus >= szerokosc glowy, zeby od frontu NIE bylo przeswitu przy szyi -> rzezba
nie wyglada "otwarta"). Cokol -> korpus -> wielka maska (oczodoly + usta) + korona
kolcow. Front = -Y. Skalowany na wielki w gorze.
"""
import sys, math
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib, kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa
import bpy


def sphere(name, r, loc, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=r, location=loc)
    o = bpy.context.active_object; o.name = name; o.scale = scale
    bpy.ops.object.transform_apply(scale=True); return o


def cone(name, r, h, loc):
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=r, radius2=0.0, depth=h, location=loc)
    o = bpy.context.active_object; o.name = name; return o


def diff(t, c):
    bpy.context.view_layer.objects.active = t
    m = t.modifiers.new("d", 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = c
    try:
        m.solver = 'EXACT'
    except Exception:
        pass
    bpy.ops.object.modifier_apply(modifier="d"); bpy.data.objects.remove(c, do_unlink=True)


reset_scene()

# cokol + LITY korpus (korpus 14 szer = szerokosc glowy -> brak przeswitu przy szyi)
b1 = box("p1", (17.0, 17.0, 10.0), (0, 0, 5.0))     # 0..10
b2 = box("p2", (14.0, 14.0, 17.0), (0, 0, 18.0))    # 9.5..26.5, szer 14

# glowa/maska (solid); booleany na czystej kuli PRZED join
head = sphere("head", 7.0, (0, 0, 29.5), scale=(1.0, 0.9, 1.15))  # r14, dol ~21 (nachodzi na korpus)
diff(head, sphere("eL", 1.8, (-2.8, -6.0, 31.0)))
diff(head, sphere("eR", 1.8, (2.8, -6.0, 31.0)))
diff(head, box("mouth", (6.2, 3.4, 1.8), (0, -6.0, 25.0)))

# korona kolcow na szczycie glowy
crown = []
N = 9
for i in range(N):
    a = (i / N) * 2.0 * math.pi
    crown.append(cone("ray%d" % i, 1.1, 7.5, (math.cos(a) * 4.6, math.sin(a) * 4.6, 37.0)))
crown.append(cone("rayTop", 1.4, 8.5, (0, 0, 39.0)))

idol = join([b1, b2, head] + crown, "Ochra_Idol")
bevel(idol, width=0.25, segments=1, angle_deg=40.0)
origin_bottom_center(idol)
apply_transforms(idol)

register("Ochra_Idol", material="Sandstone", color_rgb=(182, 118, 58),
         note="Ochra: lity bozek-obelisk (maska + korona); brak przeswitu przy szyi.")
p = export_fbx(idol, "Ochra_Idol")
print("OCHRA_IDOL_DONE:", p)
