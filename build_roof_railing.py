# -*- coding: utf-8 -*-
# build_roof_railing.py — auto-gen kit, 1:1 wzor build_bunker.py (box/join -> bevel -> origin -> apply -> register -> export)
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
_p.append(box("p0", size=(10, 0.4, 0.25), loc=(0, 0, 0.12)))
_p.append(box("p1", size=(10, 0.35, 0.3), loc=(0, 0, 3.7)))
_p.append(box("p2", size=(10, 0.28, 0.22), loc=(0, 0, 1.9)))
_p.append(box("p3", size=(0.3, 0.3, 4), loc=(-4.7, 0, 2)))
_p.append(box("p4", size=(0.3, 0.3, 4), loc=(-2.82, 0, 2)))
_p.append(box("p5", size=(0.3, 0.3, 4), loc=(-0.94, 0, 2)))
_p.append(box("p6", size=(0.3, 0.3, 4), loc=(0.94, 0, 2)))
_p.append(box("p7", size=(0.3, 0.3, 4), loc=(2.82, 0, 2)))
_p.append(box("p8", size=(0.3, 0.3, 4), loc=(4.7, 0, 2)))
_o = join(_p, "Roof_Railing")
bevel(_o, width=0.08, segments=2, angle_deg=40)
origin_bottom_center(_o)
apply_transforms(_o)
register("Roof_Railing", material="Metal", color_rgb=(70, 68, 64))
export_fbx(_o, "Roof_Railing")
print("DONE:", "Roof_Railing")
