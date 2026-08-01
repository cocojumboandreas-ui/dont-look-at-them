# -*- coding: utf-8 -*-
"""
build_ochra_pole.py — Ochra_Palisade_Pole: drewniany pal palisady, zaostrzony u
gory. Ustawiany masowo w pierscien wokol obozu; na kazdym siada czaszka.
"""
import sys
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib, kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa
import bpy

RAD, H, TIP = 0.9, 13.0, 2.6

reset_scene()
bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=RAD, depth=H, location=(0, 0, H / 2.0))
shaft = bpy.context.active_object
shaft.name = "Ochra_Palisade_Pole"
# zaostrzony czubek (stozek)
bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=RAD, radius2=0.0, depth=TIP, location=(0, 0, H + TIP / 2.0))
tip = bpy.context.active_object
tip.name = "pole_tip"

pole = join([shaft, tip], "Ochra_Palisade_Pole")
bevel(pole, width=0.1, segments=1, angle_deg=40.0)
origin_bottom_center(pole)
apply_transforms(pole)

register("Ochra_Palisade_Pole", material="Wood", color_rgb=(96, 64, 38),
         note="Ochra: drewniany pal palisady, zaostrzony; masowo w pierscien.")
p = export_fbx(pole, "Ochra_Palisade_Pole")
print("OCHRA_POLE_DONE:", p)
