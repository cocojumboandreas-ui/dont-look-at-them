"""
WYSPA / KANIBALE — Kit obozu POPIOLU
=====================================
Modele do glownego obozu Popiolu. Ten sam wzorzec co kit lasu:
  Blender  -> ~10 modeli (raz)
  Studio   -> setki instancji (skrypt CC)
Skazenie JUZ postawilo wokol 341 czarnych Dead_01 — to tlo. To jest tresc.

BUDZET: 15-160 polys na model. Propsy obozu stawiamy setkami, nie
tysiacami, wiec mozemy wiecej niz drzewa (57), ale wciaz skapo.

ZASADA: liczy sie LICZBA UNIKALNYCH MESHY, nie instancji.
3 warianty czaszki x 200 sztuk = za darmo. 200 unikalnych = koniec gry.

KOLOR: nic nie koloruje sie w Blenderze. Wszystko dostaje Color
i Material w Studio — jeden mesh, wiele znaczen (jak Dead_01:
Popiol=czern, Sol=biel).

MINA (kosztowala runde): FBX natywnie w CENTYMETRACH -> global_scale=0.01,
inaczej x100 i przyciecie do 2048 studs. Scale_Ruler wgrywasz PIERWSZY.

Origin w PODSTAWIE (0,0,0). Skala 1:1, 1 jednostka = 1 stud.
"""

import bpy
import bmesh
import math
import random
import os
from mathutils import Vector, Matrix

SEED = 1907
EXPORT_DIR = "D:/RobloxProjects/io/bridge/wyspa_export/kit_popiol/"
COLLECTION_NAME = "PopiolKit"
LAYOUT_SPACING = 30.0

rng = random.Random(SEED)


# ============================================================
# NARZEDZIA
# ============================================================

def _new(name, coll):
    me = bpy.data.meshes.new(name)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob, me


def _cyl(bm, z0, z1, r0, r1, sides=6, segs=1, cap_b=True, cap_t=True,
         off=(0.0, 0.0), center=(0.0, 0.0)):
    rings = []
    for s in range(segs + 1):
        t = s / segs
        z = z0 + (z1 - z0) * t
        r = r0 + (r1 - r0) * t
        ox = center[0] + off[0] * t
        oy = center[1] + off[1] * t
        ring = [bm.verts.new((math.cos(2 * math.pi * i / sides) * r + ox,
                              math.sin(2 * math.pi * i / sides) * r + oy,
                              z)) for i in range(sides)]
        rings.append(ring)
    for s in range(segs):
        a, b = rings[s], rings[s + 1]
        for i in range(sides):
            j = (i + 1) % sides
            bm.faces.new((a[i], a[j], b[j], b[i]))
    if cap_b:
        bm.faces.new(list(reversed(rings[0])))
    if cap_t:
        bm.faces.new(rings[-1])
    return rings[-1]


def _box(bm, center, size, rot_z=0.0):
    cx, cy, cz = center
    sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
    pts = []
    for dx, dy, dz in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
                       (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)):
        x, y = dx * sx, dy * sy
        if rot_z:
            x, y = (x * math.cos(rot_z) - y * math.sin(rot_z),
                    x * math.sin(rot_z) + y * math.cos(rot_z))
        pts.append(bm.verts.new((cx + x, cy + y, cz + dz * sz)))
    for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1),
              (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
        bm.faces.new([pts[i] for i in f])
    return pts


def _blob(bm, center, radius, squash=1.0, rough=0.2, subdiv=1):
    tmp = bmesh.new()
    bmesh.ops.create_icosphere(tmp, subdivisions=subdiv, radius=radius)
    for v in tmp.verts:
        n = 1.0 + (rng.random() - 0.5) * rough
        v.co.x *= n
        v.co.y *= n
        v.co.z *= n * squash
        v.co += Vector(center)
    vmap = {v: bm.verts.new(v.co) for v in tmp.verts}
    for f in tmp.faces:
        try:
            bm.faces.new([vmap[v] for v in f.verts])
        except ValueError:
            pass
    tmp.free()


def _skull(bm, center, size, rot_z=0.0):
    """Czaszka low-poly: czaszka + zuchwa. ~26 polys. Czyta sie
    z dystansu jako czaszka, a to jedyne, co ma robic."""
    cx, cy, cz = center
    _blob(bm, (cx, cy, cz), size, squash=0.82, rough=0.12, subdiv=1)
    _box(bm, (cx + math.sin(rot_z) * size * 0.35,
              cy - math.cos(rot_z) * size * 0.35,
              cz - size * 0.62),
         (size * 0.85, size * 0.55, size * 0.42), rot_z)


def _finish(ob, me, bm, tag):
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob["rbx_tag"] = tag
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.02)
    bpy.ops.object.mode_set(mode='OBJECT')
    ob.select_set(False)
    return len(me.polygons)


