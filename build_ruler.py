# -*- coding: utf-8 -*-
"""
build_ruler.py — Scale_Ruler: szescian 10x10x10 studow.

Wgrywasz go PIERWSZY. W Studio jego Size od razu pokazuje mnoznik importu:
  Size == (10,10,10)  -> skala OK, mozesz wgrywac reszte kitu.
  Size == (1000,...)  -> mnoznik x100, cos z global_scale nie gra.
  Size przyciete do 2048 -> masz mnoznik i geometria juz jest zjedzona.
Nie mierz skali na przycietym modelu — od tego jest ta linijka.
"""

import sys

# --- bootstrap: znajdz kit_common niezaleznie od tego, ze most exec'uje string
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"   # potwierdzone: kit zyje tutaj
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib
import kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa

reset_scene()
cube = box("Scale_Ruler", size=(10.0, 10.0, 10.0), loc=(0.0, 0.0, 5.0))
origin_bottom_center(cube)
apply_transforms(cube)

register("Scale_Ruler", material="SmoothPlastic", color_rgb=(255, 0, 128),
         note="Linijka skali: w Studio Size musi wyjsc dokladnie 10x10x10.")

path = export_fbx(cube, "Scale_Ruler")
print("RULER_DONE:", path)
