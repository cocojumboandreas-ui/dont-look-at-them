# -*- coding: utf-8 -*-
# build_sat.py — auto-gen kit, 1:1 wzor build_bunker.py (box/join -> bevel -> origin -> apply -> register -> export)
import sys
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib, kit_common, math
importlib.reload(kit_common)
from kit_common import *  # noqa
from mathutils import Euler

reset_scene()
_p = []
_p.append(box("p0", size=(3, 3, 1), loc=(0, 0, 0.5)))
_p.append(box("p1", size=(1, 1, 5), loc=(0, 0, 3)))
_p.append(box("p2", size=(0.6, 2.5, 0.6), loc=(0, 1.0, 5.2)))
_b = box("p3", size=(10, 10, 0.8), loc=(0, 1.8, 7.2))
_b.rotation_euler = Euler((math.radians(-40),math.radians(0),math.radians(0)),"XYZ")
_p.append(_b)
_o = join(_p, "Sat_Dish")
bevel(_o, width=0.5, segments=2, angle_deg=50)
origin_bottom_center(_o)
apply_transforms(_o)
register("Sat_Dish", material="Metal", color_rgb=(210, 208, 204))
export_fbx(_o, "Sat_Dish")
print("DONE:", "Sat_Dish")