# ============================================================
# MODELE
# ============================================================

def make_idol(name, coll, height):
    """BOZEK. Totem z rogata czaszka — stoi W STOSIE, w plomieniach.
    To nie ozdoba: to CEL szamana. Nie wchodzi w ogien, bo czci ogien.
    Wchodzi PO COS. Landmark widoczny z calej polany. HERO."""
    ob, me = _new(name, coll)
    bm = bmesh.new()
    # slup — ciosany, kwadratowy, nie okragly
    _box(bm, (0, 0, height * 0.42), (height * 0.20, height * 0.20, height * 0.84))
    # nacieciа/pierscienie
    for i in range(3):
        z = height * (0.18 + 0.18 * i)
        _box(bm, (0, 0, z), (height * 0.25, height * 0.25, height * 0.035))
    # czaszka na szczycie
    sk = height * 0.16
    _skull(bm, (0, 0, height * 0.92), sk)
    # rogi — dwa, w gore i na zewnatrz
    for s in (-1, 1):
        base = Vector((s * sk * 0.75, 0, height * 0.95))
        for k in range(3):
            t0, t1 = k / 3, (k + 1) / 3
            p0 = base + Vector((s * sk * 1.1 * t0, 0, sk * 1.5 * t0))
            p1 = base + Vector((s * sk * 1.1 * t1, 0, sk * 1.5 * t1))
            r0 = sk * 0.22 * (1 - t0 * 0.75)
            r1 = sk * 0.22 * (1 - t1 * 0.75)
            _cyl(bm, p0.z, p1.z, r0, r1, sides=4, segs=1,
                 center=(p0.x, p0.y), off=(p1.x - p0.x, 0),
                 cap_b=(k == 0), cap_t=(k == 2))
    return _finish(ob, me, bm, "Popiol_Idol")


def make_pyre(name, coll, radius, height):
    """STOS OBRZEDOWY. Klody oparte w stozek. Bozek stoi w srodku,
    Fire + PointLight w Studio."""
    ob, me = _new(name, coll)
    bm = bmesh.new()
    n = 9
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-0.1, 0.1)
        r = radius * rng.uniform(0.88, 1.0)
        bx, by = math.cos(a) * r, math.sin(a) * r
        top = height * rng.uniform(0.85, 1.0)
        _cyl(bm, 0.0, top, radius * 0.09, radius * 0.07, sides=5, segs=1,
             center=(bx, by), off=(-bx * 0.82, -by * 0.82))
    # klody u podstawy, plasko
    for i in range(4):
        a = 2 * math.pi * i / 4 + 0.4
        _box(bm, (math.cos(a) * radius * 0.6, math.sin(a) * radius * 0.6,
                  radius * 0.09),
             (radius * 0.9, radius * 0.18, radius * 0.18), a + math.pi / 2)
    return _finish(ob, me, bm, "Popiol_Pyre")


def make_skull_pole(name, coll, height):
    """PAL Z CZASZKA. Najgestszy prop obozu — stawiasz go dziesiatkami."""
    ob, me = _new(name, coll)
    bm = bmesh.new()
    lean = rng.uniform(-0.07, 0.07)
    off = (math.sin(lean) * height, 0.0)
    _cyl(bm, 0.0, height * 0.86, height * 0.035, height * 0.028,
         sides=5, segs=2, off=off)
    tip = (off[0] * 0.86, off[1] * 0.86)
    _skull(bm, (tip[0], tip[1], height * 0.93), height * 0.11,
           rot_z=rng.uniform(0, 2 * math.pi))
    return _finish(ob, me, bm, "Popiol_SkullPole")


def make_spike(name, coll, height):
    """SZPIKULEC. Zaostrzony pal wbity w ziemie. Pionowa kreska.
    Najtanszy sposob na 'ktos tu byl'."""
    ob, me = _new(name, coll)
    bm = bmesh.new()
    lean = rng.uniform(-0.12, 0.12)
    _cyl(bm, 0.0, height, height * 0.05, height * 0.004, sides=5, segs=2,
         off=(math.sin(lean) * height, math.cos(lean) * height * 0.08))
    return _finish(ob, me, bm, "Popiol_Spike")


