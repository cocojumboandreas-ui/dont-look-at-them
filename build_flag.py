# -*- coding: utf-8 -*-
# build_flag.py — auto-gen kit, 1:1 wzor build_bunker.py (box/join -> bevel -> origin -> apply -> register -> export)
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
_p.append(box("p0", size=(1.5, 1.5, 0.6), loc=(0, 0, 0.3)))
_p.append(box("p1", size=(0.6, 0.6, 30), loc=(0, 0, 15.3)))
_o = join(_p, "Flag_Pole")
bevel(_o, width=0.1, segments=2, angle_deg=40)
origin_bottom_center(_o)
apply_transforms(_o)
register("Flag_Pole", material="Metal", color_rgb=(90, 88, 84))
export_fbx(_o, "Flag_Pole")
print("DONE:", "Flag_Pole")

reset_scene()
_p = []
_p.append(box("p0", size=(8, 0.2, 5), loc=(4.3, 0, 27)))
_o = join(_p, "Flag_Cloth")
bevel(_o, width=0.05, segments=2, angle_deg=60)
origin_bottom_center(_o)
apply_transforms(_o)
register("Flag_Cloth", material="Fabric", color_rgb=(30, 30, 30))
export_fbx(_o, "Flag_Cloth")
print("DONE:", "Flag_Cloth")
