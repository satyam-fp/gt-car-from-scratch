import bpy, sys, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[sys.argv.index("--")+1])
o = bpy.data.objects["Body"]
me = o.data
print("DBG mats", [m.name for m in me.materials])
cnt = {}
out = 0
for p in me.polygons:
    nm = me.materials[p.material_index].name
    cnt[nm] = cnt.get(nm, 0) + 1
    c = o.matrix_world @ p.center
    n = o.matrix_world.to_3x3() @ p.normal
    if nm.startswith("Paint") and abs(c.x) > 0.8:
        out += 1 if n.x * c.x > 0 else -1
print("DBG counts", cnt, "outward score", out)
