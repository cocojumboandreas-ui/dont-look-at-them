# -*- coding: utf-8 -*-
"""
kit_common.py — wspolny szkielet kitu bazy wojskowej (Blender bpy).

Zasady, ktore ten modul egzekwuje ZA CIEBIE (zeby nie powtorzyc min z lasu/heli):
  1) 1 jednostka Blendera == 1 stud Roblox. Eksport FBX z global_scale=0.01
     kasuje niezgodnosc cm/m. Modelujesz wprost w studach.
  2) Bevel modifier = ten "mid-poly stylized" highlight na krawedziach.
     To on robi styl, nie polycount.
  3) Podzial na meshe == podzial na kolory (lekcja z kit_heli). Kazdy
     eksportowany obiekt = osobny MeshPart. Material+Color trzymamy w
     manifest.json i ustawiamy po stronie Studio jednym przebiegiem Luau.
  4) Origin kazdego kawalka na SRODKU-DOLE -> pivot w Roblox siada na ziemi.

Modul importuja skrypty budujace (build_*.py). Sam sie lokalizuje przez __file__,
wiec OUT_DIR zawsze wychodzi obok tego pliku.
"""

import bpy
import bmesh
import json
import math
import os
from mathutils import Vector

# --- lokalizacja i wyjscie -------------------------------------------------
# __file__ jest zdefiniowane, bo ten plik jest IMPORTOWANY jako modul
# (a nie exec'owany jako string przez most).
KIT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(KIT_DIR, "out")
MANIFEST = os.path.join(OUT_DIR, "manifest.json")

# 1 jednostka == 1 stud. To jest caly sens linijki skali.
EXPORT_SCALE = 0.01


def _ensure_out():
    if not os.path.isdir(OUT_DIR):
        os.makedirs(OUT_DIR)


# --- scena -----------------------------------------------------------------
def reset_scene():
    """Czysta scena: usun wszystkie obiekty i osierocone dane mesh."""
    if bpy.context.object and bpy.context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for block in list(bpy.data.meshes):
        if block.users == 0:
            bpy.data.meshes.remove(block)


# --- prymitywy -------------------------------------------------------------
def box(name, size, loc=(0.0, 0.0, 0.0)):
    """
    Prostopadloscian o srodku w loc i wymiarach size=(x,y,z) w studach.
    Zwraca obiekt. Buduje przez bmesh (deterministycznie, bez ops).
    """
    sx, sy, sz = (s / 2.0 for s in size)
    bm = bmesh.new()
    verts = [
        bm.verts.new((-sx, -sy, -sz)), bm.verts.new((sx, -sy, -sz)),
        bm.verts.new((sx, sy, -sz)),   bm.verts.new((-sx, sy, -sz)),
        bm.verts.new((-sx, -sy, sz)),  bm.verts.new((sx, -sy, sz)),
        bm.verts.new((sx, sy, sz)),    bm.verts.new((-sx, sy, sz)),
    ]
    faces = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1),
             (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    for f in faces:
        bm.faces.new([verts[i] for i in f])
    bm.normal_update()

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(loc)
    bpy.context.collection.objects.link(obj)
    return obj


def join(objects, name):
    """Zlacz liste obiektow w jeden i nadaj nazwe. Zwraca zlaczony obiekt."""
    objects = [o for o in objects if o is not None]
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.join()
    joined = bpy.context.view_layer.objects.active
    joined.name = name
    joined.data.name = name
    return joined


# --- wykonczenie -----------------------------------------------------------
def bevel(obj, width=0.35, segments=2, angle_deg=35.0):
    """
    Mid-poly highlight krawedzi. Ograniczony katem, zeby nie faziowal
    plaskich scian. Modifier aplikowany od razu (determinizm vert count).
    """
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)

    m = obj.modifiers.new(name="Bevel", type='BEVEL')
    m.width = width
    m.segments = segments
    m.limit_method = 'ANGLE'
    m.angle_limit = math.radians(angle_deg)
    m.harden_normals = True
    _apply_modifier(obj, "Bevel")

    # Blender 4.1+/5.x: mesh.use_auto_smooth USUNIETE. Auto-smooth to teraz
    # operator (dodaje modifier "Smooth by Angle"), wolany PO apply bevela.
    bpy.ops.object.shade_smooth()
    bpy.ops.object.shade_auto_smooth(angle=math.radians(60.0))


def _apply_modifier(obj, mod_name):
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod_name)


def origin_bottom_center(obj):
    """Origin na srodku-dole bryly -> pivot w Roblox siada na gruncie."""
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    # policz najnizszy Z w world-space
    zs = [(obj.matrix_world @ v.co).z for v in obj.data.vertices]
    xs = [(obj.matrix_world @ v.co).x for v in obj.data.vertices]
    ys = [(obj.matrix_world @ v.co).y for v in obj.data.vertices]
    cx = (min(xs) + max(xs)) / 2.0
    cy = (min(ys) + max(ys)) / 2.0
    cz = min(zs)
    bpy.context.scene.cursor.location = Vector((cx, cy, cz))
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    bpy.context.scene.cursor.location = Vector((0.0, 0.0, 0.0))


def apply_transforms(obj):
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)


# --- manifest kolorow ------------------------------------------------------
def _load_manifest():
    _ensure_out()
    if os.path.isfile(MANIFEST):
        with open(MANIFEST, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def register(mesh_name, material, color_rgb, texture=None, note=None):
    """
    Zapisz do manifestu: nazwa MeshPart -> Material Roblox + Color(0..255).
    texture: opcjonalny opis decala do rzucenia w Studio (np. pasy hazard).
    """
    data = _load_manifest()
    entry = {"material": material, "color": list(color_rgb)}
    if texture:
        entry["texture"] = texture
    if note:
        entry["note"] = note
    data[mesh_name] = entry
    _ensure_out()
    with open(MANIFEST, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# --- eksport ---------------------------------------------------------------
def export_fbx(objects, out_name):
    """
    Eksportuj podane obiekty do out/<out_name>.fbx.
    global_scale=0.01 -> Roblox czyta jednostki jako study.
    Osie: Blender Z-up -> Roblox Y-up (axis_up='Y', axis_forward='-Z').
    Zwraca sciezke pliku. NIE polega na RESULT mostu — plik jest dowodem.
    """
    if not isinstance(objects, (list, tuple)):
        objects = [objects]
    _ensure_out()
    path = os.path.join(OUT_DIR, out_name + ".fbx")

    # Normalne ZAWSZE na zewnatrz. Roblox renderuje jednostronnie: sciana z
    # normalna do srodka jest niewidzialna z zewnatrz -> model wyglada na
    # otwarty/przezroczysty. Recalc-outside domyka kazdy mesh przed eksportem.
    for o in objects:
        if getattr(o, "type", None) != 'MESH':
            continue
        bpy.ops.object.select_all(action='DESELECT')
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.mesh.normals_make_consistent(inside=False)
        bpy.ops.object.mode_set(mode='OBJECT')

    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]

    bpy.ops.export_scene.fbx(
        filepath=path,
        use_selection=True,
        object_types={'MESH'},
        global_scale=EXPORT_SCALE,
        apply_unit_scale=True,
        apply_scale_options='FBX_SCALE_NONE',
        bake_space_transform=False,
        axis_forward='-Z',
        axis_up='Y',
        mesh_smooth_type='FACE',
        use_mesh_modifiers=True,
        add_leaf_bones=False,
        path_mode='COPY',
    )
    return path
