"""
WYSPA / KANIBALE — Kit WRAKU SAMOLOTU (ekspedycja) + PRZEDMIOTY
================================================================
To NIE jest nasz helikopter. To wrak POPRZEDNIEJ ekspedycji: samolot
smiglowy OR-51B, lezy tu rok, ZAROSNIETY. Obok siedzi jego wlasciciel.

RÓŻNICA, KTORA NIESIE CALA FABULE:
  helikopter (nasz)  — swiezy: dym, iskry, slad wleczenia, zero zieleni
  samolot (jego)     — stary: pnacza, mech, splowiale, las go zjada

I to jest ta jedna rzecz, ktora zaprojektowalismy w dok #4: trzy rodziny
ZNACZA las wokol siebie (wypalaja, zasalaja, karczuja). On nie zdazyl.
Jego polane las zarasta z powrotem. Nie zostawil zadnego podpisu —
bo nie byl stad. Byl taki jak gracz.

PRZEDMIOTY: dziennik, aparat, latarka solarna, ksiazka przetrwania, mapa.
To jest caly tutorial — bez jednej linijki dialogu. Podchodzisz, bierzesz,
rozumiesz.

Podzial na meshe = podzial na kolory. To JEDEN wrak — kilkanascie
MeshPartow darmowe. Zasada "liczba unikalnych meshy" dotyczy TLUMU.

Origin w PODSTAWIE (0,0,0). Skala 1:1. global_scale=0.01 (FBX w cm).
"""

import bpy
import bmesh
import math
import random
import os
from mathutils import Vector, Matrix

SEED = 5138
EXPORT_DIR = "D:/RobloxProjects/io/bridge/wyspa_export/kit_samolot/"
COLLECTION_NAME = "SamolotKit"
LAYOUT_SPACING = 60.0

rng = random.Random(SEED)

# ~36 studs — mniejszy od helikoptera (40). Lekki samolot badawczy.
L = 36.0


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
    p0, p1 = Vector(p0), Vector(p1)
    axis = (p1 - p0)
    if axis.length < 1e-6:
        return []
    z = axis.normalized()
    up = Vector((0, 0, 1)) if abs(z.z) < 0.95 else Vector((1, 0, 0))
    x = z.cross(up).normalized()
    y = z.cross(x).normalized()
    rb, rt = [], []
    for i in range(sides):
        a = 2 * math.pi * i / sides
        off = x * math.cos(a) + y * math.sin(a)
        rb.append(bm.verts.new(p0 + off * r0))
        rt.append(bm.verts.new(p1 + off * r1))
    for i in range(sides):
        j = (i + 1) % sides
        bm.faces.new((rb[i], rb[j], rt[j], rt[i]))
    if cap_b:
        bm.faces.new(list(reversed(rb)))
    if cap_t:
        bm.faces.new(rt)
    return rt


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
# SAMOLOT
# ============================================================

def make_hull(name, coll):
    """KADLUB — rura, zwezona ku ogonowi. Lezy na brzuchu, podwozie
    zlamane, dziob wbity. Splowialy bialy."""
    ob, me = _new(name, coll)
    bm = bmesh.new()
    h = L * 0.19

    # dziob -> kabina -> ogon, jeden ciag, tapered
    _cyl(bm, (L * 0.36, 0, h * 0.72), (L * 0.20, 0, h * 0.80),
         h * 0.30, h * 0.52, sides=8)
    _cyl(bm, (L * 0.20, 0, h * 0.80), (-L * 0.10, 0, h * 0.82),
         h * 0.52, h * 0.48, sides=8)
    _cyl(bm, (-L * 0.10, 0, h * 0.82), (-L * 0.46, 0, h * 0.92),
         h * 0.48, h * 0.16, sides=8)

    # statecznik pionowy
    _box(bm, (-L * 0.44, 0, h * 1.42), (L * 0.11, h * 0.03, h * 0.95),
         rot=(0, -0.20, 0))
    # statecznik poziomy
    _box(bm, (-L * 0.40, 0, h * 0.98), (L * 0.07, L * 0.26, h * 0.035))

    # osmalona/rozdarta blacha na boku — jeden mesh, zero booleanow
    _box(bm, (L * 0.02, -h * 0.50, h * 0.95), (L * 0.10, h * 0.02, h * 0.42),
         rot=(0.45, 0, 0.15))
    return _finish(ob, me, bm, "Plane_Hull")


