# -*- coding: utf-8 -*-
"""build_mech_totem.py — Mech_Totem: totem spleciony z ZYWYCH KORZENI z omszala maska-twarza.
Skrecony pek korzeni w gore + maska (oczy/usta boolean) + zwisajace pnacza. Idol obozu Mech.
~6 szer x ~17 wys. Material Wood, omszaly kolor."""
import sys, math
KIT_DIR = r"D:\RobloxProjects\io\bridge\wyspa_export"
if KIT_DIR not in sys.path:
    sys.path.insert(0, KIT_DIR)
import importlib, kit_common
importlib.reload(kit_common)
from kit_common import *  # noqa
from mathutils import Vector
import bpy


def add_log(bm, p0, p1, r, n=6):
    axis = (p1 - p0)
    if axis.length < 1e-5: return
    axis.normalize()
    up = Vector((0, 0, 1))
    if abs(axis.z) > 0.9: up = Vector((1, 0, 0))
    side = axis.cross(up); side.normalize()
    fwd = axis.cross(side); fwd.normalize()
    a0, a1 = [], []
    for i in range(n):
        a = 2*math.pi*i/n; off = side*(math.cos(a)*r)+fwd*(math.sin(a)*r)
        a0.append(bm.verts.new(p0+off)); a1.append(bm.verts.new(p1+off))
    for i in range(n):
        j=(i+1)%n; bm.faces.new((a0[i],a0[j],a1[j],a1[i]))
    bm.faces.new(a0); bm.faces.new(list(reversed(a1)))


reset_scene()
# skrecony pek korzeni w gore (4 korzenie spiralnie)
bm = bmesh.new()
for k in range(4):
    ph = 2*math.pi*k/4
    pts = []
    for s in range(7):
        z = s*2.2
        rr = 1.6 - s*0.12
        a = ph + s*0.5
        pts.append((rr*math.cos(a), rr*math.sin(a), z))
    for s in range(len(pts)-1):
        add_log(bm, Vector(pts[s]), Vector(pts[s+1]), 0.5, 5)
# zwisajace pnacza
for (x, y, z0) in [(1.4, 0.6, 9), (-1.2, 0.8, 11), (0.3, -1.3, 8)]:
    add_log(bm, Vector((x, y, z0)), Vector((x+0.3, y, z0-3.5)), 0.22, 4)
bm.normal_update()
cm = bpy.data.meshes.new("roots"); bm.to_mesh(cm); bm.free()
roots = bpy.data.objects.new("roots", cm); bpy.context.collection.objects.link(roots)

# MASKA-glowa na szczycie z rzezbiona twarza
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -0.6, 14.2))
head = bpy.context.active_object; head.scale = (4.0, 3.0, 4.4)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
FY = -0.6 - 1.5
def cut(nm, loc, sc):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o=bpy.context.active_object; o.scale=sc
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    m=head.modifiers.new(nm,'BOOLEAN'); m.operation='DIFFERENCE'; m.object=o; m.solver='EXACT'
    bpy.context.view_layer.objects.active=head; bpy.ops.object.modifier_apply(modifier=nm)
    bpy.data.objects.remove(o, do_unlink=True)
cut("eyeL", (-1.0, FY+0.5, 14.9), (1.2,1.4,1.1))
cut("eyeR", (1.0, FY+0.5, 14.9), (1.2,1.4,1.1))
cut("mouth", (0.0, FY+0.5, 12.9), (2.2,1.2,1.0))
parts = [roots, head]
parts.append(box("brow", size=(4.2,1.1,0.9), loc=(0.0, FY-0.1, 16.0)))
parts.append(box("nose", size=(1.0,1.4,2.6), loc=(0.0, FY-0.4, 13.9)))

totem = join(parts, "Mech_Totem")
bevel(totem, width=0.1, segments=2, angle_deg=48)
origin_bottom_center(totem); apply_transforms(totem)
register("Mech_Totem", material="Wood", color_rgb=(62, 60, 40),
         note="Mech: totem z zywych korzeni + omszala maska-twarz. Idol obozu.")
print("MECH_TOTEM_DONE:", export_fbx(totem, "Mech_Totem"))
