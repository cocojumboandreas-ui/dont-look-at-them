# -*- coding: utf-8 -*-
# build_lamp.py — auto-gen kit, 1:1 wzor build_bunker.py (box/join -> bevel -> origin -> apply -> register -> export)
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
_p.append(box("p0", size=(2, 2, 0.6), loc=(0, 0, 0.3)))
_p.append(box("p1", size=(1.0, 1.0, 16), loc=(0, 0, 8)))
_p.append(box("p2", size=(0.6, 3.0, 0.5), loc=(0, 1.3, 15.6)))
_p.append(box("p3", size=(2.4, 2.2, 1.0), loc=(0, 2.5, 15.3)))
_o = join(_p, "Lamp_Post")
bevel(_o, width=0.14, segments=2, angle_deg=35)
origin_bottom_center(_o)
apply_transforms(_o)
register("Lamp_Post", material="Metal", color_rgb=(58, 56, 52))
export_fbx(_o, "Lamp_Post")
print("DONE:", "Lamp_Post")
