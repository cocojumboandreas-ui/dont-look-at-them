"""
WYSPA / KANIBALE — Kit WRAKU HELIKOPTERA
=========================================
To jest sekunda 0:00. Budzisz sie przy nim. On JESZCZE DYMI.

REFERENS Andreasa pokazuje wrak ZAROSNIETY — pnacza, mech, rok w lesie.
To nie ten wrak. To SAMOLOT EKSPEDYCJI (osobny kit, pozniej).
Nasz helikopter rozbil sie minute temu: rozdarty metal, dym, ogien,
sprzet rozrzucony po piachu. ZERO zieleni.

PODZIAL NA MESHE = PODZIAL NA KOLORY.
Jeden mesh = jeden Color w Studio. Dlatego kadlub, pas i szyby to
osobne czesci — inaczej nie zrobisz bialo-pomaranczowego kadluba
z ciemnymi szybami.
To JEDEN wrak, wiec kilkanascie MeshPartow jest darmowe. Zasada
"liczba unikalnych meshy" dotyczy TLUMU, nie hero-obiektu.

Origin w PODSTAWIE (0,0,0) — CC stawia raycastem na piachu.
Skala 1:1, 1 jednostka = 1 stud. global_scale=0.01 (FBX w cm).
"""

import bpy
import bmesh
import math
import random
import os
from mathutils import Vector, Matrix

SEED = 4712
EXPORT_DIR = "D:/RobloxProjects/io/bridge/wyspa_export/kit_heli/"
COLLECTION_NAME = "HeliKit"
LAYOUT_SPACING = 60.0

rng = random.Random(SEED)

# ~40 studs dlugosci = landmark na plazy, nie zabawka
L = 40.0


# ============================================================
# NARZEDZIA
# ============================================================

def _new(name, coll):
    me = bpy.data.meshes.new(name)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob, me


