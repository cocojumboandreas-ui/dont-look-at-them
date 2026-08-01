# -*- coding: utf-8 -*-
"""
build_ochra_hut.py — Ochra kopuly-ule (beehive) w dwoch rozmiarach: L i S.

Wg referki ChatGPT (1): tarasowy kopiec obleplony kopulami adobe z malymi lukowymi
wejsciami. Powtarzalny budulec obozu — stawiany gesto na terenie Robloxa.

Technika (kit_common ma tylko box, wiec kopula lokalnie):
  - gorna polowa elipsoidy z uv-sphere (beehive = wyzsza niz polkula),
  - dno domkniete wachlarzem trojkatow do srodka -> manifold, bez ngonow bazy,
  - lukowe wejscie = boolean DIFFERENCE prostokatnym cutterem na froncie (-Y);
    globalny bevel zaokragla krawedzie otworu -> miekki luk.
Material+Color do manifestu; insert anchored z materialem.
"""
import sys
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib, kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa
import bpy, bmesh


def build_hut(name, R, HH, base_x, door_w, door_h, door_d=6.0):
    """Jedna gliniana kopula-ul z lukowym wejsciem. base_x rozsuwa je w scenie."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=R,
                                         location=(base_x, 0, 0))
    dome = bpy.context.active_object
    dome.name = name
    dome.scale = (1.0, 1.0, HH / R)             # rozciagnij w Z -> beehive
    bpy.ops.object.transform_apply(scale=True)

    me = dome.data
    bm = bmesh.new(); bm.from_mesh(me)
    # skasuj dolna polowe (world Z, bo obiekt przesuniety tylko w X)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if (dome.matrix_world @ v.co).z < -1e-4],
                     context='VERTS')
    # domknij dno JEDNYM n-gonem z petli brzegowej (rownika). Recznie budowany
    # wachlarz do wierzcholka-centrum potrafil zrobic sliver do zlego vertexa
    # (kopula wychodzila 18.8 zamiast 14 w X) -> contextual_create jest pewne.
    boundary = [e for e in bm.edges if len(e.link_faces) == 1]
    if boundary:
        bmesh.ops.contextual_create(bm, geom=boundary)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()

    # lukowe wejscie: boolean DIFFERENCE na froncie (-Y)
    cutter = box(name + "_cut", (door_w, door_d, door_h),
                 (base_x, -R + door_d * 0.5 - 0.5, door_h / 2.0))
    bpy.context.view_layer.objects.active = dome
    mod = dome.modifiers.new("door", 'BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.object = cutter
    try:
        mod.solver = 'EXACT'
    except Exception:
        pass
    bpy.ops.object.modifier_apply(modifier="door")
    bpy.data.objects.remove(cutter, do_unlink=True)

    bevel(dome, width=0.35, segments=2, angle_deg=30.0)
    origin_bottom_center(dome)
    apply_transforms(dome)
    return dome


reset_scene()

hut_l = build_hut("Ochra_Hut_L", R=7.0, HH=9.5, base_x=-12.0, door_w=4.0, door_h=6.0)
hut_s = build_hut("Ochra_Hut_S", R=5.0, HH=7.0, base_x=12.0, door_w=3.0, door_h=4.5)

for nm in ("Ochra_Hut_L", "Ochra_Hut_S"):
    register(nm, material="Sandstone", color_rgb=(205, 150, 85),
             note="Ochra: gliniana kopula-ul z lukowym wejsciem; budulec obozu.")

pL = export_fbx(hut_l, "Ochra_Hut_L")
pS = export_fbx(hut_s, "Ochra_Hut_S")
print("OCHRA_HUTS_DONE:", pL, "|", pS)
