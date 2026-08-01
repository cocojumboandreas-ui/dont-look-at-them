# -*- coding: utf-8 -*-
"""probe_blender.py - wypisz wersje Blendera i dostepnosc auto-smooth API."""
import bpy

print("PROBE_VERSION:", bpy.app.version_string, tuple(bpy.app.version))
print("PROBE_has_shade_auto_smooth:",
      hasattr(bpy.ops.object, "shade_auto_smooth"))
me = bpy.data.meshes.new("_probe_mesh")
print("PROBE_mesh_has_use_auto_smooth:", hasattr(me, "use_auto_smooth"))
bpy.data.meshes.remove(me)
print("PROBE_DONE")
