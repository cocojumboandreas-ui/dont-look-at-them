"""
WYSPA / KANIBALE — Kit lasu IGLASTEGO
======================================
(nazwa pliku zostaje kit_dzungli.py dla stabilnosci sciezek —
 zawartosc to swierki, nie dzungla)

ZMIANA vs dzungla: swierki zamiast drzew baldachimowych.

DLACZEGO (to nie kosmetyka):
  Drzewo dzungli = goly pien + korona wysoko. Patrzysz MIEDZY pnie
  i widzisz 100 studs w glab. Swierk ma galezie DO ZIEMI = sciana
  na wysokosci oczu. Cala architektura mapy stoi na tym, ze teren
  jest plaski i LAS robi okluzje. Swierki robia to lepiej.
  Plus: stozek jest tanszy niz pien + kula (57 vs 80 polys).

PODZIAL ROBOTY (bez zmian):
  Blender  -> te modele (raz)
  Studio   -> ~14 tysiecy instancji z mapy gestosci (skrypt CC)

SKAZENIE: ten sam mesh, inny kolor/material w Studio.
  Popiol wypala  -> Dead_01 + czern
  Sol zasala     -> Dead_01 + biel
  Ochra karczuje -> Stump_01 + Log_01

MINA (kosztowala runde): FBX natywnie w CENTYMETRACH, scena Blendera
w metrach -> global_scale=1.0 dawalo x100, a Roblox przycinal do 2048
studs na os, kasujac roznice wysokosci (wszystkie drzewa 2048).
Stad global_scale=0.01 ORAZ Scale_Ruler: szescian 10x10x10 wgrywany
PIERWSZY — jego Size od razu pokazuje mnoznik importu.
Nie mierzyc skali na przycietym modelu.

Origin kazdego modelu w PODSTAWIE (0,0,0). Skala 1:1, 1 jednostka = 1 stud.
"""

import bpy
import bmesh
import math
import random
import os
from mathutils import Vector, Matrix

# ============================================================
# PARAMETRY
# ============================================================

SEED = 7331
EXPORT_DIR = "D:/RobloxProjects/io/bridge/wyspa_export/kit/"
COLLECTION_NAME = "ForestKit"
LAYOUT_SPACING = 40.0

rng = random.Random(SEED)


# ============================================================
# NARZEDZIA
# ============================================================

def _new_mesh_obj(name, coll):
    me = bpy.data.meshes.new(name)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob, me


def _cylinder(bm, z0, z1, r0, r1, sides=6, segments=1,
              cap_bottom=True, cap_top=True, off=(0.0, 0.0)):
    rings = []
    for s in range(segments + 1):
        t = s / segments
        z = z0 + (z1 - z0) * t
        r = r0 + (r1 - r0) * t
        ox, oy = off[0] * t, off[1] * t
        ring = [bm.verts.new((math.cos(2 * math.pi * i / sides) * r + ox,
                              math.sin(2 * math.pi * i / sides) * r + oy,
                              z)) for i in range(sides)]
        rings.append(ring)
    for s in range(segments):
        a, b = rings[s], rings[s + 1]
        for i in range(sides):
            j = (i + 1) % sides
            bm.faces.new((a[i], a[j], b[j], b[i]))
    if cap_bottom:
        bm.faces.new(list(reversed(rings[0])))
    if cap_top:
        bm.faces.new(rings[-1])
    return rings[-1]


def _skirt(bm, z, radius, height, sides=6, droop=0.0, twist=0.0):
    """Pietro galezi swierka: stozek. 6 tris + spod. To jest ta sciana."""
    ring = []
    for i in range(sides):
        a = 2 * math.pi * i / sides + twist
        ring.append(bm.verts.new((math.cos(a) * radius,
                                  math.sin(a) * radius,
                                  z - droop)))
    apex = bm.verts.new((0.0, 0.0, z + height))
    for i in range(sides):
        bm.faces.new((ring[i], ring[(i + 1) % sides], apex))
    bm.faces.new(list(reversed(ring)))
    return apex


def _blob(bm, center, radius, squash=1.0, rough=0.3, subdiv=1):
    """Ikosaedr (subdiv=1 -> 20 scian). Do skal."""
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

def make_spruce(name, coll, height, base_r, skirts):
    """Swierk: pien + stos stozkow. Galezie DO ZIEMI = sciana."""
    ob, me = _new_mesh_obj(name, coll)
    bm = bmesh.new()
    tr = height * 0.028
    _cylinder(bm, 0.0, height * 0.92, tr * 1.4, tr * 0.5, sides=6)
    z_low = height * 0.06
    z_high = height * 0.80
    for i in range(skirts):
        t = i / max(1, skirts - 1)
        z = z_low + (z_high - z_low) * t
        r = base_r * (1.0 - 0.82 * t) * rng.uniform(0.92, 1.08)
        h = height * rng.uniform(0.16, 0.24)
        _skirt(bm, z, r, h, sides=6,
               droop=r * rng.uniform(0.10, 0.22),
               twist=rng.uniform(0, 1.05))
    _skirt(bm, z_high, base_r * 0.16, height * 0.18, sides=6)
    return _finish(ob, me, bm, "Forest_Tree")


