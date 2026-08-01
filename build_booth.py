# -*- coding: utf-8 -*-
# build_booth.py — auto-gen kit, 1:1 wzor build_bunker.py (box/join -> bevel -> origin -> apply -> register -> export)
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
_p.append(box("p0", size=(3, 3, 3), loc=(0, 0, 1.5)))
_p.append(box("p1", size=(3.3, 3.3, 0.4), loc=(0, 0, 6.2)))
_p.append(box("p2", size=(0.3, 0.3, 3), loc=(-1.35, -1.35, 4.5)))
_p.append(box("p3", size=(0.3, 0.3, 3), loc=(-1.35, 1.35, 4.5)))
_p.append(box("p4", size=(0.3, 0.3, 3), loc=(1.35, -1.35, 4.5)))
_p.append(box("p5", size=(0.3, 0.3, 3), loc=(1.35, 1.35, 4.5)))
_o = join(_p, "Booth_Body")
bevel(_o, width=0.12, segments=2, angle_deg=40)
origin_bottom_center(_o)
apply_transforms(_o)
register("Booth_Body", material="Metal", color_rgb=(80, 78, 74))
export_fbx(_o, "Booth_Body")
print("DONE:", "Booth_Body")

reset_scene()
_p = []
_p.append(box("p0", size=(2.8, 2.8, 3), loc=(0, 0, 4.5)))
_o = join(_p, "Booth_Glass")
bevel(_o, width=0.06, segments=2, angle_deg=50)
origin_bottom_center(_o)
apply_transforms(_o)
register("Booth_Glass", material="Glass", color_rgb=(120, 140, 150))
export_fbx(_o, "Booth_Glass")
print("DONE:", "Booth_Glass")