def make_brazier(name, coll, radius):
    """MISA Z ZAREM. Rozstawione po calym obozie — male zrodla swiatla.
    PointLight w Studio, Brightness nisko."""
    ob, me = _new(name, coll)
    bm = bmesh.new()
    for i in range(3):
        a = 2 * math.pi * i / 3
        bx, by = math.cos(a) * radius * 0.55, math.sin(a) * radius * 0.55
        _cyl(bm, 0.0, radius * 0.75, radius * 0.09, radius * 0.07,
             sides=4, segs=1, center=(bx, by),
             off=(-bx * 0.45, -by * 0.45))
    _cyl(bm, radius * 0.7, radius * 1.05, radius * 0.55, radius, sides=8,
         segs=1, cap_t=False)
    _cyl(bm, radius * 0.68, radius * 0.72, 0.0, radius * 0.55, sides=8,
         segs=1, cap_b=False)
    return _finish(ob, me, bm, "Popiol_Brazier")


def make_scaffold(name, coll, w, h):
    """RUSZTOWANIE. Rama z zerdzi — na niej wieszaja. Daje obozowi
    PION i sylwetke na tle nieba."""
    ob, me = _new(name, coll)
    bm = bmesh.new()
    r = w * 0.045
    for sx in (-1, 1):
        for sy in (-1, 1):
            _cyl(bm, 0.0, h, r, r * 0.8, sides=4, segs=1,
                 center=(sx * w * 0.5, sy * w * 0.35),
                 off=(-sx * w * 0.10, -sy * w * 0.07))
    _box(bm, (0, w * 0.28, h * 0.98), (w * 1.05, r * 1.6, r * 1.6))
    _box(bm, (0, -w * 0.28, h * 0.98), (w * 1.05, r * 1.6, r * 1.6))
    _box(bm, (0, 0, h * 0.55), (w * 0.95, r * 1.3, r * 1.3), 0.12)
    # zwisajace sznury
    for k in range(3):
        x = -w * 0.35 + w * 0.35 * k
        _cyl(bm, h * 0.62, h * 0.96, r * 0.25, r * 0.25, sides=3, segs=1,
             center=(x, w * 0.28))
    return _finish(ob, me, bm, "Popiol_Scaffold")


def make_hut(name, coll, radius, height):
    """CHATA. Stozek z osmalonych zerdzi, kryty. Popiol nie buduje
    wiosek jak Ochra — buduje zadaszenia. Otwor wejsciowy z jednej strony."""
    ob, me = _new(name, coll)
    bm = bmesh.new()
    n = 10
    for i in range(n):
        a = 2 * math.pi * i / n
        if abs(a - math.pi) < 0.55:  # otwor wejsciowy
            continue
        bx, by = math.cos(a) * radius, math.sin(a) * radius
        _cyl(bm, 0.0, height, radius * 0.055, radius * 0.03,
             sides=4, segs=1, center=(bx, by),
             off=(-bx * 0.93, -by * 0.93))
    # poszycie — plaszcz stozka, bez podstawy
    ring = []
    for i in range(n):
        a = 2 * math.pi * i / n
        ring.append(bm.verts.new((math.cos(a) * radius * 0.92,
                                  math.sin(a) * radius * 0.92,
                                  height * 0.14)))
    apex = bm.verts.new((0, 0, height * 0.92))
    for i in range(n):
        j = (i + 1) % n
        a = 2 * math.pi * i / n
        if abs(a - math.pi) < 0.55:
            continue
        bm.faces.new((ring[i], ring[j], apex))
    return _finish(ob, me, bm, "Popiol_Hut")


def make_bones(name, coll, size):
    """KOSCI W POPIELE. Nie scena jedzenia — to, co zostalo.
    Sugeruj, nie pokazuj: to trzyma nas w Moderate, nie Restricted."""
    ob, me = _new(name, coll)
    bm = bmesh.new()
    for _ in range(5):
        a = rng.uniform(0, 2 * math.pi)
        ln = size * rng.uniform(0.5, 1.0)
        cx, cy = rng.uniform(-size * 0.4, size * 0.4), rng.uniform(-size * 0.4, size * 0.4)
        _cyl(bm, 0.0, ln, size * 0.05, size * 0.05, sides=4, segs=1,
             center=(cx, cy), cap_b=True, cap_t=True,
             off=(math.cos(a) * ln * 0.9, math.sin(a) * ln * 0.9))
    _skull(bm, (0, 0, size * 0.22), size * 0.2,
           rot_z=rng.uniform(0, 2 * math.pi))
    return _finish(ob, me, bm, "Popiol_Bones")