def make_pine(name, coll, height, base_r):
    """Sosna: goly pien, korona u gory. Daje LINIE WZROKU —
    kilka procent takich ratuje las przed monotonia."""
    ob, me = _new_mesh_obj(name, coll)
    bm = bmesh.new()
    lean = rng.uniform(-0.05, 0.05)
    off = (math.sin(lean) * height, 0.0)
    _cylinder(bm, 0.0, height * 0.70, height * 0.030, height * 0.020,
              sides=6, segments=2, off=off)
    for i in range(3):
        t = i / 2.0
        z = height * (0.66 + 0.20 * t)
        r = base_r * (1.0 - 0.55 * t)
        _skirt(bm, z, r, height * 0.16, sides=6,
               droop=r * 0.14, twist=rng.uniform(0, 1.05))
    _skirt(bm, height * 0.88, base_r * 0.2, height * 0.14, sides=6)
    return _finish(ob, me, bm, "Forest_Pine")


def make_dead(name, coll, height):
    """Martwy swierk: goly pien + kikuty. Popiol i Sol to samo,
    inny kolor. Sylwetka mocniejsza niz spalona kula."""
    ob, me = _new_mesh_obj(name, coll)
    bm = bmesh.new()
    lean = rng.uniform(-0.12, 0.12)
    off = (math.sin(lean) * height, math.cos(lean) * height * 0.05)
    _cylinder(bm, 0.0, height, height * 0.035, height * 0.008,
              sides=5, segments=3, off=off)
    for _i in range(6):
        t = rng.uniform(0.25, 0.85)
        z = height * t
        a = rng.uniform(0, 2 * math.pi)
        ln = height * rng.uniform(0.10, 0.22) * (1.0 - t * 0.5)
        base = Vector((off[0] * t, off[1] * t, z))
        d = Vector((math.cos(a), math.sin(a), rng.uniform(-0.5, 0.1)))
        d.normalize()
        w = height * 0.008
        p = Vector((-math.sin(a), math.cos(a), 0)) * w
        v0 = bm.verts.new(base + p)
        v1 = bm.verts.new(base - p)
        v2 = bm.verts.new(base + d * ln)
        bm.faces.new((v0, v1, v2))
    return _finish(ob, me, bm, "Forest_Dead")


def make_stump(name, coll, radius, height):
    """Pniak — slad po karczunku Ochry, przyszly surowiec."""
    ob, me = _new_mesh_obj(name, coll)
    bm = bmesh.new()
    _cylinder(bm, 0.0, height, radius, radius * 0.92, sides=7)
    return _finish(ob, me, bm, "Forest_Stump")


def make_fern(name, coll, radius, blades):
    """Podszyt — blokuje wzrok przy samej ziemi."""
    ob, me = _new_mesh_obj(name, coll)
    bm = bmesh.new()
    for k in range(blades):
        a = 2 * math.pi * k / blades + rng.uniform(-0.2, 0.2)
        ln = radius * rng.uniform(0.8, 1.2)
        d = Vector((math.cos(a), math.sin(a), 0.0))
        tip = d * ln + Vector((0, 0, radius * rng.uniform(0.3, 0.7)))
        w = radius * 0.22
        p = Vector((-math.sin(a), math.cos(a), 0.0)) * w
        v0 = bm.verts.new(Vector((0, 0, 0)))
        v1 = bm.verts.new(d * ln * 0.45 + p + Vector((0, 0, radius * 0.5)))
        v2 = bm.verts.new(tip)
        v3 = bm.verts.new(d * ln * 0.45 - p + Vector((0, 0, radius * 0.5)))
        bm.faces.new((v0, v1, v2, v3))
    return _finish(ob, me, bm, "Forest_Fern")


def make_log(name, coll, length, radius):
    ob, me = _new_mesh_obj(name, coll)
    bm = bmesh.new()
    _cylinder(bm, 0.0, length, radius, radius * 0.82, sides=6, segments=2)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0),
                     matrix=Matrix.Rotation(math.radians(90), 3, 'Y'))
    for v in bm.verts:
        v.co.z += radius
    return _finish(ob, me, bm, "Forest_Log")


def make_rock(name, coll, radius):
    ob, me = _new_mesh_obj(name, coll)
    bm = bmesh.new()
    _blob(bm, (0, 0, radius * 0.5), radius,
          squash=rng.uniform(0.45, 0.7), rough=0.55)
    return _finish(ob, me, bm, "Forest_Rock")


