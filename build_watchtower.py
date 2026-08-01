# -*- coding: utf-8 -*-
# build_watchtower.py — auto-gen kit, 1:1 wzor build_bunker.py (box/join -> bevel -> origin -> apply -> register -> export)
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
_p.append(box("p0", size=(0.8, 0.8, 20), loc=(-4, -4, 10)))
_p.append(box("p1", size=(0.8, 0.8, 20), loc=(-4, 4, 10)))
_p.append(box("p2", size=(0.8, 0.8, 20), loc=(4, -4, 10)))
_p.append(box("p3", size=(0.8, 0.8, 20), loc=(4, 4, 10)))
_p.append(box("p4", size=(11, 11, 1), loc=(0, 0, 20.5)))
_p.append(box("p5", size=(11, 0.3, 1.2), loc=(0, 5.35, 21.6)))
_p.append(box("p6", size=(11, 0.3, 1.2), loc=(0, -5.35, 21.6)))
_p.append(box("p7", size=(0.3, 11, 1.2), loc=(5.35, 0, 21.6)))
_p.append(box("p8", size=(0.3, 11, 1.2), loc=(-5.35, 0, 21.6)))
_p.append(box("p9", size=(9, 0.4, 0.4), loc=(0, 4, 10)))
_p.append(box("p10", size=(9, 0.4, 0.4), loc=(0, -4, 10)))
_p.append(box("p11", size=(0.4, 9, 0.4), loc=(4, 0, 10)))
_p.append(box("p12", size=(0.4, 9, 0.4), loc=(-4, 0, 10)))
_o = join(_p, "Watchtower_Body")
bevel(_o, width=0.15, segments=2, angle_deg=35)
origin_bottom_center(_o)
apply_transforms(_o)
register("Watchtower_Body", material="Wood", color_rgb=(96, 86, 60))
export_fbx(_o, "Watchtower_Body")
print("DONE:", "Watchtower_Body")

reset_scene()
_p = []
_p.append(box("p0", size=(13, 13, 0.8), loc=(0, 0, 0.4)))
_p.append(box("p1", size=(9, 9, 1.3), loc=(0, 0, 1.4)))
_o = join(_p, "Watchtower_Roof")
bevel(_o, width=0.12, segments=2, angle_deg=40)
origin_bottom_center(_o)
apply_transforms(_o)
register("Watchtower_Roof", material="Metal", color_rgb=(70, 72, 58))
export_fbx(_o, "Watchtower_Roof")
print("DONE:", "Watchtower_Roof")