def make_mask(name, coll, size):
    """MASKA SZAMANA. Zweglone drewno. HERO — to jest tozsamosc rodziny.
    Nigdy ze sklepu."""
    ob, me = _new(name, coll)
    bm = bmesh.new()
    _box(bm, (0, 0, size * 0.5), (size * 0.78, size * 0.18, size))
    # oczodoly — wypukle brwi zamiast dziur (jeden mesh, zero booleanow)
    for s in (-1, 1):
        _box(bm, (s * size * 0.22, -size * 0.08, size * 0.66),
             (size * 0.3, size * 0.08, size * 0.1), s * 0.18)
    # rogi
    for s in (-1, 1):
        for k in range(2):
            t0, t1 = k / 2, (k + 1) / 2
            _cyl(bm, size * (1.0 + 0.5 * t0), size * (1.0 + 0.5 * t1),
                 size * 0.1 * (1 - t0 * 0.7), size * 0.1 * (1 - t1 * 0.7),
                 sides=4, segs=1,
                 center=(s * size * (0.3 + 0.2 * t0), 0),
                 off=(s * size * 0.2 * (t1 - t0), 0))
    return _finish(ob, me, bm, "Popiol_Mask")


def make_ruler(name, coll, size):
    """LINIJKA. Wgrywasz PIERWSZA, czytasz Size. Ma byc (10,10,10)."""
    ob, me = _new(name, coll)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=size)
    for v in bm.verts:
        v.co.z += size * 0.5
    return _finish(ob, me, bm, "Scale_Ruler")


# ============================================================
# RUN
# ============================================================

def main():
    print("=" * 62)
    print("KIT OBOZU POPIOLU")
    print("=" * 62)

    if COLLECTION_NAME in bpy.data.collections:
        old = bpy.data.collections[COLLECTION_NAME]
        for o in list(old.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(old)
    coll = bpy.data.collections.new(COLLECTION_NAME)
    bpy.context.scene.collection.children.link(coll)
    os.makedirs(bpy.path.abspath(EXPORT_DIR), exist_ok=True)

    specs = [
        ("Idol_Popiol",   lambda n, c: make_idol(n, c, 14.0)),
        ("Pyre_01",       lambda n, c: make_pyre(n, c, 7.0, 9.0)),
        ("SkullPole_01",  lambda n, c: make_skull_pole(n, c, 8.0)),
        ("SkullPole_02",  lambda n, c: make_skull_pole(n, c, 11.5)),
        ("Spike_01",      lambda n, c: make_spike(n, c, 6.0)),
        ("Spike_02",      lambda n, c: make_spike(n, c, 10.0)),
        ("Brazier_01",    lambda n, c: make_brazier(n, c, 2.2)),
        ("Scaffold_01",   lambda n, c: make_scaffold(n, c, 6.0, 9.0)),
        ("Hut_Popiol_01", lambda n, c: make_hut(n, c, 5.5, 7.0)),
        ("Hut_Popiol_02", lambda n, c: make_hut(n, c, 7.0, 9.0)),
        ("Bones_01",      lambda n, c: make_bones(n, c, 3.0)),
        ("Mask_Popiol",   lambda n, c: make_mask(n, c, 1.6)),
        ("Scale_Ruler",   lambda n, c: make_ruler(n, c, 10.0)),
    ]

    total, made = 0, []
    for idx, (nm, fn) in enumerate(specs):
        p = fn(nm, coll)
        ob = bpy.data.objects[nm]
        ob.location = (idx * LAYOUT_SPACING, 0, 0)
        total += p
        made.append((nm, p, ob["rbx_tag"]))
        print(f"  {nm:16s} {p:5d} polys   tag={ob['rbx_tag']}")

    print("-" * 62)
    print(f"  Suma: {total} polys w {len(made)} modelach")

    exported = []
    for nm, _p, _g in made:
        ob = bpy.data.objects[nm]
        keep = ob.location.copy()
        ob.location = (0, 0, 0)
        bpy.ops.object.select_all(action='DESELECT')
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        path = bpy.path.abspath(EXPORT_DIR) + nm + ".fbx"
        bpy.ops.export_scene.fbx(
            filepath=path, use_selection=True,
            apply_unit_scale=True,
            global_scale=0.01,  # FBX w cm, scena w metrach -> bez tego x100
            object_types={'MESH'}, mesh_smooth_type='FACE',
            add_leaf_bones=False, bake_space_transform=False,
        )
        exported.append(path)
        ob.location = keep
        ob.select_set(False)

    print(f"  Eksport: {len(exported)} FBX -> {EXPORT_DIR}")
    print()
    print("  1. Wgraj Scale_Ruler.fbx PIERWSZY. Size ma byc (10, 10, 10).")
    print("  2. Cokolwiek innego = mnoznik importu. Zglos, nie zgaduj.")
    print("  3. Kolory ustawia Studio, nie Blender.")
    print("=" * 62)

    global RESULT
    RESULT = {
        "models": [{"name": n, "polys": p, "tag": g} for n, p, g in made],
        "total_polys": total,
        "files": len(exported),
        "export_dir": EXPORT_DIR,
    }


main()
