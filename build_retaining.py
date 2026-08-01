# -*- coding: utf-8 -*-
# build_retaining.py — auto-gen kit, 1:1 wzor build_bunker.py (box/join -> bevel -> origin -> apply -> register -> export)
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
_p.append(box("p0", size=(14, 3, 8), loc=(0, 0, 4)))
_p.append(box("p1", size=(5, 3.6, 4), loc=(-3.5, 0.1, 2.2)))
_p.append(box("p2", size=(4.5, 3.6, 3.5), loc=(4, -0.1, 5.5)))
_p.append(box("p3", size=(6, 3.4, 2.5), loc=(0.5, 0.2, 7.2)))
_p.append(box("p4", size=(3, 3.6, 5), loc=(-5, 0, 3)))
_o = join(_p, "Retaining_Wall")
bevel(_o, width=0.5, segments=2, angle_deg=45)
origin_bottom_center(_o)
apply_transforms(_o)
register("Retaining_Wall", material="Slate", color_rgb=(86, 80, 74))
export_fbx(_o, "Retaining_Wall")
print("DONE:", "Retaining_Wall")