def _box(bm, center, size, rot=(0.0, 0.0, 0.0)):
    cx, cy, cz = center
    sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
    m = (Matrix.Rotation(rot[2], 3, 'Z')
         @ Matrix.Rotation(rot[1], 3, 'Y')
         @ Matrix.Rotation(rot[0], 3, 'X'))
    pts = []
    for dx, dy, dz in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
                       (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)):
        v = m @ Vector((dx * sx, dy * sy, dz * sz))
        pts.append(bm.verts.new((cx + v.x, cy + v.y, cz + v.z)))
    for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1),
              (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
        try:
            bm.faces.new([pts[i] for i in f])
        except ValueError:
            pass
    return pts


def _cyl(bm, p0, p1, r0, r1, sides=8, cap_b=True, cap_t=True):
    """Cylinder miedzy dwoma punktami 3D — potrzebny do zgietych lopat."""
    p0, p1 = Vector(p0), Vector(p1)
    axis = (p1 - p0)
    if axis.length < 1e-6:
        return []
    z = axis.normalized()
    up = Vector((0, 0, 1)) if abs(z.z) < 0.95 else Vector((1, 0, 0))
    x = z.cross(up).normalized()
    y = z.cross(x).normalized()
    r_b, r_t = [], []
    for i in range(sides):
        a = 2 * math.pi * i / sides
        off = x * math.cos(a) + y * math.sin(a)
        r_b.append(bm.verts.new(p0 + off * r0))
        r_t.append(bm.verts.new(p1 + off * r1))
    for i in range(sides):
        j = (i + 1) % sides
        bm.faces.new((r_b[i], r_b[j], r_t[j], r_t[i]))
    if cap_b:
        bm.faces.new(list(reversed(r_b)))
    if cap_t:
        bm.faces.new(r_t)
    return r_t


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
# MODELE — kadlub rozbity na kolory
# ============================================================

def make_hull(name, coll):
    """KADLUB, bialy. Kabina + belka ogonowa. Origin w podstawie.
    Nos wgnieciony w piach — dziob nizej niz ogon."""
    ob, me = _new(name, coll)
    bm = bmesh.new()
    h = L * 0.22

    # kabina — trzy segmenty, zwezajace sie ku nosowi
    _box(bm, (0, 0, h * 0.55), (L * 0.30, L * 0.24, h * 0.95))
    _box(bm, (L * 0.19, 0, h * 0.50), (L * 0.12, L * 0.21, h * 0.82))
    # nos — wbity, pochylony w dol
    _box(bm, (L * 0.28, 0, h * 0.34), (L * 0.10, L * 0.16, h * 0.55),
         rot=(0, 0.28, 0))

    # dach + gniazdo wirnika
    _box(bm, (-L * 0.02, 0, h * 1.02), (L * 0.20, L * 0.18, h * 0.16))

    # belka ogonowa — zwezona, lekko zadarta
    _cyl(bm, (-L * 0.16, 0, h * 0.78), (-L * 0.62, 0, h * 0.92),
         L * 0.075, L * 0.038, sides=7)
    # statecznik pionowy
    _box(bm, (-L * 0.62, 0, h * 1.28), (L * 0.10, L * 0.02, h * 0.62),
         rot=(0, -0.18, 0))
    # statecznik poziomy
    _box(bm, (-L * 0.50, 0, h * 0.95), (L * 0.06, L * 0.20, h * 0.03))

    # ROZDARCIE — brakuje drzwi z jednej strony. Nie modelujemy dziury
    # (jeden mesh, zero booleanow); modelujemy odgiety plat blachy.
    _box(bm, (L * 0.02, -L * 0.16, h * 0.62), (L * 0.13, h * 0.02, h * 0.5),
         rot=(0.5, 0, 0.2))
    return _finish(ob, me, bm, "Heli_Hull")


def make_stripe(name, coll):
    """PAS POMARANCZOWY + dziob. Osobny mesh, bo osobny kolor.
    Musi sciśle otaczac kadlub — te same wymiary, minimalnie grubszy."""
    ob, me = _new(name, coll)
    bm = bmesh.new()
    h = L * 0.22
    eps = 0.06
    # pas wzdluz kabiny
    _box(bm, (0, 0, h * 0.30), (L * 0.30 + eps, L * 0.24 + eps, h * 0.16))
    _box(bm, (L * 0.19, 0, h * 0.28), (L * 0.12 + eps, L * 0.21 + eps, h * 0.14))
    # caly dziob na pomaranczowo
    _box(bm, (L * 0.28, 0, h * 0.34),
         (L * 0.10 + eps, L * 0.16 + eps, h * 0.55 + eps), rot=(0, 0.28, 0))
    # opaska na ogonie
    _cyl(bm, (-L * 0.52, 0, h * 0.89), (-L * 0.60, 0, h * 0.91),
         L * 0.046, L * 0.041, sides=7)
    return _finish(ob, me, bm, "Heli_Stripe")


def make_glass(name, coll):
    """SZYBY. Osobny mesh -> ciemny, polprzezroczysty w Studio.
    Czesc wybita — nie modelujemy wszystkich."""
    ob, me = _new(name, coll)
    bm = bmesh.new()
    h = L * 0.22
    # przednia szyba — pochylona, peknieta (dwa platy pod katem)
    _box(bm, (L * 0.245, -L * 0.055, h * 0.62), (L * 0.11, L * 0.09, h * 0.02),
         rot=(0, -1.15, 0.06))
    _box(bm, (L * 0.245, L * 0.055, h * 0.60), (L * 0.11, L * 0.09, h * 0.02),
         rot=(0, -1.22, -0.09))
    # boczne — tylko po stronie, gdzie drzwi zostaly
    _box(bm, (L * 0.06, L * 0.121, h * 0.72), (L * 0.11, h * 0.02, h * 0.30))
    _box(bm, (-L * 0.10, L * 0.121, h * 0.72), (L * 0.08, h * 0.02, h * 0.26))
    return _finish(ob, me, bm, "Heli_Glass")


def make_rotor(name, coll):
    """WIRNIK — cztery lopaty. Jedna URWANA (krotsza), jedna ZGIETA.
    Reszta opadla. To jest sylwetka wraku widziana z daleka."""
    ob, me = _new(name, coll)
    bm = bmesh.new()
    hub = L * 0.05
    _cyl(bm, (0, 0, 0), (0, 0, hub * 1.6), hub, hub * 0.7, sides=8)
    blades = [
        (0.0, L * 0.50, -0.10, False),   # opadla
        (math.pi * 0.5, L * 0.50, -0.16, False),
        (math.pi, L * 0.21, -0.05, True),   # URWANA
        (math.pi * 1.5, L * 0.50, -0.13, True),  # zgieta w polowie
    ]
    for ang, ln, droop, bent in blades:
        d = Vector((math.cos(ang), math.sin(ang), 0))
        root = Vector((0, 0, hub * 1.1))
        if bent and ln > L * 0.3:
            mid = root + d * (ln * 0.5) + Vector((0, 0, droop * ln * 0.5))
            tip = mid + (d * 0.5 + Vector((0, 0, -1.4))).normalized() * (ln * 0.5)
            _cyl(bm, root, mid, hub * 0.30, hub * 0.24, sides=4)
            _cyl(bm, mid, tip, hub * 0.24, hub * 0.16, sides=4)
        else:
            tip = root + d * ln + Vector((0, 0, droop * ln))
            _cyl(bm, root, tip, hub * 0.30, hub * 0.18, sides=4)
    return _finish(ob, me, bm, "Heli_Rotor")


def make_tailrotor(name, coll):
    """WIRNIK OGONOWY — mniejszy, dwie lopaty, jedna ulamana."""
    ob, me = _new(name, coll)
    bm = bmesh.new()
    r = L * 0.02
    _cyl(bm, (0, -r * 1.5, 0), (0, r * 1.5, 0), r, r * 0.8, sides=6)
    for ang, ln in ((0.4, L * 0.11), (0.4 + math.pi, L * 0.05)):
        d = Vector((math.cos(ang), 0, math.sin(ang)))
        _cyl(bm, Vector((0, 0, 0)), d * ln, r * 0.5, r * 0.3, sides=4)
    return _finish(ob, me, bm, "Heli_TailRotor")


def make_skid(name, coll):
    """PLOZA — jedna, wygieta. CC stawia dwie, druga zlamana."""
    ob, me = _new(name, coll)
    bm = bmesh.new()
    r = L * 0.014
    _cyl(bm, (-L * 0.16, 0, r), (L * 0.20, 0, r), r, r, sides=6)
    _cyl(bm, (L * 0.20, 0, r), (L * 0.25, 0, r * 2.4), r, r * 0.8, sides=6)
    for x in (-L * 0.09, L * 0.11):
        _cyl(bm, (x, 0, r), (x + L * 0.01, 0, L * 0.075), r * 0.75, r * 0.6,
             sides=5)
    return _finish(ob, me, bm, "Heli_Skid")


# ============================================================
# SPRZET — to mowi, kim jestes, bez jednej linijki tekstu
# ============================================================

def make_crate(name, coll, size, lid_open):
    """SKRZYNIA. Rozbita, wieko odchylone — nie ustawiona w rzadku.
    Rozsypala sie przy uderzeniu."""
    ob, me = _new(name, coll)
    bm = bmesh.new()
    w, d, h = size
    _box(bm, (0, 0, h * 0.5), (w, d, h))
    # okucia
    for s in (-1, 1):
        _box(bm, (s * w * 0.42, 0, h * 0.5), (w * 0.06, d * 1.04, h * 1.04))
    # wieko — odchylone
    if lid_open:
        _box(bm, (-w * 0.34, 0, h * 1.28), (w * 0.95, d * 0.98, h * 0.12),
             rot=(0, -0.85, 0))
    else:
        _box(bm, (0, 0, h * 1.06), (w * 1.02, d * 1.02, h * 0.12))
    return _finish(ob, me, bm, "Heli_Crate")


def make_case(name, coll, size):
    """WALIZKA sprzetowa — twarda, z zebrami. Mniejsza od skrzyni."""
    ob, me = _new(name, coll)
    bm = bmesh.new()
    w, d, h = size
    _box(bm, (0, 0, h * 0.5), (w, d, h))
    for i in range(3):
        _box(bm, (-w * 0.3 + w * 0.3 * i, 0, h * 0.5),
             (w * 0.05, d * 1.05, h * 0.9))
    _box(bm, (0, 0, h * 1.0), (w * 0.3, d * 0.12, h * 0.14))
    return _finish(ob, me, bm, "Heli_Case")


def make_panel(name, coll, size):
    """PLAT BLACHY. Oderwany, wygiety, wbity w piach pod katem.
    Najtanszy sposob na 'cos tu spadlo z nieba'."""
    ob, me = _new(name, coll)
    bm = bmesh.new()
    _box(bm, (0, 0, size * 0.22), (size, size * 0.75, size * 0.035),
         rot=(0.12, rng.uniform(0.3, 0.6), rng.uniform(0, 3.0)))
    _box(bm, (size * 0.4, 0, size * 0.4), (size * 0.35, size * 0.7, size * 0.03),
         rot=(0.1, 1.0, 0.2))
    return _finish(ob, me, bm, "Heli_Panel")


def make_ruler(name, coll, size):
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
    print("KIT WRAKU HELIKOPTERA — swieza katastrofa, sekunda 0:00")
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
        ("Heli_Hull",      lambda n, c: make_hull(n, c)),
        ("Heli_Stripe",    lambda n, c: make_stripe(n, c)),
        ("Heli_Glass",     lambda n, c: make_glass(n, c)),
        ("Heli_Rotor",     lambda n, c: make_rotor(n, c)),
        ("Heli_TailRotor", lambda n, c: make_tailrotor(n, c)),
        ("Heli_Skid",      lambda n, c: make_skid(n, c)),
        ("Crate_Samples",  lambda n, c: make_crate(n, c, (3.2, 2.2, 2.0), True)),
        ("Crate_FieldGear", lambda n, c: make_crate(n, c, (2.8, 2.0, 1.8), False)),
        ("Case_Equip",     lambda n, c: make_case(n, c, (2.4, 1.5, 1.2))),
        ("Panel_01",       lambda n, c: make_panel(n, c, 3.5)),
        ("Panel_02",       lambda n, c: make_panel(n, c, 2.2)),
        ("Scale_Ruler",    lambda n, c: make_ruler(n, c, 10.0)),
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
    print(f"  Dlugosc kadluba: ~{L:.0f} studs, wirnik ~{L:.0f} studs srednicy")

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
    print("  1. Scale_Ruler.fbx PIERWSZY. Size = (10, 10, 10).")
    print("  2. Kolory ustawia Studio. Hull bialy, Stripe pomaranczowy,")
    print("     Glass ciemny+przezroczysty, Rotor/Skid metal.")
    print("  3. Czesci skladasz w Studio wzgledem WSPOLNEGO origin (0,0,0)")
    print("     — kazdy mesh jest juz na swoim miejscu.")
    print("=" * 62)

    global RESULT
    RESULT = {
        "models": [{"name": n, "polys": p, "tag": g} for n, p, g in made],
        "total_polys": total,
        "files": len(exported),
        "export_dir": EXPORT_DIR,
        "hull_length": L,
    }


main()
