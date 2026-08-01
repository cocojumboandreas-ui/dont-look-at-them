# -*- coding: utf-8 -*-
# build_crate_ammo.py — auto-gen kit, 1:1 wzor build_bunker.py (box/join -> bevel -> origin -> apply -> register -> export)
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
_p.append(box("p0", size=(6, 3, 3), loc=(0, 0, 1.5)))
_p.append(box("p1", size=(6.2, 3.2, 0.5), loc=(0, 0, 3.0)))
_p.append(box("p2", size=(0.5, 0.6, 0.8), loc=(0, -1.6, 2.2)))
_o = join(_p, "Crate_Ammo")
bevel(_o, width=0.15, segments=2, angle_deg=40)
origin_bottom_center(_o)
apply_transforms(_o)
register("Crate_Ammo", material="Metal", color_rgb=(74, 88, 54))
export_fbx(_o, "Crate_Ammo")
print("DONE:", "Crate_Ammo")