def make_stripe(name, coll):
    """PAS POMARANCZOWY — spłowialy, ale wciaz czytelny. Osobny mesh
    = osobny kolor. Otacza kadlub minimalnie grubiej."""
    ob, me = _new(name, coll)
    bm = bmesh.new()
    h = L * 0.19
    e = 0.05
    _cyl(bm, (L * 0.36, 0, h * 0.72), (L * 0.24, 0, h * 0.78),
         h * 0.30 + e, h * 0.50 + e, sides=8)
    _cyl(bm, (-L * 0.30, 0, h * 0.86), (-L * 0.46, 0, h * 0.92),
         h * 0.30 + e, h * 0.16 + e, sides=8)
    _box(bm, (-L * 0.44, 0, h * 1.60), (L * 0.10, h * 0.04, h * 0.55),
         rot=(0, -0.20, 0))
    return _finish(ob, me, bm, "Plane_Stripe")


def make_glass(name, coll):
    """SZYBY KABINY — wybite. Zostaly ramy i kilka platow."""
    ob, me = _new(name, coll)
    bm = bmesh.new()
    h = L * 0.19
    _box(bm, (L * 0.21, 0, h * 1.16), (L * 0.13, L * 0.14, h * 0.03),
         rot=(0, -0.55, 0))
    _box(bm, (L * 0.08, L * 0.095, h * 1.08), (L * 0.11, h * 0.02, h * 0.30))
    _box(bm, (-L * 0.06, -L * 0.095, h * 1.06), (L * 0.09, h * 0.02, h * 0.26))
    return _finish(ob, me, bm, "Plane_Glass")


def make_wing(name, coll):
    """SKRZYDLO — jedno. CC stawia dwa: jedno cale, drugie ULAMANE
    i wbite w piach obok."""
    ob, me = _new(name, coll)
    bm = bmesh.new()
    h = L * 0.19
    _box(bm, (0, L * 0.26, 0), (L * 0.16, L * 0.52, h * 0.09),
         rot=(0.05, 0, -0.04))
    _box(bm, (-L * 0.10, L * 0.45, h * 0.02), (L * 0.05, L * 0.16, h * 0.05))
    return _finish(ob, me, bm, "Plane_Wing")


def make_prop(name, coll):
    """SMIGLO — zgiete od uderzenia w piach. Trzy lopaty, kazda inaczej.
    To jest sylwetka: samolot ma smiglo, helikopter ma wirnik."""
    ob, me = _new(name, coll)
    bm = bmesh.new()
    r = L * 0.045
    _cyl(bm, (0, 0, 0), (L * 0.05, 0, 0), r, r * 0.7, sides=8)
    for k, (ang, bend) in enumerate(((0.3, 0.9), (2.4, 0.35), (4.3, 1.5))):
        d = Vector((0, math.cos(ang), math.sin(ang)))
        ln = L * 0.17
        root = Vector((L * 0.02, 0, 0))
        mid = root + d * (ln * 0.55)
        tip = mid + (d + Vector((bend, 0, 0))).normalized() * (ln * 0.45)
        _cyl(bm, root, mid, r * 0.42, r * 0.34, sides=4)
        _cyl(bm, mid, tip, r * 0.34, r * 0.18, sides=4)
    return _finish(ob, me, bm, "Plane_Prop")


def make_vines(name, coll, size):
    """PNACZA — zwisajace strzepy. To one mowia "rok temu".
    CC obwiesza nimi kadlub. Kolor zielony w Studio."""
    ob, me = _new(name, coll)
    bm = bmesh.new()
    for _ in range(7):
        x = rng.uniform(-size * 0.5, size * 0.5)
        y = rng.uniform(-size * 0.15, size * 0.15)
        ln = size * rng.uniform(0.35, 1.0)
        seg = 3
        prev = Vector((x, y, size))
        for s in range(seg):
            t = (s + 1) / seg
            nxt = Vector((x + math.sin(t * 2.4) * size * 0.06,
                          y + math.cos(t * 1.7) * size * 0.05,
                          size - ln * t))
            _cyl(bm, prev, nxt, size * 0.022, size * 0.016, sides=3)
            prev = nxt
    return _finish(ob, me, bm, "Plane_Vines")


# ============================================================
# PRZEDMIOTY — caly tutorial, zero dialogu
# ============================================================

def make_journal(name, coll, s):
    """DZIENNIK. Otwarty, kartki wypadaja. To jest tutorial:
    "Nie jedza z glodu. Jedza, zeby pamietac. / Ubierz sie w ich gline,
    a spojrza przez ciebie. / Ale nie patrz im w oczy. / Ja spojrzalem."
    """
    ob, me = _new(name, coll)
    bm = bmesh.new()
    _box(bm, (-s * 0.45, 0, s * 0.16), (s * 0.9, s * 1.25, s * 0.10),
         rot=(0, -0.22, 0))
    _box(bm, (s * 0.45, 0, s * 0.16), (s * 0.9, s * 1.25, s * 0.10),
         rot=(0, 0.22, 0))
    _box(bm, (0, 0, s * 0.06), (s * 0.12, s * 1.3, s * 0.14))
    # luzne kartki obok
    for _ in range(3):
        _box(bm, (rng.uniform(-s * 1.4, s * 1.4), rng.uniform(-s * 1.2, s * 1.2),
                  s * 0.02), (s * 0.7, s * 0.55, s * 0.01),
             rot=(0, 0, rng.uniform(0, 3.1)))
    return _finish(ob, me, bm, "Item_Journal")


