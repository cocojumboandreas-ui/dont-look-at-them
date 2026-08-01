# -*- coding: utf-8 -*-
"""build_sol_idol.py — Sol_Idol v4: WIELKA siedzaca matriarchini z DUZA MASKA-TWARZA.
Dominujaca glowa (jak maska idola Ochry): glebokie oczodoly, wydatny nos, brew, usta.
Nizsze oparcie tronu (glowa gora nad nim, na tle nieba). Ciemniejszy chlodny odcien
(cienie twarzy czytelne). ~19 szer x ~30 wys."""
import sys, math
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib, kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa
import bpy, bmesh


def add_crystal(bm, cx, cy, br, tr, sh, th, ns, rot, z0):
    b = [bm.verts.new((cx+br*math.cos(rot+2*math.pi*i/ns), cy+br*math.sin(rot+2*math.pi*i/ns), z0)) for i in range(ns)]
    t = [bm.verts.new((cx+tr*math.cos(rot+2*math.pi*i/ns), cy+tr*math.sin(rot+2*math.pi*i/ns), z0+sh)) for i in range(ns)]
    ap = bm.verts.new((cx, cy, z0+sh+th))
    for i in range(ns):
        j = (i+1) % ns; bm.faces.new((b[i], b[j], t[j], t[i])); bm.faces.new((t[i], t[j], ap))


def add_prism(bm, cx, cy, rb, rt, z0, z1, n, rot):
    a0 = [bm.verts.new((cx+rb*math.cos(rot+2*math.pi*i/n), cy+rb*math.sin(rot+2*math.pi*i/n), z0)) for i in range(n)]
    a1 = [bm.verts.new((cx+rt*math.cos(rot+2*math.pi*i/n), cy+rt*math.sin(rot+2*math.pi*i/n), z1)) for i in range(n)]
    for i in range(n):
        j = (i+1) % n; bm.faces.new((a0[i], a0[j], a1[j], a1[i]))
    bm.faces.new(list(reversed(a0))); bm.faces.new(a1)


reset_scene()

# ==== DUZA GLOWA (box) z=16..25, ~8 szer x 6 gleb x 9 wys, srodek z=20.5
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.6, 20.5))
head = bpy.context.active_object
head.scale = (8.0, 6.0, 9.0)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
FY = 0.6 - 3.0   # front glowy (-Y) ~ y=-2.4

def cut(name, loc, scale):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object; o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    m = head.modifiers.new(name, 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = o; m.solver = 'EXACT'
    bpy.context.view_layer.objects.active = head
    bpy.ops.object.modifier_apply(modifier=name)
    bpy.data.objects.remove(o, do_unlink=True)

# glebokie oczodoly (duze), usta
cut("eyeL", (-2.1, FY+1.2, 21.6), (2.6, 2.6, 2.0))
cut("eyeR", (2.1, FY+1.2, 21.6), (2.6, 2.6, 2.0))
cut("mouth", (0.0, FY+1.0, 18.0), (4.0, 2.0, 1.2))

parts = [head]
# brew (mocny daszek nad oczami), nos (duzy wedge w dol), kosci policzkowe
parts.append(box("brow", size=(8.2, 1.8, 1.6), loc=(0.0, FY-0.3, 23.2)))
parts.append(box("nose", size=(1.8, 2.6, 5.0), loc=(0.0, FY-1.0, 19.6)))
parts.append(box("jaw", size=(6.5, 5.5, 2.2), loc=(0.0, 0.2, 16.4)))   # szczeka/podbrodek

# ==== CIALO / SZYJA
bm = bmesh.new()
add_prism(bm, 0.0, 1.7, 5.1, 3.6, 7.0, 16.5, 8, math.pi/8)   # tulow -> szyja pod glowe
bm.normal_update()
cm = bpy.data.meshes.new("torso"); bm.to_mesh(cm); bm.free()
torso = bpy.data.objects.new("torso", cm); bpy.context.collection.objects.link(torso)
parts.append(torso)

# ==== KORONA na czubku glowy (z=25)
bm2 = bmesh.new()
for k in range(5):
    off = (k-2)*1.6
    add_crystal(bm2, off, 0.6, 0.7, 0.4, 3.6 + (3.0 if k == 2 else 0.0), 2.8, 5, k*0.6, 25.0)
bm2.normal_update()
cm2 = bpy.data.meshes.new("crown"); bm2.to_mesh(cm2); bm2.free()
crown = bpy.data.objects.new("crown", cm2); bpy.context.collection.objects.link(crown)
parts.append(crown)

# ==== TRON (nizsze oparcie: do z~15, ponizej glowy)
parts.append(box("tbase", size=(19.0, 16.0, 3.4), loc=(0.0, 1.2, 1.7)))
parts.append(box("seat", size=(13.0, 11.0, 2.2), loc=(0.0, -0.5, 4.5)))
parts.append(box("back", size=(15.5, 3.2, 13.0), loc=(0.0, 6.2, 4.0 + 6.5)))
parts.append(box("armL", size=(2.8, 11.0, 6.0), loc=(-7.2, -0.5, 7.0)))
parts.append(box("armR", size=(2.8, 11.0, 6.0), loc=(7.2, -0.5, 7.0)))
parts.append(box("lap", size=(10.0, 9.0, 3.4), loc=(0.0, -3.2, 7.4)))
parts.append(box("handL", size=(2.4, 6.5, 2.4), loc=(-5.2, -3.0, 8.2)))
parts.append(box("handR", size=(2.4, 6.5, 2.4), loc=(5.2, -3.0, 8.2)))

idol = join(parts, "Sol_Idol")
origin_bottom_center(idol); apply_transforms(idol)
register("Sol_Idol", material="Glacier", color_rgb=(182, 194, 210),
         note="Sol: WIELKA siedzaca matriarchini z duza maska-twarza (oczodoly/nos/brew/usta) + korona. Ciemniejszy chlodny.")
print("SOL_IDOL_DONE:", export_fbx(idol, "Sol_Idol"))
