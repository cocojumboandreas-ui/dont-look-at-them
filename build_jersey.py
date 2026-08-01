# -*- coding: utf-8 -*-
"""
build_jersey.py — Jersey_Barrier: betonowa bariera drogowa, profil trapezowy.
12x2x4 (X dlugosc, Y grubosc, Z wysokosc). Concrete (150,147,140). 1 mesh.
"""
import sys
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib
import kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa

reset_scene()

# profil trapezowy: szeroka baza -> zwezenie ku gorze (stackowane pasy)
parts = []
parts.append(box("j_base", size=(12.0, 2.0, 1.0),  loc=(0, 0, 0.5)))
parts.append(box("j_mid",  size=(12.0, 1.4, 1.5),  loc=(0, 0, 1.75)))
parts.append(box("j_top",  size=(12.0, 1.0, 1.5),  loc=(0, 0, 3.25)))

bar = join(parts, "Jersey_Barrier")
bevel(bar, width=0.2, segments=2, angle_deg=40.0)
origin_bottom_center(bar)
apply_transforms(bar)

register("Jersey_Barrier", material="Concrete", color_rgb=(150, 147, 140),
         note="Bariera drogowa, profil trapezowy.")

p = export_fbx(bar, "Jersey_Barrier")
print("JERSEY_DONE:", p)
