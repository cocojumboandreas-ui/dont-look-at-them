# -*- coding: utf-8 -*-
"""
build_bunker.py — HERO ASSET: bunkier wjazdowy.

Dwie bryly (podzial na meshe == podzial na kolory):
  Bunker_Shell  -> beton, jasnoszary
  Bunker_Gate   -> metal ciemny, osobno bo TWEENuje w gore + pasy hazard (Decal)

Front bunkra patrzy w -Y (postac wchodzi od -Y). Grunt = Z 0, bryla rosnie w +Z.
Zbudowane z beveled-boxow LACZONYCH (bez booleanow) -> pewne wejscie do Studio.
Wszystko w studach 1:1.

Landmarki na dachu (budka, talerz, maszt, barierka, worki, skrzynie) NIE sa tu
zapieczone — to osobne kawalki kitu, ktore w scenie snapuje sie na dach.
Bunkier zostaje czysta, wielokrotnie uzywalna skorupa.
"""

import sys

# --- bootstrap
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"   # potwierdzone: kit zyje tutaj
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib
import kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa

# --- parametry (study) -----------------------------------------------------
W          = 44.0    # szerokosc bunkra  (X)
D          = 30.0    # glebokosc         (Y)
H          = 22.0    # wysokosc          (Z)
OPEN_W     = 22.0    # szerokosc wjazdu
OPEN_H     = 15.0    # wysokosc wjazdu (postac ~5 studow -> spokojnie przejdzie)
BASE_H     = 2.0     # fundament
BACK_TH    = 6.0     # grubosc tylnej sciany zamykajacej wneke
LINTEL_H   = H - OPEN_H - BASE_H     # nadproze nad wjazdem
WALL_W     = (W - OPEN_W) / 2.0      # szerokosc sciany bocznej po kazdej stronie

wall_cx = OPEN_W / 2.0 + WALL_W / 2.0   # srodek scian bocznych w X

reset_scene()

# --- SKORUPA ---------------------------------------------------------------
parts = []

# fundament / plyta podlogi wneki
parts.append(box("b_base", size=(W, D, BASE_H), loc=(0, 0, BASE_H / 2.0)))

# sciany boczne
side_z = BASE_H + (H - BASE_H) / 2.0
parts.append(box("b_left",  size=(WALL_W, D, H - BASE_H), loc=(-wall_cx, 0, side_z)))
parts.append(box("b_right", size=(WALL_W, D, H - BASE_H), loc=( wall_cx, 0, side_z)))

# nadproze nad wjazdem (pelna glebokosc -> jest tez dachem wneki)
parts.append(box("b_lintel", size=(OPEN_W, D, LINTEL_H),
                 loc=(0, 0, H - LINTEL_H / 2.0)))

# tylna sciana zamykajaca wneke (front to -Y, tyl to +Y)
parts.append(box("b_back", size=(OPEN_W, BACK_TH, OPEN_H),
                 loc=(0, D / 2.0 - BACK_TH / 2.0, BASE_H + OPEN_H / 2.0)))

# okap dachu (lekki nawis -> sylwetka bunkra, nie pudelka)
parts.append(box("b_roof", size=(W + 2.0, D + 2.0, 1.5), loc=(0, 0, H + 0.75)))

shell = join(parts, "Bunker_Shell")
bevel(shell, width=0.45, segments=2, angle_deg=35.0)
origin_bottom_center(shell)
apply_transforms(shell)

register("Bunker_Shell", material="Concrete", color_rgb=(161, 157, 150),
         note="Jasnoszary beton. Emblem nad wjazdem = Decal w Studio.")

# --- BRAMA (osobno) --------------------------------------------------------
GATE_W = OPEN_W - 0.6
GATE_H = OPEN_H - 0.3
gate_y = -(D / 2.0) + 2.0    # tuz w plaszczyznie wjazdu, po stronie -Y
gate = box("Bunker_Gate", size=(GATE_W, 1.2, GATE_H),
           loc=(0, gate_y, BASE_H + GATE_H / 2.0))
bevel(gate, width=0.15, segments=2, angle_deg=40.0)
origin_bottom_center(gate)   # origin u dolu -> TweenService podnosi ja o wlasna wysokosc
apply_transforms(gate)

register("Bunker_Gate", material="DiamondPlate", color_rgb=(74, 70, 64),
         texture="Pasy ostrzegawcze zolto-czarne (Decal na froncie, os -Y).",
         note="Osobny MeshPart. Podnosi sie w gore o GATE_H przez TweenService.")

# --- eksport (dwa osobne pliki = dwa MeshParty) ----------------------------
p1 = export_fbx(shell, "Bunker_Shell")
p2 = export_fbx(gate,  "Bunker_Gate")
print("BUNKER_DONE:", p1, "|", p2)
