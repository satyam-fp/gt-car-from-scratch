import bpy, sys
from mathutils import Vector
args = sys.argv[sys.argv.index("--") + 1:]
for path in args:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    tris = 0
    lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        o.data.calc_loop_triangles()
        tris += len(o.data.loop_triangles)
        l = Vector((1e9,) * 3); h = Vector((-1e9,) * 3)
        for v in o.data.vertices:
            p = o.matrix_world @ v.co
            l = Vector(map(min, l, p)); h = Vector(map(max, h, p))
        lo = Vector(map(min, lo, l)); hi = Vector(map(max, hi, h))
        if "driver" in path or "--all" in args:
            print("  ", o.name, [round(v, 3) for v in l], [round(v, 3) for v in h], [m.name for m in o.data.materials if m][:3], len(o.data.loop_triangles))
    print("INFO", path.split("/")[-1], "tris", tris, "lo", [round(v, 3) for v in lo], "hi", [round(v, 3) for v in hi])
    for o in bpy.data.objects:
        if o.name.startswith("Wheel") and o.type == "EMPTY" or o.name in ("WheelFrontL", "WheelRearL"):
            print("  node", o.name, o.type, [round(v, 4) for v in o.matrix_world.translation], [c.name for c in o.children][:6])
