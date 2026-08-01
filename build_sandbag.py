# -*- coding: utf-8 -*-
# build_sandbag.py — auto-gen kit, 1:1 wzor build_bunker.py (box/join -> bevel -> origin -> apply -> register -> export)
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
_p.append(box("p0", size=(2.2, 1.5, 1.0), loc=(-2.2, 0, 0.5)))
_p.append(box("p1", size=(2.2, 1.5, 1.0), loc=(-2.2, 1.4, 0.5)))
_p.append(box("p2", size=(2.2, 1.5, 1.0), loc=(0, 0, 0.5)))
_p.append(box("p3", size=(2.2, 1.5, 1.0), loc=(0, 1.4, 0.5)))
_p.append(box("p4", size=(2.2, 1.5, 1.0), loc=(2.2, 0, 0.5)))
_p.append(box("p5", size=(2.2, 1.5, 1.0), loc=(2.2, 1.4, 0.5)))
_p.append(box("p6", size=(2.2, 1.5, 1.0), loc=(-1.1, 0.7, 1.35)))
_p.append(box("p7", size=(2.2, 1.5, 1.0), loc=(1.1, 0.7, 1.35)))
_p.append(box("p8", size=(2.2, 1.5, 1.0), loc=(0, 0.7, 2.2)))
_o = join(_p, "Sandbag_Stack")
bevel(_o, width=0.45, segments=2, angle_deg=50)
origin_bottom_center(_o)
apply_transforms(_o)
register("Sandbag_Stack", material="Sand", color_rgb=(188, 170, 120))
export_fbx(_o, "Sandbag_Stack")
print("DONE:", "Sandbag_Stack")
