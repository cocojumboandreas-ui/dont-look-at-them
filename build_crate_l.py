# -*- coding: utf-8 -*-
# build_crate_l.py — auto-gen kit, 1:1 wzor build_bunker.py (box/join -> bevel -> origin -> apply -> register -> export)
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
_p.append(box("p0", size=(8, 6, 5), loc=(0, 0, 2.5)))
_p.append(box("p1", size=(8.3, 6.3, 0.4), loc=(0, 0, 4.7)))
_p.append(box("p2", size=(8.3, 6.3, 0.4), loc=(0, 0, 0.3)))
_p.append(box("p3", size=(0.5, 0.5, 5), loc=(-3.75, -2.75, 2.5)))
_p.append(box("p4", size=(0.5, 0.5, 5), loc=(-3.75, 2.75, 2.5)))
_p.append(box("p5", size=(0.5, 0.5, 5), loc=(3.75, -2.75, 2.5)))
_p.append(box("p6", size=(0.5, 0.5, 5), loc=(3.75, 2.75, 2.5)))
_o = join(_p, "Crate_Wood_L")
bevel(_o, width=0.18, segments=2, angle_deg=35)
origin_bottom_center(_o)
apply_transforms(_o)
register("Crate_Wood_L", material="Wood", color_rgb=(110, 78, 44))
export_fbx(_o, "Crate_Wood_L")
print("DONE:", "Crate_Wood_L")