def make_camera(name, coll, s):
    """APARAT. To jest twoja bron. Korpus + obiektyw + pasek.
    Jedyny przedmiot, ktory MUSISZ wziac."""
    ob, me = _new(name, coll)
    bm = bmesh.new()
    _box(bm, (0, 0, s * 0.5), (s * 1.5, s * 0.85, s))
    _cyl(bm, (s * 0.5, 0, s * 0.5), (s * 1.05, 0, s * 0.5),
         s * 0.42, s * 0.36, sides=8)
    _cyl(bm, (s * 1.05, 0, s * 0.5), (s * 1.12, 0, s * 0.5),
         s * 0.36, s * 0.36, sides=8)
    _box(bm, (-s * 0.45, 0, s * 1.06), (s * 0.4, s * 0.5, s * 0.16))
    return _finish(ob, me, bm, "Item_Camera")


def make_flashlight(name, coll, s):
    """LATARKA NA BATERIE SLONECZNE. Nie ma baterii do zdobycia —
    laduje sie na plazy, w sloncu. To jest powod, zeby wrocic."""
    ob, me = _new(name, coll)
    bm = bmesh.new()
    _cyl(bm, (0, 0, s * 0.35), (s * 1.6, 0, s * 0.35), s * 0.3, s * 0.34,
         sides=6)
    _cyl(bm, (s * 1.6, 0, s * 0.35), (s * 1.9, 0, s * 0.35), s * 0.34,
         s * 0.48, sides=8)
    _box(bm, (s * 0.55, 0, s * 0.63), (s * 0.75, s * 0.4, s * 0.05))
    return _finish(ob, me, bm, "Item_Flashlight")


def make_book(name, coll, s):
    """KSIAZKA PRZETRWANIA. Zamknieta, gruba, podniszczona."""
    ob, me = _new(name, coll)
    bm = bmesh.new()
    _box(bm, (0, 0, s * 0.14), (s * 1.5, s * 1.1, s * 0.28),
         rot=(0, 0, rng.uniform(-0.3, 0.3)))
    _box(bm, (-s * 0.72, 0, s * 0.14), (s * 0.1, s * 1.12, s * 0.3))
    return _finish(ob, me, bm, "Item_Book")


def make_map(name, coll, s):
    """MAPA WYSPY narysowana przez badacza. Zwinieta w rulon, przewiazana.
    To jest nawigacja — diegetyczna, zamiast strzalki nad ekranem."""
    ob, me = _new(name, coll)
    bm = bmesh.new()
    _cyl(bm, (-s * 0.9, 0, s * 0.3), (s * 0.9, 0, s * 0.3), s * 0.3, s * 0.3,
         sides=8)
    _cyl(bm, (-s * 0.1, 0, s * 0.3), (s * 0.1, 0, s * 0.3), s * 0.34, s * 0.34,
         sides=6)
    # rog wystajacy — widac, ze to papier
    _box(bm, (s * 0.95, s * 0.1, s * 0.3), (s * 0.35, s * 0.4, s * 0.02),
         rot=(0.2, 0, 0.4))
    return _finish(ob, me, bm, "Item_Map")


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
    print("KIT WRAKU SAMOLOTU + PRZEDMIOTY")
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
        ("Plane_Hull",     lambda n, c: make_hull(n, c)),
        ("Plane_Stripe",   lambda n, c: make_stripe(n, c)),
        ("Plane_Glass",    lambda n, c: make_glass(n, c)),
        ("Plane_Wing",     lambda n, c: make_wing(n, c)),
        ("Plane_Prop",     lambda n, c: make_prop(n, c)),
        ("Plane_Vines",    lambda n, c: make_vines(n, c, 6.0)),
        ("Item_Journal",   lambda n, c: make_journal(n, c, 1.1)),
        ("Item_Camera",    lambda n, c: make_camera(n, c, 0.85)),
        ("Item_Flashlight", lambda n, c: make_flashlight(n, c, 0.7)),
        ("Item_Book",      lambda n, c: make_book(n, c, 0.9)),
        ("Item_Map",       lambda n, c: make_map(n, c, 1.0)),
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
    print(f"  Dlugosc kadluba: ~{L:.0f} studs (helikopter ma 40 — ten jest mniejszy)")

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
    print("  2. Kolory w Studio. Hull SPLOWIALY (nie bialy jak helikopter),")
    print("     Stripe zmatowialy pomaranczowy, Vines zielone.")
    print("  3. Ten wrak jest STARY. Helikopter jest SWIEZY. To ma sie")
    print("     roznic z 50 studow, bez czytania napisow.")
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
