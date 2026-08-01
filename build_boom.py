# -*- coding: utf-8 -*-
# build_boom.py — auto-gen kit, 1:1 wzor build_bunker.py (box/join -> bevel -> origin -> apply -> register -> export)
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
_p.append(box("p0", size=(3, 3, 5), loc=(0, 0, 2.5)))
_p.append(box("p1", size=(2.2, 2.2, 1), loc=(0, 0, 5.3)))
_o = join(_p, "Barrier_Base")
bevel(_o, width=0.15, segments=2, angle_deg=40)
origin_bottom_center(_o)
apply_transforms(_o)
register("Barrier_Base", material="Metal", color_rgb=(70, 68, 64))
export_fbx(_o, "Barrier_Base")
print("DONE:", "Barrier_Base")

reset_scene()
_p = []
_p.append(box("p0", size=(20, 0.6, 0.6), loc=(0, 0, 0)))
_o = join(_p, "Barrier_Arm")
bevel(_o, width=0.1, segments=2, angle_deg=40)
origin_bottom_center(_o)
apply_transforms(_o)
register("Barrier_Arm", material="Metal", color_rgb=(230, 230, 230))
export_fbx(_o, "Barrier_Arm")
print("DONE:", "Barrier_Arm")
