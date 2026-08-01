# -*- coding: utf-8 -*-
# build_crate_s.py — auto-gen kit, 1:1 wzor build_bunker.py (box/join -> bevel -> origin -> apply -> register -> export)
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
_p.append(box("p0", size=(5, 4, 4), loc=(0, 0, 2)))
_p.append(box("p1", size=(5.2, 4.2, 0.35), loc=(0, 0, 3.8)))
_p.append(box("p2", size=(5.2, 4.2, 0.35), loc=(0, 0, 0.2)))
_p.append(box("p3", size=(0.4, 0.4, 4), loc=(-2.3, -1.8, 2.0)))
_p.append(box("p4", size=(0.4, 0.4, 4), loc=(-2.3, 1.8, 2.0)))
_p.append(box("p5", size=(0.4, 0.4, 4), loc=(2.3, -1.8, 2.0)))
_p.append(box("p6", size=(0.4, 0.4, 4), loc=(2.3, 1.8, 2.0)))
_o = join(_p, "Crate_Wood_S")
bevel(_o, width=0.15, segments=2, angle_deg=35)
origin_bottom_center(_o)
apply_transforms(_o)
register("Crate_Wood_S", material="Wood", color_rgb=(120, 85, 50))
export_fbx(_o, "Crate_Wood_S")
print("DONE:", "Crate_Wood_S")