def make_ruler(name, coll, size):
    """LINIJKA. Szescian o znanym boku. Wgrywasz PIERWSZY, czytasz Size.
    Nie zgadujesz mnoznika z przycietego modelu."""
    ob, me = _new_mesh_obj(name, coll)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=size)
    for v in bm.verts:
        v.co.z += size * 0.5
    return _finish(ob, me, bm, "Scale_Ruler")


# ============================================================
# RUN
# ============================================================

def main():
    print("=" * 64)
    print("KIT LASU IGLASTEGO")
    print("=" * 64)

    for old_name in (COLLECTION_NAME, "JungleKit"):
        if old_name in bpy.data.collections:
            old = bpy.data.collections[old_name]
            for o in list(old.objects):
                bpy.data.objects.remove(o, do_unlink=True)
            bpy.data.collections.remove(old)

    coll = bpy.data.collections.new(COLLECTION_NAME)
    bpy.context.scene.collection.children.link(coll)
    os.makedirs(bpy.path.abspath(EXPORT_DIR), exist_ok=True)

    specs = [
        ("Spruce_Small_01", lambda n, c: make_spruce(n, c, 15, 3.4, 4)),
        ("Spruce_Small_02", lambda n, c: make_spruce(n, c, 19, 4.0, 5)),
        ("Spruce_Mid_01",   lambda n, c: make_spruce(n, c, 27, 5.2, 6)),
        ("Spruce_Mid_02",   lambda n, c: make_spruce(n, c, 33, 6.0, 6)),
        ("Spruce_Tall_01",  lambda n, c: make_spruce(n, c, 44, 7.4, 7)),
        ("Spruce_Tall_02",  lambda n, c: make_spruce(n, c, 54, 8.6, 8)),
        ("Pine_01",         lambda n, c: make_pine(n, c, 40, 6.0)),
        ("Dead_01",         lambda n, c: make_dead(n, c, 30)),
        ("Stump_01",        lambda n, c: make_stump(n, c, 2.2, 2.0)),
        ("Fern_01",         lambda n, c: make_fern(n, c, 3.2, 5)),
        ("Log_01",          lambda n, c: make_log(n, c, 14, 1.3)),
        ("Rock_01",         lambda n, c: make_rock(n, c, 6.0)),
        ("Scale_Ruler",     lambda n, c: make_ruler(n, c, 10.0)),
    ]

    total = 0
    made = []
    for idx, (name, fn) in enumerate(specs):
        polys = fn(name, coll)
        ob = bpy.data.objects[name]
        ob.location = (idx * LAYOUT_SPACING, 0, 0)
        total += polys
        made.append((name, polys, ob["rbx_tag"]))
        print(f"  {name:17s} {polys:5d} polys   tag={ob['rbx_tag']}")

    print("-" * 64)
    print(f"  Suma: {total} polys w {len(made)} modelach")
    trees = [t for n, t, _ in made if n.startswith("Spruce")]
    avg = sum(trees) / len(trees)
    print(f"  Srednia na swierk: {avg:.0f} polys")
    for k in (10000, 14000, 20000):
        print(f"    {k:6d} swierkow -> ~{k * avg / 1e6:.2f} mln tris")

    exported = []
    for name, _t, _g in made:
        ob = bpy.data.objects[name]
        keep = ob.location.copy()
        ob.location = (0, 0, 0)
        bpy.ops.object.select_all(action='DESELECT')
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        path = bpy.path.abspath(EXPORT_DIR) + name + ".fbx"
        bpy.ops.export_scene.fbx(
            filepath=path,
            use_selection=True,
            apply_unit_scale=True,
            # FBX natywnie w CENTYMETRACH -> bez tego x100 i przyciecie
            # do 2048 studs. Zmierzone: Log_01 14 jednostek -> 1400.00.
            global_scale=0.01,
            object_types={'MESH'},
            mesh_smooth_type='FACE',
            add_leaf_bones=False,
            bake_space_transform=False,
        )
        exported.append(path)
        ob.location = keep
        ob.select_set(False)

    print(f"  Eksport: {len(exported)} FBX -> {EXPORT_DIR}")
    print()
    print("  1. Wgraj Scale_Ruler.fbx PIERWSZY. Size ma byc (10, 10, 10).")
    print("  2. Cokolwiek innego = mnoznik importu. Zglos, nie zgaduj.")
    print("  3. Dopiero potem reszta.")
    print("=" * 64)

    global RESULT
    RESULT = {
        "models": [{"name": n, "polys": t, "tag": g} for n, t, g in made],
        "total_polys": total,
        "avg_spruce": round(avg),
        "files": len(exported),
        "export_dir": EXPORT_DIR,
    }


main()
