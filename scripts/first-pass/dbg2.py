import bpy, sys
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[sys.argv.index("--")+1])
dg = bpy.context.evaluated_depsgraph_get()
for x in (0.26, 0.30, 0.34, 0.38, 0.42):
    for z in (0.86, 0.88, 0.90):
        ok, loc, nor, idx, obj, mw = bpy.context.scene.ray_cast(dg, Vector((x, 3.0, z)), Vector((0, -1, 0)))
        mat = obj.data.materials[obj.data.polygons[idx].material_index].name if ok else None
        print("DBG", x, z, obj.name if ok else None, mat, [round(v, 3) for v in loc] if ok else None)
