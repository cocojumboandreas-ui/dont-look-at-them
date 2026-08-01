# -*- coding: utf-8 -*-
# build_helipad.py — auto-gen kit, 1:1 wzor build_bunker.py (box/join -> bevel -> origin -> apply -> register -> export)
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
_p.append(box("p0", size=(60, 60, 2), loc=(0, 0, 1)))
_o = join(_p, "Helipad_Slab")
bevel(_o, width=0.3, segments=2, angle_deg=40)
origin_bottom_center(_o)
apply_transforms(_o)
register("Helipad_Slab", material="Asphalt", color_rgb=(58, 56, 54))
export_fbx(_o, "Helipad_Slab")
print("DONE:", "Helipad_Slab")
