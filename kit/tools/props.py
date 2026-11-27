# Builds the things that stand beside the circuit, by script in Blender,
# and writes each as a binary glTF model for the game:
#
#   Blender --background --disable-autoexec --python games/racing/tools/props.py -- \
#       <out-dir> [human_base_meshes_bundle.blend] [model names...]
#
# Every model faces the road along Blender's -y (the game's +z), stands on
# its origin, and is the size it is in metres, its width along x. Names on
# boards and signs are invented (X1): no real brand, circuit or car.
#
# Surfaces are photographs (Poly Haven, CC0), fetched by `fetch-assets.sh`
# into target/download/textures and made smaller here (prepared/, 256 to
# 512 pixels, JPEG). Printed things (boards, banners, team names, signs)
# are drawn flat in Blender, photographed from the front and weathered
# with a photograph's grain, then laid on as pictures. Without the
# photographs a model is built in flat colours.
#
#   The first corner (T9), the sizes the simulation already has:
#   board_100/200/300   distance boards: a 1.2 x 0.8 m painted face in an
#                       angle frame on two posts, 1.1 m tall
#   marshal             a marshal post on a 3.2 x 2.6 m concrete base:
#                       a hut, roof, rail, steps, flags, extinguisher
#   hoarding_<n>        printed vinyl banners, 6 x 1 m, on a steel frame
#   stand               a grandstand 14.6 m long, 7 m deep, 6.3 m tall,
#                       with about 140 people in it
#   cones               a stack and a few loose cones
#   The pit straight:
#   gantry              the start gantry: posts at x = +-9, lights at 6 m
#                       (lenses "Lamp1".."Lamp5", left to right from the
#                       cars), the circuit's name on top
#   garage              one pit garage, 6 x 14 x 5 m, door half open, lit
#                       inside; twelve stand side by side
#   pit_building        race control, 24 x 14 m, three storeys
#   timing_tower        a 14 m pylon with the first two places lit
#   pit_upper, pit_wall, pit_perch, pit_kit_0..2
#                       one stretch of the pit side built (V12): see
#                       above `pit_upper`
#   main_stand          a grandstand 40 m long, 10 m tall, full of people
#                       drawn as pictures (cards)
#   The land beyond:
#   barn, house, shed, hospitality
#
# `tools/shot.py` draws a model to look at.

import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

args = sys.argv[sys.argv.index("--") + 1:]
out = args[0]
# The people in the stands are shaped from Blender Studio's "Human Base
# Meshes" bundle (CC0); without it the stands are filled with blocks.
bundle = next((a for a in args[1:] if a.endswith(".blend")), None)
# Names after the folder build only those models (for trying one out).
only = [a for a in args[1:] if not a.endswith(".blend")]
wanted = lambda name: not only or any(name.startswith(o) for o in only)

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.environ.get("PROPS_TEXTURES") or os.path.normpath(os.path.join(HERE, "..", "target", "download", "textures"))
PREP = os.path.join(TEX, "prepared")
os.makedirs(PREP, exist_ok=True)
CIRCUIT = "VALMORE PARK"   # the invented circuit

# The photographs: Poly Haven's name and the width the photograph covers
# in metres (Poly Haven's own measure), all CC0. Sources and authors are
# listed beside their download in fetch-assets.sh.
PHOTOS = {
    "paint": ("blue_metal_plate", 2.5),            # weathered painted steel, used as a grey grain
    "shutter": ("painted_metal_shutter", 2.0),
    "cladding": ("exterior_wall_cladding_03", 1.96),
    "concrete": ("concrete_wall_008", 2.71),
    "old concrete": ("concrete_wall_006", 2.0),
    "floor": ("hangar_concrete_floor", 2.0),
    "tread": ("metal_plate", 0.5),
    "corrugated": ("corrugated_iron", 1.12),
    "worn corrugated": ("worn_corrugated_iron", 1.8),
    "rusty corrugated": ("rusty_corrugated_iron", 2.0),
    "planks": ("weathered_planks", 2.0),
    "plaster": ("white_rough_plaster", 1.0),
    "roof tiles": ("roof_tiles_14", 1.5),
    "brick": ("red_brick_plaster_patch_02", 1.5),
    "deck": ("wood_planks_grey", 1.5),
    "green rust": ("green_metal_rust", 1.0),
}
missing = set()


TEXSIZE = [512]


def clear(size=512):
    """An empty scene; photographs at `size` pixels unless asked."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    KIT.clear()
    TEXSIZE[0] = size


def prep(key, kind, size, grey=None):
    """A photograph made `size` pixels square, as a JPEG in prepared/.
    `grey` = (mean, spread) makes it a grey map of its grain, to be
    tinted by a colour."""
    src = PHOTOS[key][0]
    tag = f"{src}_{kind}_{size}" + (f"_g{round(grey[0] * 100)}_{round(grey[1] * 100)}" if grey else "")
    path = os.path.join(PREP, tag + ".jpg")
    if not os.path.exists(path):
        source = os.path.join(TEX, f"{src}_{kind}_1k.jpg")
        if not os.path.exists(source):
            missing.add(source)
            return None
        im = bpy.data.images.load(source)
        im.scale(size, size)
        if grey:
            px = np.empty(size * size * 4, np.float32)
            im.pixels.foreach_get(px)
            px = px.reshape(-1, 4)
            lum = px[:, :3] @ np.array([0.2126, 0.7152, 0.0722], np.float32)
            lum = grey[0] + (lum - lum.mean()) / max(float(lum.std()), 1e-4) * grey[1]
            px[:, :3] = np.clip(lum, 0, 1)[:, None]
            im.pixels.foreach_set(px.ravel())
        im.save(filepath=path, quality=84)
        bpy.data.images.remove(im)
    img = bpy.data.images.load(path, check_existing=True)
    if kind != "diff":
        img.colorspace_settings.name = "Non-Color"
    return img


def grain(key, size=512):
    """A photograph's grain as a grey array (rows bottom up), mean 1."""
    img = prep(key, "diff", size, (0.5, 0.15))
    if img is None:
        return np.ones((size, size), np.float32)
    px = np.empty(size * size * 4, np.float32)
    img.pixels.foreach_get(px)
    return px.reshape(size, size, 4)[:, :, 0] / 0.5


def material(name, colour, rough=0.6, metal=0.0, emit=0.0, cull=False):
    """A plain material: for small things, glass, lamps and lettering."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*colour, 1.0)
    m.use_backface_culling = cull
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*colour, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*colour, 1.0)
        b.inputs["Emission Strength"].default_value = emit
    return m


def photo(name, key, tint=(1, 1, 1), rough=0.7, metal=0.0, size=None, grey=None, normal=True,
          emit=0.0, tile=None, rot=False, cull=False, nsize=None):
    """A material from a photograph, laid on at its real size (or `tile`
    metres) by box mapping when the model is finished. A grey photograph
    (see prep) takes its colour from `tint`; `rot` turns it a quarter."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    src, metres = PHOTOS[key]
    tile = tile or (metres, metres)
    size = size or TEXSIZE[0]
    m = material(name, tint, rough, metal, cull=cull)
    m["tile"] = (float(tile[0]), float(tile[1]), 1.0 if rot else 0.0)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    img = prep(key, "diff", size, grey)
    if img is None:
        return m
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    col = tex.outputs["Color"]
    if tuple(tint) != (1, 1, 1):
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs[0].default_value = 1.0
        nt.links.new(col, mix.inputs[6])
        mix.inputs[7].default_value = (*tint, 1.0)
        col = mix.outputs[2]
    nt.links.new(col, b.inputs["Base Color"])
    if emit:
        nt.links.new(col, b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    if normal:
        nimg = prep(key, "nor_gl", nsize or max(128, size // 2))
        if nimg is not None:
            nt_ = nt.nodes.new("ShaderNodeTexImage")
            nt_.image = nimg
            nm = nt.nodes.new("ShaderNodeNormalMap")
            nt.links.new(nt_.outputs["Color"], nm.inputs["Color"])
            nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    return m


def picture(name, path, rough=0.5, metal=0.0, emit=0.0, cull=False, alpha=False, normal_key=None, nsize=256):
    """A material showing one picture over its faces' own UVs (a sign)."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = material(name, (1, 1, 1), rough, metal, cull=cull)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path, check_existing=True)
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    if emit:
        nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    if alpha:
        cut = nt.nodes.new("ShaderNodeMath")
        cut.operation = "ROUND"
        nt.links.new(tex.outputs["Alpha"], cut.inputs[0])
        nt.links.new(cut.outputs[0], b.inputs["Alpha"])
    if normal_key:
        nimg = prep(normal_key, "nor_gl", nsize)
        if nimg is not None:
            t2 = nt.nodes.new("ShaderNodeTexImage")
            t2.image = nimg
            nm = nt.nodes.new("ShaderNodeNormalMap")
            nm.inputs["Strength"].default_value = 0.6
            nt.links.new(t2.outputs["Color"], nm.inputs["Color"])
            nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    return m


# --- Geometry, gathered per material into bmesh and made objects at the end.
KIT = {}


def bm_for(mat):
    e = KIT.get(mat.name)
    if e is None:
        bm = bmesh.new()
        bm.loops.layers.uv.new("UVMap")
        e = KIT[mat.name] = (mat, bm)
    return e[1]


def placed(at, size=(1, 1, 1), rz=0.0, rx=0.0, ry=0.0):
    return (Matrix.Translation(Vector(at)) @ Euler((rx, ry, rz)).to_matrix().to_4x4()
            @ Matrix.Diagonal((*size, 1.0)))


def box(mat, size, at, rz=0.0, rx=0.0, ry=0.0):
    """A box of `size` centred at `at`, turned rz about z (then rx, ry)."""
    bmesh.ops.create_cube(bm_for(mat), size=1.0, matrix=placed(at, size, rz, rx, ry), calc_uvs=True)


def slab(mat, x0, x1, y0, y1, z0, z1):
    """A box between two corners."""
    box(mat, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


def cyl(mat, r, depth, at, n=12, axis="Z", caps=True, r2=None, smooth=True, rz=0.0):
    rot = {"Z": (0, 0, 0), "X": (0, math.pi / 2, 0), "Y": (math.pi / 2, 0, 0)}[axis]
    bm = bm_for(mat)
    before = set(bm.faces)
    bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=n, radius1=r,
                          radius2=r if r2 is None else r2, depth=depth,
                          matrix=Matrix.Translation(Vector(at)) @ Matrix.Rotation(rz, 4, "Z")
                          @ Euler(rot).to_matrix().to_4x4(), calc_uvs=True)
    if smooth:
        for f in set(bm.faces) - before:
            if len(f.verts) == 4:
                f.smooth = True


def rod(mat, p0, p1, r, n=6, square=False):
    """A round (or square) bar from p0 to p1, open at its ends."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    q = Vector((0, 0, 1)).rotation_difference(d)
    m = Matrix.Translation((p0 + p1) / 2) @ q.to_matrix().to_4x4()
    bm = bm_for(mat)
    if square:
        bmesh.ops.create_cube(bm, size=1.0, matrix=m @ Matrix.Diagonal((2 * r, 2 * r, d.length, 1)), calc_uvs=True)
    else:
        before = set(bm.faces)
        bmesh.ops.create_cone(bm, cap_ends=False, segments=n, radius1=r, radius2=r, depth=d.length, matrix=m)
        for f in set(bm.faces) - before:
            f.smooth = True


def prism(mat, pts, a0, a1, axis="X"):
    """A shape drawn in the plane across `axis` (as (y, z) for x, (x, z)
    for y, (x, y) for z), stretched from a0 to a1 along it."""
    bm = bm_for(mat)

    def v3(p, a):
        if axis == "X":
            return (a, p[0], p[1])
        if axis == "Y":
            return (p[0], a, p[1])
        return (p[0], p[1], a)

    lo = [bm.verts.new(v3(p, a0)) for p in pts]
    hi = [bm.verts.new(v3(p, a1)) for p in pts]
    faces = [bm.faces.new(lo[::-1]), bm.faces.new(hi)]
    n = len(pts)
    for k in range(n):
        j = (k + 1) % n
        faces.append(bm.faces.new((lo[k], lo[j], hi[j], hi[k])))
    bmesh.ops.recalc_face_normals(bm, faces=faces)


def quad(mat, corners, uvs=((0, 0), (1, 0), (1, 1), (0, 1)), facing=None):
    """One face through four corners, with its own UVs; turned to face
    `facing` when given."""
    bm = bm_for(mat)
    vs = [bm.verts.new(c) for c in corners]
    f = bm.faces.new(vs)
    uv = bm.loops.layers.uv["UVMap"]
    for loop, t in zip(f.loops, uvs):
        loop[uv].uv = t
    f.normal_update()
    if facing is not None and f.normal.dot(Vector(facing)) < 0:
        f.normal_flip()
    return f


def sheet(mat, x0, x1, z0, z1, y, nu=1, nv=1, bend=None, flip_back=False):
    """A flat sheet facing -y over x0..x1, z0..z1 at depth y, cut in
    nu x nv and moved along y by bend(u, v) (u, v from 0 to 1); its
    UVs run 0..1 across it as seen from the front."""
    bm = bm_for(mat)
    uv = bm.loops.layers.uv["UVMap"]
    grid = [[bm.verts.new((x0 + (x1 - x0) * i / nu, y + (bend(i / nu, j / nv) if bend else 0.0),
                           z0 + (z1 - z0) * j / nv)) for i in range(nu + 1)] for j in range(nv + 1)]
    for j in range(nv):
        for i in range(nu):
            # Counter-clockwise seen from -y: the face looks toward -y.
            f = bm.faces.new((grid[j][i], grid[j + 1][i], grid[j + 1][i + 1], grid[j][i + 1]))
            for loop, (a, b) in zip(f.loops, ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))):
                loop[uv].uv = (1 - a / nu, b / nv) if flip_back else (a / nu, b / nv)
            f.smooth = bend is not None


def text(body, size, at, mat, rot=(math.pi / 2, 0, 0), depth=0.004, align="CENTER",
         bold=0.0, italic=0.0, spacing=1.0, fit=None):
    """Lettering in Blender's own font, facing -y. `bold` fattens the
    strokes (as a share of the size), `italic` leans them, and `fit`
    (width, height) shrinks the line until it fits that box."""
    bpy.ops.object.text_add(location=at, rotation=rot)
    o = bpy.context.object
    o.data.body = body
    o.data.size = size
    o.data.extrude = depth
    o.data.offset = bold * size
    o.data.shear = italic
    o.data.space_character = spacing
    o.data.resolution_u = 5
    o.data.align_x = align
    o.data.align_y = "CENTER"
    bpy.ops.object.convert(target="MESH")
    o.data.materials.append(mat)
    if fit:
        # The line lies in its own x and y; the object is turned to face -y.
        f = min(1.0, fit[0] / max(o.dimensions.x, 1e-6), fit[1] / max(o.dimensions.y, 1e-6))
        o.scale = (f, f, f)
        bpy.ops.object.transform_apply(scale=True)
    return o


def flat(name, points, y, mat):
    """A flat shape facing -y at depth y, from (x, z) points round its edge."""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(x, y, z) for x, z in points], [], [list(range(len(points)))])
    o = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat)
    return o


def ring(name, centre, outer, inner, y, mat, n=40):
    """A flat ring (or a disc, when inner is 0) facing -y."""
    cx, cz = centre
    verts, faces = [], []
    for k in range(n):
        a = 2 * math.pi * k / n
        verts.append((cx + outer * math.cos(a), y, cz + outer * math.sin(a)))
        verts.append((cx + max(inner, 1e-4) * math.cos(a), y, cz + max(inner, 1e-4) * math.sin(a)))
    for k in range(n):
        j = (k + 1) % n
        faces.append([2 * k, 2 * j, 2 * j + 1, 2 * k + 1])
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    o = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat)
    return o


def chevron(name, x, z, w, h, t, y, mat):
    """A chevron pointing +x, its tip at (x + w, z), arms t thick."""
    return flat(name, [(x, z + h / 2), (x + t, z + h / 2), (x + w, z), (x + t, z - h / 2),
                       (x, z - h / 2), (x + w - t, z)], y, mat)


def slant(name, x0, x1, z0, z1, lean, y, mat):
    """A band leaning forward by `lean` metres over its height."""
    return flat(name, [(x0, z0), (x1, z0), (x1 + lean, z1), (x0 + lean, z1)], y, mat)


def rect(name, x0, z0, x1, z1, y, mat):
    return flat(name, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y, mat)


# --- Printed things: drawn flat, photographed from the front, weathered.
def design(name, region, px, draw, grime=0.06, grime_key="old concrete", grime_tile=2.0, dirt=0.0,
           streaks=0.0, background=(1, 1, 1), seed=1, fmt="JPEG", alpha=False):
    """Draws shapes made by `draw()` (facing -y, at y near 0) inside
    region (x0, z0, x1, z1) metres to a picture `px` pixels wide, then
    weathers it: the grain of a photograph (`grime`), dirt splashed up
    from the bottom (`dirt`), streaks run down from the top. Returns the
    picture's path."""
    scene = bpy.context.scene
    before = set(bpy.data.objects)
    draw()
    x0, z0, x1, z1 = region
    w, h = x1 - x0, z1 - z0
    W, H = px, max(8, round(px * h / w))
    cam = bpy.data.objects.new("design cam", bpy.data.cameras.new("design cam"))
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = max(w, h)
    cam.data.clip_end = 100
    cam.location = ((x0 + x1) / 2, -30, (z0 + z1) / 2)
    cam.rotation_euler = (math.pi / 2, 0, 0)
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "FLAT"
    scene.display.shading.color_type = "MATERIAL"
    scene.display.render_aa = "16"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    if scene.world is None:
        scene.world = bpy.data.worlds.new("design")
    scene.world.color = background
    scene.render.film_transparent = alpha
    scene.render.resolution_x, scene.render.resolution_y = W, H
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    raw = os.path.join(PREP, f"design_{name}_raw.png")
    scene.render.filepath = raw
    bpy.ops.render.render(write_still=True)
    for o in set(bpy.data.objects) - before:
        bpy.data.objects.remove(o)
    im = bpy.data.images.load(raw)
    px_ = np.empty(W * H * 4, np.float32)
    im.pixels.foreach_get(px_)
    bpy.data.images.remove(im)
    img = px_.reshape(H, W, 4)
    rgb = img[:, :, :3]
    rng = np.random.default_rng(seed)
    if grime or dirt or streaks:
        g = grain(grime_key)
        n = g.shape[0]
        # Metres of each pixel, and the photograph's texel there.
        xs = (np.arange(W) + 0.5) / W * w
        zs = (np.arange(H) + 0.5) / H * h
        gi = ((zs / grime_tile * n).astype(int) % n)[:, None]
        gj = ((xs / grime_tile * n).astype(int) % n)[None, :]
        gg = g[gi, gj]
        rgb *= (1 + grime * (gg - 1) / 0.15 * 0.15)[:, :, None]
        if dirt:
            # Splashed from the ground: dense at the bottom, in the grain.
            d = dirt * np.exp(-zs / 0.18)[:, None] * np.clip(0.6 + (gg - 1) * 3, 0, 1.4)
            mud = np.array([0.22, 0.19, 0.15], np.float32)
            rgb[:] = rgb * (1 - d[:, :, None]) + mud * d[:, :, None]
        if streaks:
            cols = rng.random(W)
            cols = np.convolve(cols, np.ones(5) / 5, mode="same")
            s = np.clip((cols - 0.55) * 4, 0, 1)[None, :] * np.exp(-(h - zs) / (0.25 * h))[:, None]
            rgb *= (1 - streaks * s)[:, :, None]
    np.clip(rgb, 0, 1, out=rgb)
    ext = "png" if alpha else "jpg"
    path = os.path.join(PREP, f"design_{name}.{ext}")
    out_im = bpy.data.images.new(f"design_{name}", W, H, alpha=alpha)
    out_im.pixels.foreach_set(img.ravel())
    out_im.file_format = "PNG" if alpha else "JPEG"
    out_im.save(filepath=path, quality=84)
    bpy.data.images.remove(out_im)
    os.remove(raw)
    return path


# --- Finishing: one object, box-mapped photographs, written as .glb.
def uv_box(obj):
    """Lays every photograph on at its real size: each face takes the two
    world axes most across it. Faces whose material has no "tile" keep
    their own UVs."""
    me = obj.data
    tiles = [tuple(m["tile"]) if (m and "tile" in m) else None for m in me.materials]
    uv = me.uv_layers["UVMap"].data
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    lv = np.empty(len(me.loops), np.int64)
    me.loops.foreach_get("vertex_index", lv)
    out_uv = np.empty(len(me.loops) * 2, np.float32)
    uv.foreach_get("uv", out_uv)
    out_uv = out_uv.reshape(-1, 2)
    for p in me.polygons:
        t = tiles[p.material_index]
        if not t:
            continue
        n = p.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        idx = list(p.loop_indices)
        c = co[lv[idx]]
        if ax == 2:
            u, v = c[:, 0], c[:, 1] * (1 if n.z > 0 else -1)
        elif ax == 1:
            u, v = c[:, 0] * (-1 if n.y > 0 else 1), c[:, 2]
        else:
            u, v = c[:, 1] * (1 if n.x > 0 else -1), c[:, 2]
        if t[2]:
            u, v = v, u
        out_uv[idx, 0] = u / t[0]
        out_uv[idx, 1] = v / t[1]
    uv.foreach_set("uv", out_uv.ravel())


def finish(name, people=" people"):
    """Makes the gathered geometry objects, joins everything into one
    object (one part per material, so the game draws few things), lays
    the photographs on and writes the model. The people are a second
    object named `name + people`: the game lets nothing named "people"
    cast a shadow (a stand holds thousands), so the few who stand in the
    sun on the pit lane are named " crew"."""
    scene = bpy.context.scene
    for mname, (mat, bm) in KIT.items():
        me = bpy.data.meshes.new(mname)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(mname, me)
        scene.collection.objects.link(o)
        me.materials.append(mat)
    KIT.clear()
    for o in [o for o in scene.objects if o.type != "MESH"]:
        bpy.data.objects.remove(o)
    meshes = [o for o in scene.objects if o.type == "MESH"]
    # People (coloured by their vertices, no pictures) are kept as a
    # second object without UVs: lighter, and under 65,536 vertices.
    people_ = [o for o in meshes if "Col" in o.data.color_attributes]
    rest = [o for o in meshes if o not in people_]
    for o in meshes:
        if o.data.users > 1:
            o.data = o.data.copy()
        keep = "UVMap" if o in rest else None
        for layer in [l for l in o.data.uv_layers if l.name != keep]:
            o.data.uv_layers.remove(layer)
        if keep and keep not in o.data.uv_layers:
            o.data.uv_layers.new(name=keep)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    joined = []
    for group, label in ((rest, name), (people_, name + people)):
        if not group:
            continue
        bpy.ops.object.select_all(action="DESELECT")
        for o in group:
            o.select_set(True)
        bpy.context.view_layer.objects.active = group[0]
        if len(group) > 1:
            bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active
        o.name = label
        joined.append(o)
    uv_box(joined[0])
    triangles = sum(len(p.vertices) - 2 for o in joined for p in o.data.polygons)
    co = np.concatenate([np.array([v.co[:] for v in o.data.vertices]) for o in joined])
    lo, hi = Vector(co.min(axis=0)), Vector(co.max(axis=0))
    mesh = joined[0].data
    path = f"{out}/{name}.glb"
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_apply=True,
                              export_image_format="AUTO", export_jpeg_quality=84)
    print(f"props {name}: {triangles} triangles, {len(mesh.materials)} materials, "
          f"x {lo.x:.2f}..{hi.x:.2f} y {lo.y:.2f}..{hi.y:.2f} z {lo.z:.2f}..{hi.z:.2f} m, "
          f"{os.path.getsize(path)} bytes")
    if missing:
        print(f"props {name}: photographs missing, flat colours used: {sorted(missing)}")


# Paints and metals used across the models: a grey grain of weathered
# painted steel, tinted.
GRAIN = (0.78, 0.06)


def paint(name, colour, rough=0.55, metal=0.0, tile=2.5, size=None, cull=False):
    return photo(name, "paint", colour, rough, metal, size=size, grey=GRAIN, tile=(tile, tile), cull=cull)


steel = lambda: paint("galvanised steel", (0.62, 0.63, 0.64), 0.42, 0.75, 1.5)
dark_steel = lambda: paint("dark steel", (0.12, 0.125, 0.13), 0.5, 0.6, 1.5)
glass = lambda: material("glass", (0.03, 0.04, 0.05), 0.04, 0.5)
rubber = lambda: material("rubber", (0.018, 0.018, 0.02), 0.85)
black = lambda: material("black paint", (0.02, 0.02, 0.022), 0.45)
white = lambda: material("white paint", (0.82, 0.82, 0.8), 0.5)
concrete = lambda: photo("concrete", "concrete", (1, 1, 1), 0.85)
old_concrete = lambda: photo("old concrete", "old concrete", (1, 1, 1), 0.9)


def bolts(mat, xs, zs, y, r=0.012):
    """Bolt heads facing -y at depth y."""
    for x in xs:
        for z in zs:
            cyl(mat, r, 0.012, (x, y - 0.006, z), n=6, axis="Y", smooth=False)


def railing(mat, p0, p1, height=1.05, posts=None, r=0.024, mid=True):
    """A rail of tubes from p0 to p1 on the floor (z of the points)."""
    p0, p1 = Vector(p0), Vector(p1)
    L = (p1 - p0).length
    k = posts or max(2, int(L / 1.5) + 1)
    up = Vector((0, 0, height))
    for i in range(k):
        p = p0.lerp(p1, i / (k - 1))
        rod(mat, p, p + up, r)
    rod(mat, p0 + up, p1 + up, r * 1.2)
    if mid:
        rod(mat, p0 + up * 0.5, p1 + up * 0.5, r * 0.8)
    rod(mat, p0 + Vector((0, 0, 0.1)), p1 + Vector((0, 0, 0.1)), r * 0.6, square=True)


def stairs(mat, side_mat, x0, x1, y0, z0, y1, z1, steps=None):
    """A steel stair rising from (y0, z0) to (y1, z1) between x0 and x1:
    treads, two stringers and a handrail on both sides."""
    steps = steps or max(2, round(abs(z1 - z0) / 0.19))
    dy = (y1 - y0) / steps
    dz = (z1 - z0) / steps
    for k in range(steps):
        box(mat, (x1 - x0 - 0.04, abs(dy) + 0.03, 0.04), ((x0 + x1) / 2, y0 + dy * (k + 0.5), z0 + dz * (k + 1) - 0.02))
    for x in (x0, x1):
        rod(side_mat, (x, y0, z0 + 0.05), (x, y1, z1 + 0.05), 0.05, square=True)
        rod(side_mat, (x, y0, z0 + 0.95), (x, y1, z1 + 0.95), 0.022)
        rod(side_mat, (x, y0, z0), (x, y0, z0 + 0.95), 0.022)
        rod(side_mat, (x, (y0 + y1) / 2, (z0 + z1) / 2), (x, (y0 + y1) / 2, (z0 + z1) / 2 + 0.95), 0.022)


# People, from Blender Studio's "Human Base Meshes" (CC0): the realistic
# male and female bodies, each given a skeleton by script, weighted
# automatically, posed (seated or standing, in a dozen ways), decimated
# to a few hundred triangles, then dressed by colouring parts of the body:
# a shirt or jacket, trousers or shorts, shoes, skin, hair, a cap or hat.
# Every person is drawn with one material; the colours are the vertices'.
# Joints, in the bodies' own metres (they face -y and stand on z = 0).
JOINTS = {
    "male": dict(hips=((0, 0, 0.8), (0, 0, 1.0)), spine=((0, 0, 1.0), (0, 0.01, 1.22)),
                 chest=((0, 0.01, 1.22), (0, 0, 1.42)), neck=((0, -0.01, 1.42), (0, -0.04, 1.53)),
                 head=((0, -0.04, 1.53), (0, -0.05, 1.69)),
                 clavicle=((0.03, -0.01, 1.4), (0.16, 0.01, 1.38)), upperarm=((0.17, 0.01, 1.37), (0.3, 0, 1.07)),
                 forearm=((0.3, 0, 1.07), (0.365, -0.03, 0.87)), hand=((0.365, -0.03, 0.87), (0.41, -0.08, 0.74)),
                 thigh=((0.095, 0, 0.79), (0.13, -0.01, 0.47)), shin=((0.13, -0.01, 0.47), (0.17, 0.04, 0.085)),
                 foot=((0.17, 0.04, 0.085), (0.19, -0.11, 0.02))),
    "female": dict(hips=((0, 0, 0.84), (0, 0, 1.0)), spine=((0, 0, 1.0), (0, 0.01, 1.2)),
                   chest=((0, 0.01, 1.2), (0, 0, 1.39)), neck=((0, -0.02, 1.39), (0, -0.045, 1.5)),
                   head=((0, -0.045, 1.5), (0, -0.06, 1.64)),
                   clavicle=((0.03, 0, 1.37), (0.15, 0.01, 1.345)), upperarm=((0.165, 0.01, 1.335), (0.275, 0.01, 1.08)),
                   forearm=((0.275, 0.01, 1.08), (0.36, -0.01, 0.87)), hand=((0.36, -0.01, 0.87), (0.4, -0.07, 0.72)),
                   thigh=((0.09, 0, 0.84), (0.11, -0.01, 0.46)), shin=((0.11, -0.01, 0.46), (0.125, 0.03, 0.08)),
                   foot=((0.125, 0.03, 0.08), (0.13, -0.1, 0.02))),
}
PARENT = dict(hips=None, spine="hips", chest="spine", neck="chest", head="neck", clavicle="chest",
              upperarm="clavicle", forearm="upperarm", hand="forearm", thigh="hips", shin="thigh", foot="shin")
SIDED = ("clavicle", "upperarm", "forearm", "hand", "thigh", "shin", "foot")
BONES = [b for b in PARENT if b not in SIDED] + [f"{b}.{s}" for s in "LR" for b in SIDED]

# Parts of a person, each coloured on its own (material index while built).
FACE, CROWN, HAIR, NAPE, TORSO, UPPERARM, FOREARM, HAND, HIPS, SHIN, FOOT, BRIM = range(12)

# Poses: for each bone, the way it points (x right of the person's own
# left, -y forward, z up); a ".R" bone mirrors its ".L" unless given. A
# third number on the head turns it.
SIT = {"thigh.L": (0.1, -1, -0.12), "shin.L": (0.03, -0.12, -1), "foot.L": (0, -1, -0.3)}
LAP = {"upperarm.L": (0.1, -0.3, -1), "forearm.L": (-0.15, -1, -0.15), "hand.L": (-0.1, -1, -0.45)}
UP = {"upperarm.L": (0.35, -0.1, 1), "forearm.L": (0.12, -0.1, 1), "hand.L": (0.1, 0, 1)}
CAMERA = {"upperarm.L": (0.25, -0.75, -0.6), "forearm.L": (-0.4, -0.3, 1), "hand.L": (-0.3, -0.3, 1)}
FOLD = {"upperarm.L": (0.15, -0.15, -1), "forearm.L": (-1, -0.35, 0.18), "hand.L": (-1, 0, 0.1)}
CLAP = {"upperarm.L": (0.1, -0.55, -1), "forearm.L": (-0.55, -1, 0.65), "hand.L": (-0.5, -1, 0.5)}
POINT = {"upperarm.L": (0.15, -1, 0.3), "forearm.L": (0.05, -1, 0.4), "hand.L": (0, -1, 0.3)}
HIPS_HANDS = {"upperarm.L": (0.75, 0.15, -0.65), "forearm.L": (-0.7, -0.1, -0.5), "hand.L": (-0.6, 0, -0.6)}
DOWN = {"upperarm.L": (0.14, 0.03, -1), "forearm.L": (0.06, -0.2, -1)}


def right(arm):   # the same pose on the other arm
    return {k.replace(".L", ".R"): v for k, v in arm.items()}


def both(arm):
    return {**arm, **right(arm)}


def upright(lean=0.0, look=0.0):
    return {"spine": (0, 0.04 - lean, 1), "chest": (0, 0.02 - lean, 1), "neck": (0, -0.28, 1), "head": (0, -0.05, 1, look)}


POSES = {
    "sit": {**SIT, **upright(), **both(LAP)},
    "sit_lean": {**SIT, **upright(0.45), "neck": (0, -0.2, 1), "head": (0, -0.1, 1, 0.2),
                 **both({"upperarm.L": (0.05, -0.35, -1), "forearm.L": (-0.35, -1, 0.15), "hand.L": (-0.4, -1, 0)})},
    "sit_cheer": {**SIT, **upright(look=0.1), **both(UP), "head": (0, 0.15, 1)},
    "sit_wave": {**SIT, **upright(look=-0.3), **UP, **right(LAP)},
    "sit_camera": {**SIT, **upright(0.1), **both(CAMERA)},
    "sit_fold": {**SIT, **upright(-0.12, 0.35), **FOLD, **right({**FOLD, "forearm.L": (-1, -0.45, 0.28)})},
    "sit_back": {**SIT, **upright(-0.25, -0.4), **both(LAP), "upperarm.R": (0.4, 0.1, -1), "forearm.R": (0.1, -1, -0.4)},
    "sit_clap": {**SIT, **upright(0.08, 0.15), **both(CLAP)},
    "sit_point": {**SIT, **upright(0.05, 0.4), **POINT, **right(LAP)},
    "stand": {**upright(look=0.2), **both(DOWN)},
    "stand_cheer": {**upright(look=-0.1), **both(UP)},
    "stand_hips": {**upright(look=0.4), **both(HIPS_HANDS)},
    "stand_camera": {**upright(0.05), **both(CAMERA)},
}


# A driver in a car's single middle seat: lying back, legs out to the
# pedals, both hands on the wheel (the fifth panel's critic, item 1: "the
# cockpit shows a see-through lattice and no driver").
DRIVE = {"thigh.L": (0.1, -1, 0.16), "shin.L": (0.02, -1, -0.12), "foot.L": (0, -0.35, 1),
         "spine": (0, 0.62, 1), "chest": (0, 0.42, 1), "neck": (0, 0.0, 1), "head": (0, -0.12, 1),
         "upperarm.L": (0.22, -1, -0.15), "forearm.L": (-0.32, -1, 0.42), "hand.L": (-0.2, -1, 0.3)}


def mirrored(pose):
    """The pose with every ".R" bone pointing as its side needs: a ".R"
    given is written as if for the left, and a ".L" alone is copied."""
    out = {}
    for k, v in pose.items():
        out[k] = (-v[0], *v[1:]) if k.endswith(".R") else v
        if k.endswith(".L") and k[:-2] + ".R" not in pose:
            out[k[:-2] + ".R"] = (-v[0], *v[1:])
    return out


def rig(kind, source):
    """The body, its skeleton and its weights."""
    body = bpy.data.objects[source]
    bpy.context.scene.collection.objects.link(body)
    body.location = (0, 0, 0)
    body.modifiers.clear()
    data = bpy.data.armatures.new(kind)
    arm = bpy.data.objects.new(kind, data)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for name in BONES:
        base, _, side = name.partition(".")
        head, tail = JOINTS[kind][base]
        flip = -1 if side == "R" else 1
        b = data.edit_bones.new(name)
        b.head = (head[0] * flip, head[1], head[2])
        b.tail = (tail[0] * flip, tail[1], tail[2])
        parent = PARENT[base]
        if parent:
            b.parent = data.edit_bones[parent + (f".{side}" if parent in SIDED else "")]
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.select_all(action="DESELECT")
    body.select_set(True)
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    return body, arm


def dress_regions(body):
    """Which part of a person each face is, from its strongest bone."""
    mesh = body.data
    names = {g.index: g.name.split(".")[0] for g in body.vertex_groups}
    strongest = []
    for v in mesh.vertices:
        best = max(v.groups, key=lambda g: g.weight, default=None)
        strongest.append(names[best.group] if best else "hips")
    zs = [v.co.z for v in mesh.vertices]
    top = max(zs)
    head_vs = [v.co for v, s in zip(mesh.vertices, strongest) if s == "head"]
    head_y = sum(c.y for c in head_vs) / max(len(head_vs), 1)
    waist = top * 0.585
    for p in mesh.polygons:
        votes = {}
        for i in p.vertices:
            votes[strongest[i]] = votes.get(strongest[i], 0) + 1
        bone = max(votes, key=votes.get)
        c = p.center
        if bone == "head":
            part = CROWN if c.z > top - 0.085 else HAIR if (c.y > head_y + 0.02 and c.z > top - 0.2) else FACE
        elif bone == "neck":
            part = NAPE if c.y > head_y + 0.03 else FACE
        elif bone in ("chest", "spine", "clavicle"):
            part = TORSO
        elif bone == "hips":
            part = TORSO if c.z > waist else HIPS
        else:
            part = dict(upperarm=UPPERARM, forearm=FOREARM, hand=HAND, thigh=HIPS, shin=SHIN, foot=FOOT)[bone]
        p.material_index = part


def pose_matrices(arm, pose):
    """Each bone's matrix in the skeleton's space for a pose."""
    P = {}
    for name in BONES:
        b = arm.data.bones[name]
        rest = b.matrix_local
        inherited = P[b.parent.name] @ b.parent.matrix_local.inverted() @ rest if b.parent else rest.copy()
        if name in pose:
            want = pose[name]
            now = (inherited.to_3x3() @ Vector((0, 1, 0))).normalized()
            turn = now.rotation_difference(Vector(want[:3]).normalized()).to_matrix()
            if len(want) > 3:
                turn = Matrix.Rotation(want[3], 3, "Z") @ turn
            m = (turn @ inherited.to_3x3()).to_4x4()
            m.translation = inherited.translation
            P[name] = m
        else:
            P[name] = inherited
    return P


def template(kind, body, arm, name, pose, triangles):
    """A posed, decimated person, its origin where it meets its seat
    (seated) or the ground (standing)."""
    o = body.copy()
    o.data = body.data.copy()
    o.parent = None
    bpy.context.scene.collection.objects.link(o)
    P = pose_matrices(arm, mirrored(pose))
    for bname in BONES:
        b, pb = arm.data.bones[bname], arm.pose.bones[bname]
        local = b.parent.matrix_local.inverted() @ b.matrix_local if b.parent else b.matrix_local
        parent = P[b.parent.name] if b.parent else Matrix()
        pb.rotation_mode = "QUATERNION"
        pb.matrix_basis = local.inverted() @ parent.inverted() @ P[bname]
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    for mod in list(o.modifiers):
        mod.object = arm
        bpy.ops.object.modifier_apply(modifier=mod.name)
    for pb in arm.pose.bones:
        pb.matrix_basis = Matrix()
    o.vertex_groups.clear()
    mod = o.modifiers.new("fewer", "DECIMATE")
    mod.ratio = triangles / (2 * len(o.data.polygons))
    bpy.ops.object.modifier_apply(modifier=mod.name)
    vs = [v.co.copy() for v in o.data.vertices]
    hip = (P["thigh.L"].translation + P["thigh.R"].translation) / 2
    if name.startswith("sit"):
        near = [c for c in vs if abs(c.y - hip.y) < 0.15 and abs(c.x) < 0.22 and c.z < hip.z + 0.05]
        bottom = min(c.z for c in near)
        back = max(c.y for c in vs if c.z < bottom + 0.22 and abs(c.x) < 0.22)
        origin = Vector((hip.x, back, bottom))
    else:
        origin = Vector((hip.x, hip.y, min(c.z for c in vs)))
    o.data.transform(Matrix.Translation(-origin))
    for p in o.data.polygons:
        p.use_smooth = True
    feet = min(c.z for c in vs) - origin.z
    head = Matrix.Translation(-origin) @ P["head"] @ arm.data.bones["head"].matrix_local.inverted()
    print(f"props person {kind} {name}: {len(o.data.polygons)} faces, feet {feet:+.2f} m below the seat"
          if name.startswith("sit") else f"props person {kind} {name}: {len(o.data.polygons)} faces")
    return dict(obj=o, kind=kind, name=name, head=head, top=JOINTS[kind]["head"][1][2])


# Clothes and people, as linear colours.
# A crowd at a race in late summer is mostly dark, white and grey, with
# denim and khaki, and here and there a team's colour, not confetti (the
# fifth panel's critic, item 10): about half dark, a quarter pale, the
# rest muted; the team colours toned down.
TOPS = [(0.02, 0.02, 0.02), (0.02, 0.02, 0.02), (0.02, 0.02, 0.025), (0.01, 0.015, 0.05),
        (0.01, 0.02, 0.06), (0.04, 0.05, 0.08), (0.08, 0.08, 0.085), (0.13, 0.13, 0.14),
        (0.05, 0.06, 0.04), (0.09, 0.06, 0.04), (0.6, 0.6, 0.58), (0.7, 0.7, 0.68),
        (0.45, 0.45, 0.44), (0.3, 0.3, 0.31), (0.12, 0.2, 0.33), (0.2, 0.17, 0.1),
        (0.3, 0.24, 0.14), (0.06, 0.13, 0.08), (0.35, 0.03, 0.03), (0.04, 0.08, 0.25),
        (0.45, 0.12, 0.02), (0.25, 0.04, 0.06)]
LEGS = [(0.04, 0.07, 0.15), (0.04, 0.07, 0.15), (0.02, 0.03, 0.07), (0.02, 0.02, 0.02), (0.33, 0.26, 0.15),
        (0.13, 0.13, 0.14), (0.01, 0.02, 0.06)]
SHORTS = [(0.33, 0.26, 0.15), (0.55, 0.55, 0.53), (0.04, 0.07, 0.15), (0.02, 0.02, 0.02)]
SHOES = [(0.75, 0.75, 0.73), (0.75, 0.75, 0.73), (0.02, 0.02, 0.02), (0.1, 0.05, 0.025), (0.25, 0.25, 0.26)]
SKINS = [(0.78, 0.52, 0.4), (0.7, 0.45, 0.33), (0.6, 0.37, 0.25), (0.46, 0.28, 0.16), (0.27, 0.14, 0.07),
         (0.13, 0.065, 0.035), (0.06, 0.03, 0.018)]
HAIRS = [(0.01, 0.008, 0.006), (0.03, 0.015, 0.008), (0.09, 0.045, 0.02), (0.42, 0.28, 0.11),
         (0.32, 0.32, 0.31), (0.18, 0.045, 0.015)]
CAPS = [(0.35, 0.03, 0.03), (0.01, 0.02, 0.1), (0.02, 0.02, 0.02), (0.6, 0.6, 0.58), (0.02, 0.02, 0.02),
        (0.04, 0.08, 0.25), (0.06, 0.13, 0.08)]


def person(t, rng, at, turn, scale):
    """One person from a template: dressed, turned, scaled and placed."""
    o = t["obj"].copy()
    o.data = t["obj"].data.copy()
    bpy.context.scene.collection.objects.link(o)
    skin, top, hair = rng.choice(SKINS), rng.choice(TOPS), rng.choice(HAIRS)
    colours = {FACE: skin, HAND: skin, NAPE: skin, TORSO: top, UPPERARM: top,
               FOREARM: top if rng.random() < 0.55 else skin,
               HIPS: rng.choice(LEGS), SHIN: None, FOOT: rng.choice(SHOES), CROWN: hair, HAIR: hair}
    if rng.random() < 0.2:      # sleeves of another colour: a team jacket
        colours[UPPERARM] = colours[FOREARM] = rng.choice(TOPS)
    if rng.random() < 0.2:      # shorts
        colours[HIPS] = rng.choice(SHORTS)
        colours[SHIN] = skin
    else:
        colours[SHIN] = colours[HIPS]
    if t["kind"] == "female" and rng.random() < 0.55:
        colours[NAPE] = hair    # long hair
    elif t["kind"] == "male" and rng.random() < 0.15:
        colours[CROWN] = skin   # bald
    hat = rng.random()
    brim = None
    if hat < 0.3:               # a cap, its peak forward
        colours[CROWN] = rng.choice(CAPS)
        brim = ("cap", colours[CROWN])
    elif hat < 0.38:            # a sun hat
        colours[CROWN] = colours[HAIR] = rng.choice([(0.6, 0.55, 0.4), (0.8, 0.8, 0.76), (0.1, 0.1, 0.12)])
        brim = ("hat", colours[CROWN])
    mesh = o.data
    parts = np.zeros(len(mesh.polygons), dtype=np.int32)
    mesh.polygons.foreach_get("material_index", parts)
    sizes = np.zeros(len(mesh.polygons), dtype=np.int32)
    mesh.polygons.foreach_get("loop_total", sizes)
    table = np.array([(*colours.get(k, (1, 1, 1)), 1.0) for k in range(12)], dtype=np.float32)
    attr = mesh.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    attr.data.foreach_set("color", table[np.repeat(parts, sizes)].ravel())
    mesh.polygons.foreach_set("material_index", np.zeros(len(mesh.polygons), dtype=np.int32))
    mesh.materials.clear()
    mesh.materials.append(crowd_material())
    if brim:
        kind, colour = brim
        h = t["top"]
        if kind == "cap":
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1.0)
            bmesh.ops.scale(bm, vec=(0.17, 0.1, 0.012), verts=bm.verts)
            bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(-0.15, 3, "X"), verts=bm.verts)
            front = -0.05 if t["kind"] == "male" else -0.065
            bmesh.ops.translate(bm, vec=(0, front - 0.12, h - 0.07), verts=bm.verts)
        else:
            bm = bmesh.new()
            bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.19, radius2=0.15, depth=0.03)
            front = -0.05 if t["kind"] == "male" else -0.065
            bmesh.ops.translate(bm, vec=(0, front + 0.005, h - 0.06), verts=bm.verts)
            crown = bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.11, radius2=0.09, depth=0.09)
            bmesh.ops.translate(bm, vec=(0, front + 0.005, h - 0.01), verts=crown["verts"])
        bmesh.ops.transform(bm, matrix=t["head"], verts=bm.verts)
        extra = bpy.data.meshes.new("brim")
        bm.to_mesh(extra)
        bm.free()
        start = len(mesh.vertices)
        add = bpy.data.objects.new("brim", extra)
        bpy.context.scene.collection.objects.link(add)
        a2 = extra.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
        a2.data.foreach_set("color", list((*colour, 1.0)) * len(extra.loops))
        extra.materials.append(crowd_material())
        bpy.ops.object.select_all(action="DESELECT")
        add.select_set(True)
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.join()
    o.data.transform(Matrix.Diagonal((scale, scale, scale, 1.0)))
    o.data.transform(Matrix.Rotation(turn, 4, "Z"))
    o.location = at
    return o


def driver(number, suit, trim, at=(0.0, -0.22, 0.13), scale=0.95):
    """A driver for a car of `number`, in overalls of its colours with a
    helmet, as the Car Concept's seat has it (Blender's axes: -y ahead,
    z up, the car's own origin), to be drawn inside the car."""
    with bpy.data.libraries.load(bundle) as (src, dst):
        dst.objects = ["GEO-body_male_realistic"]
    body, arm = rig("male", "GEO-body_male_realistic")
    dress_regions(body)
    t = template("male", body, arm, "sit_drive", DRIVE, 1400)
    bpy.data.objects.remove(body)
    bpy.data.objects.remove(arm)
    o = t["obj"]
    boots = (0.02, 0.02, 0.02)
    # Gloves in the brighter of the car's two colours: black ones on a black
    # wheel in a dark cabin were "no hands" to the cars' critic.
    gloves = max((suit, trim), key=lambda c: 0.21 * c[0] + 0.72 * c[1] + 0.07 * c[2])
    gloves = tuple(max(v, 0.06) for v in gloves)
    colours = {FACE: (0.05, 0.05, 0.06), HAND: gloves, NAPE: (0.05, 0.05, 0.06), TORSO: suit,
               UPPERARM: suit, FOREARM: trim, HIPS: suit, SHIN: suit, FOOT: boots, CROWN: (0.9, 0.9, 0.88),
               HAIR: (0.9, 0.9, 0.88)}
    mesh = o.data
    parts = np.zeros(len(mesh.polygons), dtype=np.int32)
    mesh.polygons.foreach_get("material_index", parts)
    sizes = np.zeros(len(mesh.polygons), dtype=np.int32)
    mesh.polygons.foreach_get("loop_total", sizes)
    table = np.array([(*colours.get(k, (1, 1, 1)), 1.0) for k in range(12)], dtype=np.float32)
    attr = mesh.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    attr.data.foreach_set("color", table[np.repeat(parts, sizes)].ravel())
    mesh.polygons.foreach_set("material_index", np.zeros(len(mesh.polygons), dtype=np.int32))
    mesh.materials.clear()
    mesh.materials.append(crowd_material())
    mesh.transform(Matrix.Diagonal((scale, scale, scale, 1.0)))
    o.location = at
    # The helmet (the cars' critic: "a blank white helmet: no visor"): one
    # shell whose faces are given out by where they are: a dark visor across
    # the front, a brow band in the suit's colour all round above it, a
    # stripe in the trim's over the crown and down the back, white between.
    head = Matrix.Translation(Vector(at)) @ Matrix.Diagonal((scale, scale, scale, 1.0)) @ t["head"]
    top = t["top"]
    centre = head @ Vector((0, -0.01, top - 0.115))
    shell = material(f"helmet {number}", (0.85, 0.85, 0.83), 0.3)
    band = material(f"helmet band {number}", suit, 0.3)
    stripe = material(f"helmet stripe {number}", tuple(max(v, 0.05) for v in trim), 0.3)
    visor = material("visor", (0.012, 0.012, 0.016), 0.06, 0.7)
    tmp = bmesh.new()
    bmesh.ops.create_uvsphere(tmp, u_segments=24, v_segments=16, radius=0.145,
                              matrix=Matrix.Translation(centre) @ Matrix.Diagonal((1.0, 1.12, 1.0, 1.0)))
    made = {}
    for f in tmp.faces:
        c = f.calc_center_median() - centre
        ahead = -c.y
        if ahead > 0.03 and -0.050 < c.z < 0.022:
            mat = visor
        elif 0.022 <= c.z < 0.056:
            mat = band
        elif abs(c.x) < 0.03 and (c.z >= 0.056 or ahead < 0 and c.z > -0.06):
            mat = stripe
        else:
            mat = shell
        bm = bm_for(mat)
        vs = []
        for v in f.verts:
            key = (mat.name, v.index)
            if key not in made:
                made[key] = bm.verts.new(v.co)
            vs.append(made[key])
        bm.faces.new(vs).smooth = True
    tmp.free()
    print(f"props driver {number}: head at {tuple(round(v, 2) for v in centre)}")


def crowd_material():
    m = bpy.data.materials.get("crowd")
    if m:
        return m
    m = bpy.data.materials.new("crowd")
    m.use_nodes = True
    nodes = m.node_tree.nodes
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.85
    col = nodes.new("ShaderNodeVertexColor")
    col.layer_name = "Col"
    m.node_tree.links.new(col.outputs["Color"], bsdf.inputs["Base Color"])
    return m




def make_templates():
    """Every pose of both bodies, dressed parts marked, decimated."""
    with bpy.data.libraries.load(bundle) as (src, dst):
        dst.objects = ["GEO-body_male_realistic", "GEO-body_female_realistic"]
    templates = []
    for kind, source in (("male", "GEO-body_male_realistic"), ("female", "GEO-body_female_realistic")):
        body, arm = rig(kind, source)
        dress_regions(body)
        for name, pose in POSES.items():
            templates.append(template(kind, body, arm, name, pose, 420 if name.startswith("sit") else 520))
        bpy.data.objects.remove(body)
        bpy.data.objects.remove(arm)
    return templates


def seated_weights(seated):
    # Plain sitting is the commonest pose; cheering and the rest are fewer.
    return [5 if t["name"] == "sit" else 3 if t["name"] in ("sit_lean", "sit_fold", "sit_back") else 1.4
            for t in seated]


def seat(mat, x, y, f, w=0.44):
    """A moulded seat: pan and back in one bent shape, its pan 0.44 above
    the tread at f, its back's front face 0.19 behind the row's middle."""
    prism(mat, [(y + dy, f + dz) for dy, dz in ((-0.21, 0.38), (-0.2, 0.445), (0.13, 0.435), (0.19, 0.8),
                                               (0.235, 0.795), (0.2, 0.4), (0.12, 0.375))], x - w / 2, x + w / 2)


def thin_seat(mat, x, y, f, w=0.44):
    """A seat as a moulded shell, two faces (pan and back) sharing an
    edge: for big stands, where a seat is a few pixels."""
    bm = bm_for(mat)
    uv = bm.loops.layers.uv["UVMap"]
    pts = [(-0.21, 0.445), (0.14, 0.43), (0.22, 0.8)]
    vs = [[bm.verts.new((x + sx * w / 2, y + py, f + pz)) for py, pz in pts] for sx in (-1, 1)]
    for a, b in ((0, 1), (1, 2)):
        face = bm.faces.new((vs[0][a], vs[1][a], vs[1][b], vs[0][b]))
        for loop in face.loops:
            loop[uv].uv = (loop.vert.co.x, loop.vert.co.z)


# --- Distance boards: a painted steel face in an angle frame, printed on
# both sides, on two galvanised posts. Its box in the simulation is 1.2
# wide, 1.1 tall, 0.12 deep.
def board(metres):
    clear(256)
    def draw():
        w, b = material("board white", (0.85, 0.85, 0.82)), material("board black", (0.015, 0.015, 0.017))
        rect("field", -0.6, 0.3, 0.6, 1.1, 0.0, w)
        for x0, z0, x1, z1 in ((-0.6, 1.04, 0.6, 1.1), (-0.6, 0.3, 0.6, 0.36), (-0.6, 0.3, -0.54, 1.1), (0.54, 0.3, 0.6, 1.1)):
            rect("border", x0, z0, x1, z1, -0.001, b)
        text(str(metres), 0.56, (0, -0.002, 0.69), b, depth=0, bold=0.04, spacing=1.05, fit=(0.98, 0.5))
    face = design(f"board_{metres}", (-0.6, 0.3, 0.6, 1.1), 384, draw, grime=0.07, grime_key="paint",
                  grime_tile=1.3, dirt=0.35, streaks=0.12, seed=metres)
    pic = picture(f"board {metres} face", face, rough=0.45, normal_key="paint")
    s, d = steel(), dark_steel()
    sheet(pic, -0.585, 0.585, 0.315, 1.085, -0.012)
    sheet(pic, -0.585, 0.585, 0.315, 1.085, 0.012, flip_back=True)
    for f in [f for f in bm_for(pic).faces if f.calc_center_median().y > 0]:
        f.normal_flip()
    box(d, (1.17, 0.02, 0.77), (0, 0, 0.7))
    # The angle frame, front and back, and its bolts.
    for y in (-0.016, 0.016):
        for z in (0.305, 1.095):
            box(s, (1.2, 0.012, 0.03), (0, y, z))
        for x in (-0.592, 0.592):
            box(s, (0.03, 0.012, 0.8), (x, y, 0.7))
    bolts(s, (-0.57, 0.57), (0.325, 1.075), -0.022, 0.01)
    for x in (-0.42, 0.42):
        box(s, (0.05, 0.04, 1.06), (x, 0.042, 0.53))
        box(old_concrete(), (0.16, 0.12, 0.06), (x, 0.042, 0.02))
        for z in (0.45, 0.95):
            box(d, (0.07, 0.03, 0.05), (x, 0.022, z))     # clamps
    finish(f"board_{metres}")


for metres in (100, 200, 300):
    if wanted(f"board_{metres}"):
        board(metres)


# --- A marshal post: a concrete base, a painted steel hut with a window
# band toward the road and an orange band, a roof with a gutter, a tread
# plate platform with a rail, steps at the back, flags in a rack, an
# extinguisher and the post's number. 3.2 by 2.6 m on its base, 3.4 tall.
def marshal():
    clear(256)

    def draw_number():
        o = material("post orange", (0.9, 0.3, 0.02))
        w = material("post white", (0.9, 0.9, 0.88))
        b = material("post black", (0.015, 0.015, 0.017))
        rect("field", -0.45, 0, 0.45, 0.6, 0, o)
        rect("panel", -0.4, 0.05, 0.4, 0.55, -0.001, w)
        text("POST", 0.12, (0, -0.002, 0.46), b, depth=0, bold=0.03, spacing=1.2, fit=(0.7, 0.1))
        text("12", 0.34, (0, -0.002, 0.23), b, depth=0, bold=0.05, fit=(0.7, 0.3))
    number = picture("post number", design("marshal_number", (-0.45, 0, 0.45, 0.6), 256, draw_number,
                                           grime=0.08, grime_key="paint", streaks=0.2, seed=3), 0.5)
    c = old_concrete()
    hut = paint("hut white", (0.86, 0.86, 0.83), 0.55, tile=2.0)
    band = paint("marshal orange", (0.9, 0.3, 0.025), 0.5, tile=2.0)
    roof = photo("roof sheet", "corrugated", (0.55, 0.56, 0.58), 0.5, 0.6, tile=(1.12, 1.12), rot=True)
    tread = photo("tread plate", "tread", (1, 1, 1), 0.45, 0.8, size=256, tile=(0.5, 0.5))
    s, d, g = steel(), dark_steel(), glass()
    frame = paint("window frame", (0.25, 0.26, 0.27), 0.4, 0.5)
    box(c, (3.2, 2.6, 1.0), (0, 0, 0.5))
    box(c, (3.3, 2.7, 0.12), (0, 0, 0.06))                       # a wider footing
    # The hut: four walls round a window band, so the glass sits back.
    x0, x1, y0, y1, z0, z1 = -1.3, 1.3, -0.7, 1.2, 1.0, 3.1
    slab(hut, x0, x1, y0, y0 + 0.08, z0, 2.05)
    slab(hut, x0, x1, y0, y0 + 0.08, 2.85, z1)
    for x in (x0, x1 - 0.12):
        slab(hut, x, x + 0.12, y0, y0 + 0.08, 2.05, 2.85)
    slab(hut, x0, x1, y1 - 0.08, y1, z0, z1)
    for x in (x0, x1 - 0.08):
        slab(hut, x, x + 0.08, y0, y1, z0, 2.1)
        slab(hut, x, x + 0.08, y0, y1, 2.8, z1)
        slab(hut, x, x + 0.08, y0, y0 + 0.35, 2.1, 2.8)
        slab(hut, x, x + 0.08, y1 - 0.35, y1, 2.1, 2.8)
    slab(g, x0 + 0.1, x1 - 0.1, y0 + 0.03, y0 + 0.05, 2.05, 2.85)
    for x in (x0 + 0.03, x1 - 0.03):
        slab(g, x - 0.01, x + 0.01, y0 + 0.35, y1 - 0.35, 2.1, 2.8)
    # Window frames: sills, heads and mullions.
    slab(frame, x0 + 0.1, x1 - 0.1, y0 - 0.01, y0 + 0.03, 2.02, 2.08)
    slab(frame, x0 + 0.1, x1 - 0.1, y0 - 0.06, y0 + 0.03, 1.99, 2.03)
    slab(frame, x0 + 0.1, x1 - 0.1, y0 - 0.01, y0 + 0.03, 2.82, 2.88)
    for x in (-0.65, 0, 0.65):
        slab(frame, x - 0.025, x + 0.025, y0 - 0.005, y0 + 0.03, 2.05, 2.85)
    for x in (x0 - 0.005, x1 + 0.005):
        slab(frame, x - 0.02, x + 0.02, y0 + 0.33, y1 - 0.33, 2.08, 2.12)
        slab(frame, x - 0.02, x + 0.02, y0 + 0.33, y1 - 0.33, 2.78, 2.82)
    slab(band, x0 - 0.01, x1 + 0.01, y0 - 0.01, y1 + 0.01, 1.15, 1.4)
    # A door at the back, with its frame and handle.
    slab(frame, 0.2, 1.1, y1, y1 + 0.03, 1.02, 3.0)
    slab(hut, 0.26, 1.04, y1 + 0.02, y1 + 0.045, 1.05, 2.95)
    box(d, (0.12, 0.04, 0.03), (0.95, y1 + 0.06, 2.0))
    # The roof: a deck, a fascia, a gutter at the front and a downpipe.
    slab(roof, -1.7, 1.7, -1.3, 1.6, 3.12, 3.18)
    slab(frame, -1.72, 1.72, -1.33, -1.28, 3.0, 3.22)
    slab(frame, -1.72, 1.72, 1.58, 1.62, 3.06, 3.22)
    for x in (-1.72, 1.7):
        slab(frame, x, x + 0.02, -1.3, 1.6, 3.06, 3.22)
    cyl(s, 0.06, 3.44, (0, -1.38, 3.06), n=8, axis="X", r2=0.06)
    rod(s, (1.66, -1.38, 3.06), (1.66, -1.38, 1.05), 0.035)
    box(material("beacon", (0.95, 0.4, 0.02), 0.3, emit=0.0), (0.14, 0.14, 0.12), (-1.2, 1.2, 3.25))
    rod(s, (1.3, 1.3, 3.18), (1.3, 1.3, 4.6), 0.012)               # aerial
    sheet(number, 0.45, 1.35, 1.48, 2.08, -1.64)
    box(d, (0.92, 0.02, 0.62), (0.9, -1.625, 1.78))
    # The platform: tread plate on brackets, a rail round it.
    slab(tread, -1.6, 1.6, -1.6, -0.7, 0.99, 1.04)
    for x in (-1.5, 0, 1.5):
        rod(d, (x, -1.3, 0.75), (x, -1.58, 0.99), 0.03, square=True)
    # The post's number on the rail, toward the road.
    railing(s, (-1.58, -1.58, 1.04), (1.58, -1.58, 1.04), posts=6)
    railing(s, (-1.58, -1.58, 1.04), (-1.58, -0.75, 1.04), posts=2)
    railing(s, (1.58, -1.58, 1.04), (1.58, -0.75, 1.04), posts=2)
    # Steps up the back to a landing beside the door.
    slab(tread, 0.4, 1.5, 1.2, 1.5, 0.99, 1.04)
    stairs(tread, s, 0.45, 1.45, 2.6, 0.0, 1.5, 1.0)
    # Flags rolled in a rack on the rail: yellow, blue, green, white,
    # red with yellow stripes, black and white.
    flag_cols = [(0.95, 0.75, 0.02), (0.02, 0.15, 0.6), (0.05, 0.5, 0.12), (0.9, 0.9, 0.88), (0.8, 0.1, 0.05), (0.03, 0.03, 0.03)]
    box(d, (0.75, 0.06, 0.04), (-1.1, -1.5, 1.55))
    for k, col in enumerate(flag_cols):
        x = -1.38 + k * 0.11
        rod(d, (x, -1.5, 1.2), (x, -1.5, 2.1), 0.01)
        cyl(material(f"flag {k}", col, 0.8), 0.035, 0.55, (x, -1.5, 1.8), n=8, r2=0.025)
    # A fire extinguisher on the platform, on its bracket.
    red = material("extinguisher red", (0.6, 0.02, 0.02), 0.3)
    cyl(red, 0.085, 0.5, (1.35, -0.9, 1.3), n=12)
    cyl(red, 0.085, 0.06, (1.35, -0.9, 1.57), n=12, r2=0.04)
    cyl(d, 0.03, 0.08, (1.35, -0.9, 1.63), n=6)
    rod(rubber(), (1.35, -0.96, 1.62), (1.28, -1.0, 1.1), 0.012)
    box(d, (0.2, 0.04, 0.3), (1.35, -0.8, 1.3))
    finish("marshal")


if wanted("marshal"):
    marshal()


# Advertising boards (X1): invented brands, each printed like trackside
# vinyl: a field of colour with a slight sheen, a mark built from shapes
# (chevrons, a roundel, stripes), the name in bold, a line of smaller type,
# in a dark frame on a steel back and legs. The face spans x -3..3 and z
# 0.25..1.25; layers stand a few millimetres apart in front of it.
L0, L1, L2, L3 = -0.032, -0.035, -0.038, -0.041


def vinyl(name, colour):
    return material(name, colour, 0.32)


def tessaro(k):
    red, white, black = vinyl("tessaro red", (0.72, 0.03, 0.03)), vinyl("tessaro white", (0.92, 0.92, 0.9)), vinyl("tessaro black", (0.02, 0.02, 0.02))
    flat("field", [(-3, 0.25), (3, 0.25), (3, 1.25), (-3, 1.25)], L0, red)
    slant("mark", -3.0, -1.75, 0.25, 1.25, 0.35, L1, white)
    for j in range(3):
        chevron("chevron", -2.75 + j * 0.33, 0.75, 0.36, 0.62, 0.13, L2, red)
    slant("pin", -1.6, -1.52, 0.25, 1.25, 0.35, L1, white)
    slant("base", -1.25, 2.96, 0.25, 0.36, 0.04, L1, black)
    text("TESSARO", 0.6, (0.75, L3, 0.82), white, depth=0, bold=0.035, italic=0.25, spacing=1.05, fit=(3.6, 0.5))
    text("PERFORMANCE BRAKES  ·  tessaro-racing.com", 0.09, (0.75, L3 - 0.001, 0.305), white, depth=0, spacing=1.1, fit=(3.8, 0.08))


def brevik(k):
    navy, yellow, white = vinyl("brevik navy", (0.02, 0.06, 0.22)), vinyl("brevik yellow", (0.95, 0.72, 0.05)), vinyl("brevik white", (0.92, 0.92, 0.9))
    flat("field", [(-3, 0.25), (3, 0.25), (3, 1.25), (-3, 1.25)], L0, navy)
    ring("roundel", (-2.45, 0.75), 0.42, 0.34, L1, yellow)
    # A drop: a disc with a point on top.
    ring("drop", (-2.45, 0.68), 0.17, 0, L1, yellow, 28)
    flat("drop tip", [(-2.61, 0.73), (-2.45, 1.02), (-2.29, 0.73)], L1, yellow)
    text("BREVIK", 0.55, (-0.35, L3, 0.86), yellow, depth=0, bold=0.03, italic=0.12, spacing=1.08, fit=(2.9, 0.44))
    text("L U B R I C A N T S", 0.14, (-0.35, L3, 0.47), white, depth=0, bold=0.01, fit=(2.9, 0.12))
    for j, c in enumerate((yellow, white)):
        slant("stripe", 1.15 + j * 0.28, 1.33 + j * 0.28, 0.25, 1.25, 0.4, L1, c)
    text("ENGINEERED", 0.1, (2.45, L3, 0.82), white, depth=0, bold=0.02, fit=(0.6, 0.1))
    text("TO FLOW", 0.1, (2.45, L3, 0.68), yellow, depth=0, bold=0.02, fit=(0.6, 0.1))
    text("brevik-oil.com", 0.07, (2.45, L3, 0.38), white, depth=0, fit=(0.62, 0.07))


def ondrax(k):
    yellow, black, white = vinyl("ondrax yellow", (0.95, 0.68, 0.02)), vinyl("ondrax black", (0.02, 0.02, 0.02)), vinyl("ondrax white", (0.92, 0.92, 0.9))
    flat("field", [(-3, 0.25), (3, 0.25), (3, 1.25), (-3, 1.25)], L0, yellow)
    # Hazard stripes at both ends.
    for j in range(4):
        slant("hazard", -3.0 + j * 0.26, -2.88 + j * 0.26, 0.25, 1.25, 0.3, L1, black)
        slant("hazard", 1.98 + j * 0.26, 2.1 + j * 0.26, 0.25, 1.25, 0.3, L1, black)
    flat("hazard cut", [(2.98, 0.25), (3.0, 0.25), (3.0, 1.25), (2.98, 1.25)], L1, black)
    ring("badge", (-1.55, 0.75), 0.4, 0, L1, black, 36)
    flat("bolt", [(-1.5, 1.08), (-1.75, 0.7), (-1.58, 0.7), (-1.68, 0.42), (-1.33, 0.83), (-1.5, 0.83), (-1.38, 1.08)], L2, yellow)
    text("ONDRAX", 0.6, (0.3, L3, 0.84), black, depth=0, bold=0.045, italic=0.3, spacing=1.0, fit=(2.4, 0.5))
    slant("rule", -0.95, 1.55, 0.53, 0.56, 0.0, L1, white)
    text("ENERGY  ·  STAY SHARP", 0.1, (0.3, L3, 0.4), black, depth=0, bold=0.015, spacing=1.15, fit=(2.4, 0.1))


def voltern(k):
    black, white, green, grey = (vinyl("voltern black", (0.015, 0.015, 0.018)), vinyl("voltern white", (0.92, 0.92, 0.9)),
                                 vinyl("voltern green", (0.08, 0.6, 0.2)), vinyl("voltern grey", (0.45, 0.46, 0.47)))
    flat("field", [(-3, 0.25), (3, 0.25), (3, 1.25), (-3, 1.25)], L0, black)
    # A tyre: a white ring notched with tread, a green hub.
    ring("tyre", (-2.4, 0.75), 0.42, 0.24, L1, white)
    for j in range(16):
        a = 2 * math.pi * j / 16
        cx, cz = -2.4 + 0.38 * math.cos(a), 0.75 + 0.38 * math.sin(a)
        dx, dz = math.cos(a), math.sin(a)
        tx, tz = -dz * 0.035, dx * 0.035
        flat("tread", [(cx - tx, cz - tz), (cx + tx, cz + tz), (cx + tx + dx * 0.06, cz + tz + dz * 0.06),
                       (cx - tx + dx * 0.06, cz - tz + dz * 0.06)], L2, black)
    ring("hub", (-2.4, 0.75), 0.15, 0, L1, green, 24)
    text("VOLTERN", 0.55, (-0.5, L3, 0.82), white, depth=0, bold=0.035, italic=0.22, spacing=1.04, fit=(2.7, 0.46))
    text("TYRES", 0.3, (1.5, L3, 0.82), green, depth=0, bold=0.035, italic=0.22, fit=(1.1, 0.27))
    text("GRIP THAT LASTS  ·  voltern.com", 0.08, (0.3, L3, 0.43), grey, depth=0, spacing=1.12, fit=(3.6, 0.08))
    slant("speed", 1.3, 3.0, 0.25, 0.32, 0.03, L1, green)


def halstead(k):
    green, gold, white = vinyl("halstead green", (0.02, 0.18, 0.1)), material("halstead gold", (0.78, 0.58, 0.22), 0.3, 0.6), vinyl("halstead white", (0.92, 0.92, 0.88))
    flat("field", [(-3, 0.25), (3, 0.25), (3, 1.25), (-3, 1.25)], L0, green)
    ring("roundel", (-2.4, 0.75), 0.4, 0.35, L1, gold)
    ring("roundel inner", (-2.4, 0.75), 0.31, 0.29, L1, gold)
    text("H", 0.42, (-2.4, L3, 0.75), gold, depth=0, bold=0.02)
    for z in (1.12, 0.38):
        flat("rule", [(-1.75, z), (2.8, z), (2.8, z + 0.02), (-1.75, z + 0.02)], L1, gold)
    text("HALSTEAD", 0.5, (0.1, L3, 0.82), white, depth=0, bold=0.02, spacing=1.25, fit=(3.4, 0.4))
    text("BANK", 0.3, (2.35, L3, 0.82), gold, depth=0, bold=0.02, spacing=1.2, fit=(0.8, 0.26))
    text("PRIVATE BANKING SINCE 1872", 0.08, (0.52, L3, 0.53), white, depth=0, spacing=1.3, fit=(3.6, 0.075))




def hoarding(k, brand):
    clear(256)
    face = design(f"hoarding_{k}", (-3, 0.25, 3, 1.25), 1024, lambda: brand(k), grime=0.05,
                  grime_tile=2.4, dirt=0.3, streaks=0.1, seed=k + 20)
    vinyl_face = picture(f"vinyl {k}", face, rough=0.42)
    back = material("vinyl back", (0.16, 0.16, 0.17), 0.6)
    s, d = steel(), dark_steel()
    rng = random.Random(k)
    phase = rng.uniform(0, 6)
    # Taut between ties, a little slack in the middle, creased in places.
    bend = lambda u, v: -(0.004 * math.sin(math.pi * v) * (1 + 0.5 * math.sin(u * 37 + phase))
                          + 0.003 * abs(math.sin(u * math.pi * 12)) * math.sin(math.pi * v)
                          + 0.006 * math.exp(-((u - 0.3) * 18) ** 2) * (0.5 + 0.5 * math.sin(v * 9 + phase)))
    sheet(vinyl_face, -2.98, 2.98, 0.26, 1.24, -0.045, nu=48, nv=4, bend=bend)
    sheet(back, -2.98, 2.98, 0.26, 1.24, -0.036)
    for f in bm_for(back).faces:
        f.normal_flip()
    # The frame: tubes round the face and uprights behind it.
    for z in (0.245, 1.255):
        rod(s, (-3.02, -0.01, z), (3.02, -0.01, z), 0.022, square=True)
    for x in (-3.0, -1.5, 0.0, 1.5, 3.0):
        rod(s, (x, -0.01, 0.24), (x, -0.01, 1.26), 0.022, square=True)
    # Cable ties over the tubes at the eyelets, every half metre.
    tie = material("cable tie", (0.02, 0.02, 0.02), 0.5)
    eyelet = material("eyelet", (0.7, 0.7, 0.68), 0.3, 0.9)
    for i in range(13):
        x = -2.9 + i * 5.8 / 12
        for z, zz in ((0.245, 0.285), (1.255, 1.215)):
            box(tie, (0.012, 0.075, 0.05), (x, -0.025, z))
            box(eyelet, (0.02, 0.004, 0.02), (x, -0.05 - 0.004 * math.sin(math.pi * (zz - 0.26) / 0.98), zz), ry=math.pi / 4)
    # Legs, each with a strut back to a foot plate.
    for x in (-2.6, 0, 2.6):
        rod(s, (x, 0.04, 0.0), (x, 0.04, 1.26), 0.03, square=True)
        rod(s, (x, 0.04, 0.9), (x, 0.42, 0.02), 0.022, square=True)
        box(d, (0.2, 0.5, 0.012), (x, 0.22, 0.006))
        rod(s, (x, -0.01, 0.6), (x, 0.04, 0.6), 0.015)
    finish(f"hoarding_{k}")


for k, brand in enumerate([tessaro, brevik, ondrax, voltern, halstead]):
    if wanted(f"hoarding_{k}"):
        hoarding(k, brand)


# --- A small grandstand: seven stepped rows of seats under a roof on
# steel girders, open at the front, 14 m long; two aisles of half steps,
# a walkway at the back, a parapet and a rail at the front. Row r's floor
# is 0.45 (r + 1) high and its tread runs 0.8 r -0.4 .. +0.4 in y; its
# seats stand 0.44 high, 0.5 apart.
ROWS, SEATS = 7, 28
AISLES = (9, 18)           # seat places left empty for the aisles
SEAT_TOP, SEAT_BACK = 0.42, 0.2   # seat height; its back's front face, from the row's middle
seat_x = lambda k: -6.75 + k * 0.5
row_y = lambda r: r * 0.8
row_floor = lambda r: 0.45 * (r + 1)


def truss_girder(mat, x, top, low, z_top, n=6, r=0.03):
    """A roof girder in the plane x: a top chord from top[0] to top[1]
    (y values, at z_top), a bottom chord between the (y, z) points of
    `low`, and struts between them."""
    rod(mat, (x, top[0], z_top), (x, top[1], z_top), r * 2.3, square=True)
    rod(mat, (x, *low[0]), (x, *low[1]), r * 2, square=True)
    for i in range(n + 1):
        t = i / n
        a = (x, top[0] + (top[1] - top[0]) * t, z_top)
        b = (x, low[0][0] + (low[1][0] - low[0][0]) * t, low[0][1] + (low[1][1] - low[0][1]) * t)
        rod(mat, a, b, r)
        if i < n:
            t2 = (i + 1) / n
            rod(mat, b, (x, top[0] + (top[1] - top[0]) * t2, z_top), r * 0.8)


def stand_frame():
    c, cold = concrete(), old_concrete()
    seat_mat = paint("seat blue", (0.04, 0.16, 0.5), 0.45, tile=1.0)
    nosing = paint("step nosing", (0.85, 0.62, 0.04), 0.6, tile=1.0)
    grey = paint("structure grey", (0.34, 0.36, 0.39), 0.45, 0.4, tile=2.0)
    s = steel()
    roof = photo("stand roof", "corrugated", (0.85, 0.87, 0.9), 0.45, 0.7)
    clad = photo("stand cladding", "corrugated", (0.62, 0.66, 0.7), 0.5, 0.6)
    for r in range(ROWS):
        y, f = row_y(r), row_floor(r)
        box(c, (14.0, 0.8, f), (0, y, f / 2))
        for k in range(SEATS):
            x = seat_x(k)
            if k in AISLES:
                # A half step in the front half of the tread.
                box(c, (0.5, 0.4, f - 0.225), (x, y - 0.2, (f - 0.225) / 2))
                box(nosing, (0.5, 0.04, 0.012), (x, y - 0.38, f - 0.219))
                box(nosing, (0.5, 0.04, 0.012), (x, y + 0.02, f + 0.006))
                continue
            thin_seat(seat_mat, x, y, f)
            box(grey, (0.05, 0.2, 0.42), (x, y + 0.03, f + 0.21))
    f_top = row_floor(ROWS - 1)
    box(c, (14.0, 0.45, f_top), (0, 5.38, f_top / 2))
    # A dirty plinth along the foot, the parapet and a printed banner on it.
    slab(cold, -7.0, 7.0, -0.56, -0.4, 0, 1.25)
    slab(c, -7.05, 7.05, -0.6, -0.36, 1.25, 1.31)
    banner = picture("stand banner", design("stand_banner", (-7, 0, 7, 0.75), 1536, stand_banner_draw,
                                            grime=0.05, dirt=0.25, seed=5), 0.45)
    sheet(banner, -6.9, 6.9, 0.3, 1.05, -0.575)
    railing(s, (-7.0, -0.48, 1.31), (7.0, -0.48, 1.31), height=0.35, posts=8, mid=False)
    # The raked side walls.
    for x in (-7.05, 7.05):
        prism(c, [(-0.6, 0), (5.72, 0), (5.72, f_top + 1.1), (-0.6, 1.31)], x - 0.1, x + 0.1)
    # The back wall: cladding on rails, a dirty plinth.
    slab(clad, -7.15, 7.15, 5.6, 5.66, f_top, 6.1)
    slab(cold, -7.15, 7.15, 5.6, 5.72, 0, f_top)
    for z in (f_top + 0.4, 4.6, 5.8):
        box(grey, (14.3, 0.08, 0.1), (0, 5.56, z))
    # Columns (I sections), girders forward to the front edge, the roof.
    for x in (-6.9, 0, 6.9):
        box(grey, (0.22, 0.02, 6.1), (x, 5.42, 3.05))
        box(grey, (0.22, 0.02, 6.1), (x, 5.62, 3.05))
        box(grey, (0.015, 0.2, 6.1), (x, 5.52, 3.05))
        box(cold, (0.5, 0.5, 0.1), (x, 5.52, 0.05))
        truss_girder(grey, x, (5.6, -1.2), ((5.5, 4.8), (-1.0, 5.85)), 6.18)
    for y in (-1.0, 0.4, 1.8, 3.2, 4.6):
        box(grey, (14.6, 0.08, 0.14), (0, y, 6.18))
    slab(roof, -7.3, 7.3, -1.2, 5.83, 6.25, 6.3)
    # The fascia, printed, and a gutter and downpipes at the back.
    fascia = picture("stand fascia", design("stand_fascia", (-7.3, 0, 7.3, 0.55), 1536, stand_fascia_draw,
                                            grime=0.04, streaks=0.25, seed=6), 0.45)
    slab(grey, -7.32, 7.32, -1.25, -1.2, 5.95, 6.5)
    sheet(fascia, -7.3, 7.3, 5.95, 6.5, -1.255)
    cyl(s, 0.08, 14.7, (0, 5.9, 6.25), n=8, axis="X")
    for x in (-7.0, 7.0):
        rod(s, (x, 5.9, 6.2), (x, 5.9, 0.0), 0.045)
    # Loudspeakers under the roof.
    for x in (-3.5, 3.5):
        box(black(), (0.35, 0.3, 0.5), (x, -0.8, 5.75), rx=-0.3)
        rod(grey, (x, -0.75, 5.95), (x, -0.75, 6.18), 0.02)


def stand_banner_draw():
    blue = material("sb blue", (0.01, 0.04, 0.16))
    white = material("sb white", (0.9, 0.9, 0.88))
    yellow = material("sb yellow", (0.95, 0.7, 0.04))
    rect("field", -7, 0, 7, 0.75, 0, blue)
    for k, name in enumerate(("VOLTERN", "TESSARO", "BREVIK", "ONDRAX")):
        x = -5.25 + k * 3.5
        text(name, 0.42, (x, -0.002, 0.38), white if k % 2 == 0 else yellow,
             depth=0, bold=0.03, italic=0.15, spacing=1.05, fit=(2.8, 0.42))
        if k:
            rect("rule", x - 1.77, 0.12, x - 1.73, 0.63, -0.001, yellow)


def stand_fascia_draw():
    navy = material("sf navy", (0.012, 0.02, 0.06))
    white = material("sf white", (0.9, 0.9, 0.88))
    red = material("sf red", (0.7, 0.03, 0.03))
    rect("field", -7.3, 0, 7.3, 0.55, 0, navy)
    rect("stripe", -7.3, 0.0, 7.3, 0.05, -0.001, red)
    text(CIRCUIT, 0.36, (0, -0.002, 0.3), white, depth=0, bold=0.02, spacing=1.35, fit=(6.5, 0.34))
    text("HALSTEAD BANK", 0.2, (-5.0, -0.002, 0.3), white, depth=0, bold=0.01, spacing=1.2, fit=(3.4, 0.2))
    text("BREVIK LUBRICANTS", 0.2, (5.0, -0.002, 0.3), white, depth=0, bold=0.01, spacing=1.2, fit=(3.4, 0.2))


def crowd(templates):
    """People in about two seats of three, a few standing on the walkway
    at the back and in the aisles."""
    seated = [t for t in templates if t["name"].startswith("sit")]
    standing = [t for t in templates if not t["name"].startswith("sit")]
    weights = seated_weights(seated)
    rng = random.Random(11)
    people = []
    for r in range(ROWS):
        for k in range(SEATS):
            if k in AISLES or rng.random() > 0.68:
                continue
            t = rng.choices(seated, weights)[0]
            at = (seat_x(k) + rng.uniform(-0.02, 0.02), row_y(r) + SEAT_BACK - 0.02, row_floor(r) + 0.435)
            people.append(person(t, rng, at, rng.uniform(-0.16, 0.16), rng.uniform(0.94, 1.06)))
    places = [(-5.6, 5.36, -0.2), (-4.9, 5.4, 0.3), (-1.3, 5.36, 0.0), (1.6, 5.38, -0.4), (4.1, 5.36, 0.1),
              (6.0, 5.4, 0.5)]
    for x, y, turn in places:
        people.append(person(rng.choice(standing), rng, (x, y, row_floor(ROWS - 1)), turn, rng.uniform(0.95, 1.06)))
    for k, r, turn in ((AISLES[0], 3, math.pi / 2), (AISLES[1], 5, -math.pi / 2 + 0.3), (AISLES[1], 1, 0.4)):
        people.append(person(rng.choice(standing), rng, (seat_x(k), row_y(r) + 0.2, row_floor(r)), turn,
                             rng.uniform(0.95, 1.06)))
    for t in templates:
        bpy.data.objects.remove(t["obj"])
    print(f"props crowd: {len(people)} people")


def blocks_crowd():
    """Without the bundle: a shirt and a head in about two seats of three."""
    rng = random.Random(11)
    shirts = [material(f"shirt {k}", colour, 0.8) for k, colour in enumerate(TOPS[::3])]
    skins = [material(f"skin {k}", colour, 0.6) for k, colour in enumerate(SKINS[::2])]
    for r in range(ROWS):
        for k in range(SEATS):
            if k in AISLES or rng.random() > 0.68:
                continue
            x, y, top = seat_x(k), row_y(r), row_floor(r) + SEAT_TOP
            box(rng.choice(shirts), (0.36, 0.24, 0.5), (x, y + 0.04, top + 0.27))
            cyl(rng.choice(skins), 0.1, 0.22, (x, y + 0.02, top + 0.64), n=8)


if wanted("stand"):
    clear()
    stand_frame()
    if bundle:
        crowd(make_templates())
    else:
        blocks_crowd()
    finish("stand")


# --- Cones: a stack and four loose ones, orange plastic with a white
# reflective band, on black rubber feet.
def cones():
    clear(256)
    cone_mat = paint("cone orange", (0.95, 0.27, 0.02), 0.55, tile=0.6, size=256)
    band = material("cone band", (0.9, 0.9, 0.88), 0.3)
    foot = rubber()
    places = [(0, 0, 0), (0, 0, 0.12), (0, 0, 0.24), (0.7, 0.2, 0), (1.2, -0.3, 0), (-0.8, 0.4, 0), (-0.4, -0.6, 0)]
    for x, y, z in places:
        cyl(cone_mat, 0.15, 0.62, (x, y, z + 0.34), n=20, r2=0.028)
        cyl(band, 0.112, 0.09, (x, y, z + 0.4), n=20, r2=0.097, caps=False)
        box(foot, (0.36, 0.36, 0.035), (x, y, z + 0.018))
    finish("cones")


# A driver for each car of the field, in its car's colours (`gtcar.py`'s SCHEMES).
for number, suit, trim in ((7, (0.03, 0.03, 0.035), (0.5, 0.02, 0.02)), (12, (0.02, 0.06, 0.35), (0.8, 0.55, 0.02)),
                           (23, (0.75, 0.5, 0.02), (0.03, 0.03, 0.035)), (31, (0.02, 0.22, 0.08), (0.8, 0.62, 0.02)),
                           (4, (0.8, 0.8, 0.78), (0.03, 0.05, 0.25)), (55, (0.03, 0.03, 0.035), (0.6, 0.42, 0.08)),
                           (90, (0.7, 0.04, 0.3), (0.03, 0.03, 0.06)), (61, (0.0, 0.3, 0.3), (0.85, 0.3, 0.04))):
    if wanted(f"driver_{number}") and bundle:
        clear()
        driver(number, suit, trim)
        finish(f"driver_{number}")


if wanted("cones"):
    cones()




# ======================================================================
# The pit straight.
# ======================================================================

def box_truss(mat, x0, x1, y0, y1, z0, z1, bay=1.0, chord=0.045, lace=0.018, along="X"):
    """A four-chord lattice truss filling a box, its length along x (or
    z): chords at the corners, rungs and diagonals on all four faces."""
    if along == "X":
        n = max(1, round((x1 - x0) / bay))
        corners = [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]
        P = lambda t, c: (x0 + (x1 - x0) * t, c[0], c[1])
    else:
        n = max(1, round((z1 - z0) / bay))
        corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        P = lambda t, c: (c[0], c[1], z0 + (z1 - z0) * t)
    for c in corners:
        rod(mat, P(0, c), P(1, c), chord, n=6)
    for i in range(n + 1):
        t = i / n
        for k in range(4):
            a, b = corners[k], corners[(k + 1) % 4]
            rod(mat, P(t, a), P(t, b), lace, n=4)
            if i < n:
                t2 = (i + 1) / n
                if (i + k) % 2:
                    rod(mat, P(t, a), P(t2, b), lace, n=4)
                else:
                    rod(mat, P(t, b), P(t2, a), lace, n=4)


def gantry():
    """The start gantry over the road: two lattice towers at x = +-9 on
    concrete footings, a lattice beam across at 7.4 to 8.4 m, the lights
    hung under its middle at 6 m (five pairs of red lenses, materials
    Lamp1..Lamp5 from the left as the cars see them), sponsor panels on
    the beam and the circuit's name standing on top."""
    clear(512)
    s, d, cold = steel(), dark_steel(), old_concrete()
    housing = paint("light housing", (0.03, 0.03, 0.033), 0.4, 0.3, tile=1.5)

    def draw_name():
        navy = material("gn navy", (0.01, 0.02, 0.07))
        white = material("gn white", (0.92, 0.92, 0.9))
        red = material("gn red", (0.75, 0.03, 0.03))
        rect("field", -5, 0, 5, 1.4, 0, navy)
        rect("top", -5, 1.32, 5, 1.4, -0.001, red)
        rect("bottom", -5, 0, 5, 0.08, -0.001, red)
        # A chequered mark at each end.
        for side in (-1, 1):
            for i in range(4):
                for j in range(4):
                    if (i + j) % 2 == 0:
                        x = side * 4.25 - 0.4 + i * 0.2
                        rect("check", x, 0.3 + j * 0.2, x + 0.2, 0.5 + j * 0.2, -0.002, white)
        text(CIRCUIT, 0.8, (0, -0.002, 0.74), white, depth=0, bold=0.035, italic=0.12, spacing=1.12, fit=(7.2, 0.8))
    name = picture("circuit name", design("gantry_name", (-5, 0, 5, 1.4), 1536, draw_name,
                                          grime=0.04, streaks=0.3, seed=8), 0.4)

    def draw_panel(brand, field, ink, line):
        def draw():
            f = material(f"gp {brand} field", field)
            i = material(f"gp {brand} ink", ink)
            rect("field", 0, 0, 6.4, 0.9, 0, f)
            text(brand, 0.6, (3.2, -0.002, 0.5), i, depth=0, bold=0.035, italic=0.2, spacing=1.05, fit=(5.4, 0.55))
            text(line, 0.12, (3.2, -0.002, 0.14), i, depth=0, spacing=1.3, fit=(5.4, 0.12))
        return draw
    left = picture("gantry left", design("gantry_left", (0, 0, 6.4, 0.9), 1024,
                                         draw_panel("HALSTEAD", (0.02, 0.18, 0.1), (0.9, 0.78, 0.45), "PRIVATE BANKING SINCE 1872"),
                                         grime=0.04, streaks=0.2, seed=9), 0.4)
    right = picture("gantry right", design("gantry_right", (0, 0, 6.4, 0.9), 1024,
                                           draw_panel("TESSARO", (0.72, 0.03, 0.03), (0.95, 0.95, 0.93), "PERFORMANCE BRAKES"),
                                           grime=0.04, streaks=0.2, seed=10), 0.4)
    for side in (-1, 1):
        x = side * 9
        slab(cold, x - 0.7, x + 0.7, -0.7, 0.7, -0.2, 0.3)
        box(d, (0.8, 0.8, 0.03), (x, 0, 0.315))
        for bx in (-0.32, 0.32):
            for by in (-0.32, 0.32):
                cyl(s, 0.025, 0.08, (x + bx, by, 0.36), n=6)
        box_truss(s, x - 0.3, x + 0.3, -0.3, 0.3, 0.33, 8.4, bay=0.75, chord=0.05, lace=0.02, along="Z")
    box_truss(s, -9.3, 9.3, -0.3, 0.3, 7.4, 8.4, bay=1.16, chord=0.05, lace=0.02)
    # Sponsor panels on the beam's face, between the towers and the lights.
    for mat, x0 in ((left, -8.6), (right, 2.2)):
        slab(d, x0, x0 + 6.4, -0.36, -0.32, 7.45, 8.35)
        sheet(mat, x0, x0 + 6.4, 7.45, 8.35, -0.365)
    # The circuit's name on top, printed both sides, on a steel frame.
    slab(d, -5.05, 5.05, -0.04, 0.04, 8.45, 9.9)
    sheet(name, -5.0, 5.0, 8.47, 9.87, -0.045)
    sheet(name, -5.0, 5.0, 8.47, 9.87, 0.045, flip_back=True)
    for f in [f for f in bm_for(name).faces if f.calc_center_median().y > 0]:
        f.normal_flip()
    for x in (-4.5, -1.5, 1.5, 4.5):
        rod(s, (x, 0.0, 8.4), (x, 0.0, 8.47), 0.04, square=True)
        rod(s, (x, 0.05, 8.4), (x, 0.25, 9.6), 0.02)
    # The lights: a black box hung on two rods, five columns of two
    # lenses, each under a hood, with a dark rim.
    slab(housing, -1.85, 1.85, -0.2, 0.2, 5.55, 6.55)
    for x in (-1.2, 1.2):
        rod(s, (x, 0, 6.55), (x, 0, 7.4), 0.03)
    box(housing, (3.0, 0.25, 0.25), (0, 0.05, 6.7))      # the control box above
    rod(rubber(), (1.4, 0.05, 6.75), (1.4, 0.05, 7.4), 0.025)   # its cable, up to the beam,
    rod(rubber(), (1.4, 0.15, 7.42), (8.7, 0.15, 7.42), 0.025)  # along it,
    rod(rubber(), (8.7, 0.15, 7.42), (8.7, 0.15, 0.4), 0.025)   # and down the tower
    for k in range(5):
        x = -1.4 + k * 0.7
        lamp = material(f"Lamp{k + 1}", (0.09, 0.004, 0.004), 0.18)
        slab(housing, x - 0.3, x + 0.3, -0.24, -0.2, 5.6, 6.5)
        for z in (5.82, 6.28):
            cyl(lamp, 0.13, 0.03, (x, -0.255, z), n=20, axis="Y", smooth=False)
            cyl(d, 0.155, 0.03, (x, -0.245, z), n=20, axis="Y", smooth=False)
            prism(housing, [(-0.24, z + 0.15), (-0.42, z + 0.15), (-0.42, z + 0.13), (-0.24, z + 0.13)], x - 0.17, x + 0.17)
            for sx in (-0.17, 0.17):
                prism(housing, [(-0.42, z + 0.15), (-0.24, z + 0.15), (-0.24, z - 0.02)], x + sx - 0.006, x + sx + 0.006)
    finish("gantry")


if wanted("gantry"):
    gantry()


# --- One pit garage: 6 m wide (x -3..3), 14 m deep (back along +y),
# 5 m tall. Twelve stand side by side: its side walls are half of a
# party wall and its pillars half of a pier, so units meet cleanly.
TEAMS = [("ONDRAX", "RACING", (0.95, 0.68, 0.02), (0.02, 0.02, 0.02)),
         ("BREVIK", "MOTORSPORT", (0.02, 0.06, 0.22), (0.95, 0.72, 0.05)),
         ("TESSARO", "CORSE", (0.72, 0.03, 0.03), (0.95, 0.95, 0.93)),
         ("VOLTERN", "TEAM", (0.015, 0.015, 0.018), (0.08, 0.6, 0.2)),
         ("HALSTEAD", "RACING", (0.02, 0.18, 0.1), (0.88, 0.75, 0.42)),
         ("KESTREL", "AUTOSPORT", (0.85, 0.85, 0.82), (0.05, 0.2, 0.55))]


def garage():
    """The team board above the door is one row of a picture of six team
    boards (material "TeamBoard"); a garage shows the first, and the game
    may show row k of six by moving the picture's v by k/6."""
    clear(512)

    def draw_teams():
        for k, (name, word, field, ink) in enumerate(TEAMS):
            z = (5 - k) * 0.8
            f = material(f"team field {k}", field)
            i = material(f"team ink {k}", ink)
            rect("field", 0, z, 4.8, z + 0.8, 0, f)
            rect("rule", 0, z + 0.06, 4.8, z + 0.1, -0.001, i)
            text(name, 0.42, (2.4, -0.002, z + 0.5), i, depth=0, bold=0.035, italic=0.18, spacing=1.06, fit=(3.9, 0.4))
            text(word, 0.12, (2.4, -0.002, z + 0.2), i, depth=0, bold=0.01, spacing=1.5, fit=(3.0, 0.12))
    board = picture("TeamBoard", design("garage_teams", (0, 0, 4.8, 4.8), 512, draw_teams,
                                        grime=0.03, streaks=0.15, seed=12), 0.35)

    def draw_tools():
        board_ = material("pegboard", (0.42, 0.44, 0.46))
        tool = material("tool", (0.06, 0.06, 0.07))
        red = material("tool red", (0.6, 0.04, 0.03))
        rect("board", 0, 0, 3.0, 1.4, 0, board_)
        for i in range(10):
            x = 0.2 + i * 0.27
            rect("spanner", x, 0.75, x + 0.03, 0.75 + 0.18 + i * 0.025, -0.001, tool)
            ring("eye", (x + 0.015, 0.95 + i * 0.025), 0.035, 0.018, -0.001, tool, 12)
        for i in range(6):
            x = 0.25 + i * 0.45
            rect("driver", x, 0.15, x + 0.025, 0.5, -0.001, tool)
            rect("grip", x - 0.012, 0.42, x + 0.037, 0.6, -0.002, red)
    tools = picture("tool wall", design("garage_tools", (0, 0, 3.0, 1.4), 384, draw_tools, grime=0.05, seed=13), 0.6)

    def draw_screen():
        bg = material("screen bg", (0.0, 0.02, 0.06))
        row = material("screen row", (0.02, 0.06, 0.14))
        ink = material("screen ink", (0.85, 0.9, 0.95))
        amber = material("screen amber", (0.95, 0.6, 0.05))
        rect("bg", 0, 0, 1.6, 0.9, 0, bg)
        for i in range(8):
            z = 0.78 - i * 0.095
            if i % 2:
                rect("row", 0.03, z - 0.04, 1.57, z + 0.04, -0.001, row)
            text(f"{i + 1}", 0.06, (0.08, -0.002, z), amber, depth=0, align="LEFT")
            text(["ONDRAX", "BREVIK", "TESSARO", "VOLTERN", "HALSTEAD", "KESTREL", "ONDRAX", "BREVIK"][i], 0.06,
                 (0.22, -0.002, z), ink, depth=0, align="LEFT")
            text(f"1:{38 + i // 3}.{(417 + 137 * i) % 1000:03d}", 0.06, (1.5, -0.002, z), ink, depth=0, align="RIGHT")
    screen = picture("timing screen", design("garage_screen", (0, 0, 1.6, 0.9), 384, draw_screen, grime=0), 0.2, emit=1.5)

    clad = photo("garage cladding", "cladding", (0.78, 0.8, 0.82), 0.55, 0.2, grey=(0.8, 0.07), rot=True)
    facade = photo("garage facade", "cladding", (0.2, 0.22, 0.25), 0.5, 0.3, grey=(0.8, 0.07), rot=True)
    shutter = photo("roller shutter", "shutter", (0.82, 0.84, 0.86), 0.5, 0.5)
    # V12: the door stands open on a dark inside, as a garage's does seen
    # from the sunlit lane (r09): the light from the sky reaches every
    # wall in the game, roof or not, so the inside is painted dark and
    # only its lamps, its screen and what stands near the door show.
    floor = photo("garage floor", "floor", (0.42, 0.42, 0.42), 0.4, 0.0)
    inner = paint("garage inside", (0.86, 0.87, 0.88), 0.6, tile=2.0)
    inner_lit = photo("garage inside lit", "paint", (0.16, 0.165, 0.17), 0.7, grey=GRAIN, tile=(2.0, 2.0), emit=0.02)
    dado = photo("garage dado", "paint", (0.05, 0.05, 0.06), 0.6, grey=GRAIN, tile=(2.0, 2.0))
    s, d, cold = steel(), dark_steel(), old_concrete()
    light = material("lamp panel", (1.0, 0.97, 0.92), 0.3, emit=2.5)
    roofing = photo("roof membrane", "old concrete", (0.5, 0.5, 0.52), 0.9)
    # Floor (inside) and a dirty kerb along the front.
    slab(floor, -3.0, 3.0, 0.0, 14.0, -0.1, 0.03)
    slab(cold, -3.0, 3.0, -0.08, 0.0, -0.1, 0.05)
    # Half party walls: cladding outside (seen at a row's ends), painted
    # and lit inside, a dark dado below.
    for side in (-1, 1):
        x_out, x_in = side * 3.0, side * 2.86
        slab(clad, min(x_out, x_out - side * 0.02), max(x_out, x_out - side * 0.02), 0.0, 14.0, 0.0, 5.0)
        slab(inner_lit, min(x_in, x_out - side * 0.02), max(x_in, x_out - side * 0.02), 0.45, 13.85, 1.2, 4.7)
        slab(dado, min(x_in, x_out - side * 0.02), max(x_in, x_out - side * 0.02), 0.45, 13.85, 0.03, 1.2)
        # Half a pier on the front, and the door's guide channel.
        slab(facade, min(x_out, side * 2.55), max(x_out, side * 2.55), -0.05, 0.45, 0.0, 5.0)
        slab(d, min(side * 2.55, side * 2.47), max(side * 2.55, side * 2.47), 0.1, 0.2, 0.0, 4.0)
    # The lintel and the team board, the coping above.
    slab(facade, -2.55, 2.55, -0.05, 0.45, 4.0, 5.0)
    slab(d, -2.45, 2.45, -0.1, -0.05, 4.12, 4.88)
    sheet(board, -2.4, 2.4, 4.15, 4.85, -0.105)
    for f in bm_for(board).faces:
        for loop in f.loops:
            uv = loop[bm_for(board).loops.layers.uv["UVMap"]]
            uv.uv = (uv.uv.x, 5 / 6 + uv.uv.y / 6)
    slab(s, -3.0, 3.0, -0.08, 0.5, 5.0, 5.06)
    # The roller door, open: its last slats and bottom bar under the head box.
    slab(shutter, -2.5, 2.5, 0.12, 0.16, 3.62, 4.0)
    slab(d, -2.5, 2.5, 0.1, 0.18, 3.56, 3.64)
    box(d, (0.3, 0.05, 0.03), (0, 0.08, 3.52))
    cyl(d, 0.3, 5.0, (0, 0.5, 4.3), n=12, axis="X")
    # Inside: a ceiling, lamps, the back wall with a door, tools and a
    # timing screen.
    slab(inner_lit, -2.86, 2.86, 0.4, 13.85, 4.7, 4.8)
    for y in (2.5, 6.0, 9.5, 12.5):
        for x in (-1.3, 1.3):
            box(light, (1.2, 0.3, 0.03), (x, y, 4.68))
    slab(inner_lit, -2.86, 2.86, 13.7, 13.85, 1.2, 4.7)
    slab(dado, -2.86, 2.86, 13.7, 13.85, 0.03, 1.2)
    slab(d, -2.2, -1.1, 13.66, 13.7, 0.03, 2.2)
    sheet(tools, -0.2, 2.8, 1.3, 2.7, 13.69)
    sheet(screen, 0.6, 2.2, 2.9, 3.8, 13.68)
    slab(d, 0.55, 2.25, 13.69, 13.72, 2.85, 3.85)
    # A bench along the back wall.
    slab(paint("bench top", (0.5, 0.36, 0.2), 0.6, tile=1.0), -0.2, 2.8, 13.0, 13.68, 0.9, 0.95)
    for x in (-0.15, 2.75):
        slab(d, x - 0.03, x + 0.03, 13.05, 13.65, 0.03, 0.9)
    slab(d, -0.2, 2.8, 13.05, 13.65, 0.25, 0.28)
    # Tyre racks along the left wall, sets of wheels on them.
    for y0 in (4.5, 8.5):
        for x in (-2.8, -2.1):
            for y in (y0, y0 + 3.0):
                rod(s, (x, y, 0.03), (x, y, 2.2), 0.025, square=True)
        for z in (0.25, 1.15, 2.05):
            for x in (-2.8, -2.1):
                rod(s, (x, y0, z), (x, y0 + 3.0, z), 0.025, square=True)
        for z in (0.28, 1.18):
            for i in range(4):
                y = y0 + 0.4 + i * 0.73
                cyl(rubber(), 0.33, 0.3, (-2.45, y, z + 0.33), n=16, axis="X")
                cyl(material("rim", (0.55, 0.56, 0.58), 0.3, 0.9), 0.2, 0.31, (-2.45, y, z + 0.33), n=12, axis="X")
    # A tool chest on wheels, drawers and handles; an air line reel.
    chest = paint("tool chest", (0.55, 0.03, 0.03), 0.35, 0.2, tile=1.0)
    slab(chest, 1.5, 2.4, 7.0, 7.55, 0.15, 1.15)
    for i in range(6):
        z = 0.25 + i * 0.15
        slab(d, 1.52, 2.38, 6.995, 7.0, z, z + 0.008)
        box(s, (0.5, 0.03, 0.02), (1.95, 6.98, z + 0.07))
    for x in (1.55, 2.35):
        for y in (7.05, 7.5):
            cyl(rubber(), 0.06, 0.04, (x, y, 0.09), n=8, axis="X")
    rod(s, (1.5, 6.95, 1.2), (2.4, 6.95, 1.2), 0.015)
    cyl(material("reel yellow", (0.85, 0.6, 0.02), 0.5), 0.25, 0.15, (2.8, 10.5, 2.4), n=14, axis="X")
    rod(rubber(), (2.75, 10.5, 2.15), (2.0, 10.0, 0.05), 0.012)
    # Painted lines on the floor where the car stands.
    yellow = material("floor line", (0.85, 0.65, 0.03), 0.6)
    for x in (-1.2, 1.2):
        slab(yellow, x - 0.04, x + 0.04, 1.5, 6.5, 0.03, 0.034)
    slab(yellow, -1.2, 1.2, 6.46, 6.54, 0.03, 0.034)
    # Back and roof: cladding, a membrane on the roof, gutter and pipe.
    slab(clad, -3.0, 3.0, 13.85, 14.0, 0.0, 5.0)
    slab(cold, -3.0, 3.0, 13.98, 14.04, 0.0, 0.4)
    slab(roofing, -3.0, 3.0, 0.45, 13.85, 4.8, 4.98)
    slab(s, -3.0, 3.0, 13.98, 14.06, 4.9, 5.06)
    cyl(s, 0.08, 6.0, (0, 14.12, 4.9), n=8, axis="X")
    rod(s, (2.6, 14.12, 4.85), (2.6, 14.12, 0.05), 0.045)
    finish("garage")


if wanted("garage"):
    garage()


# --- Race control: a three-storey building at the end of the garages,
# 24 m wide (x -12..12), 14 m deep, 12 m tall. A recessed ground floor
# behind columns, a glazed first floor in a frame of mullions, a terrace
# with a rail in front of the race control room, whose glass leans out.
def pit_building():
    clear(512)

    def draw_name():
        navy = material("pn navy", (0.01, 0.02, 0.07))
        white = material("pn white", (0.92, 0.92, 0.9))
        red = material("pn red", (0.75, 0.03, 0.03))
        rect("field", -12, 0, 12, 0.7, 0, navy)
        rect("stripe", -12, 0, 12, 0.06, -0.001, red)
        text(CIRCUIT, 0.5, (-6.0, -0.002, 0.37), white, depth=0, bold=0.03, italic=0.1, spacing=1.2, fit=(9, 0.5))
        text("PADDOCK  ·  MEDIA CENTRE  ·  PIT LANE", 0.22, (5.2, -0.002, 0.36), white, depth=0, spacing=1.25, fit=(11, 0.24))
    band = picture("pit name band", design("pit_name", (-12, 0, 12, 0.7), 2048, draw_name, grime=0.04,
                                           streaks=0.3, seed=14), 0.4)

    def draw_control():
        dark = material("rc dark", (0.03, 0.03, 0.035))
        white = material("rc white", (0.92, 0.92, 0.9))
        orange = material("rc orange", (0.95, 0.4, 0.02))
        rect("field", -9, 0, 9, 0.6, 0, dark)
        text("RACE CONTROL", 0.36, (0, -0.002, 0.3), white, depth=0, bold=0.03, spacing=1.4, fit=(8, 0.36))
        for x in (-5.6, 5.6):
            rect("mark", x - 0.6, 0.24, x + 0.6, 0.36, -0.001, orange)
    control = picture("race control sign", design("pit_control", (-9, 0, 9, 0.6), 1536, draw_control,
                                                  grime=0.04, streaks=0.2, seed=15), 0.4)
    clad = photo("pit cladding", "cladding", (0.86, 0.87, 0.88), 0.5, 0.15, grey=(0.8, 0.07), rot=True)
    grey = photo("pit cladding dark", "cladding", (0.22, 0.24, 0.27), 0.45, 0.3, grey=(0.8, 0.07), rot=True)
    c, cold = concrete(), old_concrete()
    alu = paint("aluminium", (0.6, 0.62, 0.64), 0.35, 0.8, tile=1.5)
    g = material("blue glass", (0.03, 0.045, 0.06), 0.04, 0.5)
    deck = photo("terrace deck", "deck", (0.9, 0.9, 0.9), 0.75)
    s, d = steel(), dark_steel()
    # Ground floor: recessed glazing and doors behind round columns.
    slab(cold, -12, 12, 0.0, 14, 0.0, 0.25)
    slab(grey, -12, 12, 1.5, 14, 0.25, 4.2)
    slab(g, -11.8, 11.8, 1.45, 1.5, 0.3, 3.6)
    for i in range(17):
        x = -11.8 + i * 23.6 / 16
        slab(alu, x - 0.04, x + 0.04, 1.4, 1.48, 0.25, 3.7)
    slab(alu, -11.8, 11.8, 1.4, 1.48, 3.6, 3.7)
    slab(alu, -11.8, 11.8, 1.4, 1.48, 0.25, 0.35)
    for x in (-1.5, 1.5):
        slab(d, x - 0.6, x + 0.6, 1.38, 1.42, 0.25, 2.5)   # doors
        box(s, (0.03, 0.04, 0.8), (x + (0.45 if x > 0 else -0.45), 1.35, 1.2))
    for x in (-11.4, -6, 0, 6, 11.4):
        cyl(c, 0.25, 4.2, (x, 0.5, 2.1), n=16)
    # First floor slab with the name on its edge; the glazed floor above.
    slab(c, -12, 12, 0.0, 14, 4.2, 4.65)
    sheet(band, -12, 12, 4.25, 4.6, -0.005)
    slab(g, -11.8, 11.8, 0.32, 0.38, 4.65, 7.85)
    for i in range(17):
        x = -11.85 + i * 23.7 / 16
        slab(alu, x - 0.05, x + 0.05, 0.22, 0.34, 4.65, 7.95)
    for z in (4.65, 6.6, 7.85):
        slab(alu, -11.9, 11.9, 0.22, 0.34, z, z + 0.1)
    for x in (-12, 11.8):
        slab(clad, x, x + 0.2, 0.2, 14, 4.65, 8.0)
    slab(clad, -12, 12, 13.8, 14, 0.25, 8.0)
    # Side windows: punched in the cladding, framed.
    for x in (-12.02, 12.02):
        for y in (3.5, 6.5, 9.5, 12.0):
            for z0 in (1.2, 5.3):
                slab(g, x - 0.02, x + 0.02, y - 0.8, y + 0.8, z0, z0 + 1.6)
                for zz in (z0 - 0.06, z0 + 1.6):
                    slab(alu, x - 0.05, x + 0.05, y - 0.86, y + 0.86, zz, zz + 0.06)
                for yy in (y - 0.86, y - 0.03, y + 0.8):
                    slab(alu, x - 0.05, x + 0.05, yy, yy + 0.06, z0, z0 + 1.6)
    # The terrace: a deck on the first floor's roof, a rail at its edge.
    slab(c, -12, 12, 0.0, 14, 7.95, 8.25)
    slab(deck, -11.8, 11.8, 0.1, 3.6, 8.25, 8.3)
    railing(s, (-11.85, 0.12, 8.3), (11.85, 0.12, 8.3), height=1.1, posts=17)
    for x in (-11.85, 11.85):
        railing(s, (x, 0.12, 8.3), (x, 3.5, 8.3), height=1.1, posts=3)
    for k in range(4):
        z = 8.3 + 0.22 * (k + 1)
        rod(s, (-11.85, 0.12, z), (11.85, 0.12, z), 0.012)
    # Race control: a sill, glass leaning out, the sign over it, a roof.
    slab(grey, -9, 9, 3.6, 3.9, 8.3, 8.9)
    prism(g, [(3.75, 8.9), (3.3, 11.0), (3.36, 11.0), (3.81, 8.9)], -8.9, 8.9)
    for i in range(13):
        x = -8.95 + i * 17.9 / 12
        prism(alu, [(3.7, 8.9), (3.25, 11.0), (3.38, 11.0), (3.83, 8.9)], x - 0.05, x + 0.05)
    slab(clad, -12, -9, 3.6, 14, 8.3, 11.6)
    slab(clad, 9, 12, 3.6, 14, 8.3, 11.6)
    slab(clad, -9, 9, 13.8, 14, 8.3, 11.6)
    for x in (-12.02, 12.02):                  # windows in race control's ends
        for y in (6.0, 10.0):
            slab(g, x - 0.02, x + 0.02, y - 1.0, y + 1.0, 9.0, 10.6)
            for zz in (8.94, 10.6):
                slab(alu, x - 0.05, x + 0.05, y - 1.06, y + 1.06, zz, zz + 0.06)
            for yy in (y - 1.06, y - 0.03, y + 1.0):
                slab(alu, x - 0.05, x + 0.05, yy, yy + 0.06, 9.0, 10.6)
    slab(grey, -9.3, 9.3, 2.9, 3.4, 11.0, 11.6)
    sheet(control, -9, 9, 11.0, 11.6, 2.895)
    slab(c, -12, 12, 2.9, 14, 11.6, 11.85)
    slab(alu, -12.05, 12.05, 2.85, 14.05, 11.85, 11.95)
    # On the roof: a rail, plant, aerials and flagpoles.
    railing(s, (-11.9, 3.0, 11.95), (11.9, 3.0, 11.95), height=1.1, posts=12)
    for x, w in ((-6, 2.4), (5, 1.6)):
        slab(paint("plant grey", (0.55, 0.56, 0.56), 0.6, 0.3, tile=1.5), x - w / 2, x + w / 2, 8.0, 10.0, 11.95, 13.1)
        for k in range(int(w / 0.8)):
            cyl(d, 0.32, 0.05, (x - w / 2 + 0.4 + k * 0.8, 9.0, 13.12), n=14)
    rod(s, (9, 11, 11.95), (9, 11, 16.5), 0.04)
    for z in (13.5, 15.0, 16.2):
        rod(s, (8.6, 11, z), (9.4, 11, z), 0.015)
    for k, (x, colour) in enumerate(((-11.2, (0.01, 0.03, 0.12)), (-9.4, (0.75, 0.03, 0.03)), (-7.6, (0.9, 0.9, 0.88)))):
        rod(white(), (x, 0.4, 8.3), (x, 0.4, 14.5), 0.035)
        cloth = material(f"flag cloth {k}", colour, 0.8)
        wave = lambda u, v, k=k: 0.12 * math.sin(u * 5.5 + k) * u
        sheet(cloth, x + 0.04, x + 1.34, 13.5, 14.35, 0.4, nu=6, nv=1, bend=wave)
    # Downpipes at the back corners.
    for x in (-11.7, 11.7):
        rod(s, (x, 14.08, 11.9), (x, 14.08, 0.05), 0.06)
    finish("pit_building")


if wanted("pit_building"):
    pit_building()


# ======================================================================
# One stretch of the pit side, built (V12; `app/src/pits.rs` places these,
# a bay being one garage's 6 m of the straight). r09 is the reference: a
# storey of glass over the garages behind a balcony, a number at every
# door, a debris fence in panels on the pit wall, a signalling platform
# behind it, and on the lane what a team leaves there.
#   pit_upper     the storey over one garage: balcony, rail, glass, roof,
#                 and the bay's number on a blade sign and on the pier
#                 (material "BayNumber": twelve numbers in one picture,
#                 two across and six down; the game moves it to its own)
#   pit_wall      6 m of debris fence on the pit wall: its origin is the
#                 foot of the wall's lane side, the wall under it the
#                 simulation's (0.5 m thick, 1.3 m tall)
#   pit_perch     the signalling platform behind the fence, with its crew
#   pit_kit_<k>   what stands on one bay of the lane, origin the door's
#                 sill: tyres, a trolley, a jack, air bottles, a boom,
#                 cones, a board, and three or four people
# ======================================================================
def bay_numbers():
    def draw():
        field = material("bay field", (0.015, 0.015, 0.02))
        ink = material("bay ink", (0.95, 0.8, 0.06))
        for k in range(12):
            x, z = 0.5 * (k % 2), (5 - k // 2) * 0.5
            rect("field", x, z, x + 0.5, z + 0.5, 0, field)
            for a, b, c, e in ((0.03, 0.03, 0.47, 0.045), (0.03, 0.455, 0.47, 0.47)):
                rect("rule", x + a, z + b, x + c, z + e, -0.001, ink)
            text(f"{k + 1}", 0.34, (x + 0.25, -0.002, z + 0.25), ink, depth=0, bold=0.035, fit=(0.38, 0.34))
    return picture("BayNumber", design("bay_numbers", (0, 0, 1.0, 3.0), 256, draw, grime=0.05, streaks=0.1,
                                       seed=31), 0.4)


NUMBER_UV = ((0, 5 / 6), (0.5, 5 / 6), (0.5, 1), (0, 1))   # the first number's place in the picture


def pit_upper():
    clear(512)
    num = bay_numbers()
    clad = photo("pit cladding", "cladding", (0.86, 0.87, 0.88), 0.5, 0.15, grey=(0.8, 0.07), rot=True)
    grey = photo("pit cladding dark", "cladding", (0.2, 0.22, 0.25), 0.45, 0.3, grey=(0.8, 0.07), rot=True)
    c = concrete()
    alu = paint("aluminium", (0.6, 0.62, 0.64), 0.35, 0.8, tile=1.5)
    g = material("suite glass", (0.12, 0.17, 0.22), 0.03, 0.9)
    deck = photo("terrace deck", "deck", (0.9, 0.9, 0.9), 0.75)
    roofing = photo("roof membrane", "old concrete", (0.5, 0.5, 0.52), 0.9)
    blind = paint("blind", (0.75, 0.74, 0.7), 0.7, tile=1.0)
    s, d = steel(), dark_steel()
    # The floor: a slab that comes 1.3 m out over the doors as a balcony,
    # on steel brackets; a deck on it and a rail with a glass infill.
    slab(c, -3, 3, -1.3, 14, 5.06, 5.3)
    slab(alu, -3, 3, -1.34, -1.3, 5.02, 5.34)
    for x in (-1.5, 1.5):
        prism(d, [(-1.25, 5.06), (-0.02, 5.06), (-0.02, 4.55)], x - 0.04, x + 0.04)
    slab(deck, -3, 3, -1.28, 2.0, 5.3, 5.33)
    for x in (-3, -1, 1, 3):
        rod(s, (x, -1.22, 5.33), (x, -1.22, 6.4), 0.025)
    rod(s, (-3, -1.22, 6.4), (3, -1.22, 6.4), 0.03)
    rod(s, (-3, -1.22, 5.45), (3, -1.22, 5.45), 0.015)
    slab(g, -2.95, 2.95, -1.225, -1.215, 5.5, 6.3)
    # The glazed front, set 2 m back: a sill of cladding, glass in a
    # frame of mullions, blinds half down behind two of its four lights.
    slab(grey, -3, 3, 1.98, 2.12, 5.33, 5.75)
    slab(g, -3, 3, 2.04, 2.08, 5.75, 7.75)
    for x in (-3, -1.5, 0, 1.5, 3):
        slab(alu, x - 0.04, x + 0.04, 1.96, 2.06, 5.75, 7.75)
    for z in (5.75, 7.0, 7.75):
        slab(alu, -3, 3, 1.96, 2.06, z - 0.04, z + 0.04)
    for x0, drop in ((-2.92, 0.5), (0.08, 0.28)):
        slab(blind, x0, x0 + 1.34, 2.07, 2.075, 7.71 - drop, 7.71)
    slab(grey, -3, 3, 1.98, 2.12, 7.79, 8.0)
    # Party walls (the row's ends show them), the back, the roof and its
    # edge, which comes out over the glass.
    for x in (-3.0, 2.98):
        slab(clad, x, x + 0.02, 2.0, 14, 5.3, 8.0)
    slab(clad, -3, 3, 13.85, 14, 5.06, 8.0)
    slab(c, -3, 3, 0.7, 14.05, 8.0, 8.2)
    slab(alu, -3, 3, 0.64, 0.7, 7.96, 8.26)
    slab(roofing, -3, 3, 0.75, 14, 8.2, 8.22)
    slab(paint("plant grey", (0.55, 0.56, 0.56), 0.6, 0.3, tile=1.5), -1.2, 0.8, 8.0, 9.6, 8.22, 9.1)
    cyl(d, 0.34, 0.05, (-0.2, 8.8, 9.12), n=14)
    # The bay's number: on a blade that stands out from the pier, read
    # from along the lane, and flat on the pier, read from across it.
    slab(d, 2.6, 2.64, -0.8, -0.1, 3.25, 3.95)
    rod(s, (2.62, -0.1, 3.9), (2.62, 0.0, 3.9), 0.015)
    rod(s, (2.62, -0.1, 3.3), (2.62, 0.0, 3.3), 0.015)
    quad(num, [(2.598, -0.15, 3.3), (2.598, -0.75, 3.3), (2.598, -0.75, 3.9), (2.598, -0.15, 3.9)], NUMBER_UV, (-1, 0, 0))
    quad(num, [(2.642, -0.75, 3.3), (2.642, -0.15, 3.3), (2.642, -0.15, 3.9), (2.642, -0.75, 3.9)], NUMBER_UV, (1, 0, 0))
    quad(num, [(-2.98, -0.055, 2.5), (-2.58, -0.055, 2.5), (-2.58, -0.055, 2.9), (-2.98, -0.055, 2.9)], NUMBER_UV, (0, -1, 0))
    finish("pit_upper")


if wanted("pit_upper"):
    pit_upper()


def fence_mesh():
    """Welded mesh, 100 by 200 mm, as a picture cut out by its alpha and
    laid on by the metre."""
    def draw():
        wire = material("fence wire", (0.2, 0.21, 0.22))
        for i in range(10):
            rect("v", 0.046 + 0.1 * i, 0, 0.054 + 0.1 * i, 1, 0, wire)
        for j in range(5):
            rect("h", 0, 0.096 + 0.2 * j, 1, 0.104 + 0.2 * j, -0.001, wire)
    return picture("fence mesh", design("pit_fence", (0, 0, 1, 1), 256, draw, grime=0, alpha=True),
                   0.45, 0.6, alpha=True)


def pit_wall():
    clear(256)
    s = steel()
    mesh = fence_mesh()
    num = bay_numbers()
    y = -0.25
    for x in (-3, -1, 1, 3):
        rod(s, (x, y, 1.25), (x, y, 3.3), 0.035, square=True)
        rod(s, (x, y, 3.3), (x, y - 0.45, 3.75), 0.035, square=True)
        box(s, (0.18, 0.22, 0.012), (x, y, 1.306))
    for x0 in (-3, -1, 1):
        a, b = x0 + 0.075, x0 + 1.925
        for p, q in (((a, y, 1.42), (b, y, 1.42)), ((a, y, 3.24), (b, y, 3.24)),
                     ((a, y, 1.42), (a, y, 3.24)), ((b, y, 1.42), (b, y, 3.24))):
            rod(s, p, q, 0.02)
        quad(mesh, [(a, y, 1.42), (b, y, 1.42), (b, y, 3.24), (a, y, 3.24)],
             [(a, 1.42), (b, 1.42), (b, 3.24), (a, 3.24)])
        quad(mesh, [(a, y, 3.3), (b, y, 3.3), (b, y - 0.45, 3.75), (a, y - 0.45, 3.75)],
             [(a, 3.3), (b, 3.3), (b, 3.94), (a, 3.94)])
    for z in (1.95, 2.65):
        rod(s, (-3, y - 0.045, z), (3, y - 0.045, z), 0.008)
    rod(s, (-3, y - 0.45, 3.75), (3, y - 0.45, 3.75), 0.014)
    # On the lane's side of the wall: the bay's number where its crew
    # stands, and a steel channel for the cables along the foot.
    quad(num, [(0.25, 0.012, 0.55), (-0.25, 0.012, 0.55), (-0.25, 0.012, 1.05), (0.25, 0.012, 1.05)], NUMBER_UV, (0, 1, 0))
    slab(s, -3, 3, 0.0, 0.1, 0.0, 0.07)
    finish("pit_wall")


if wanted("pit_wall"):
    pit_wall()


# The crews' overalls, by bay: a top and legs of one colour, as a team's.
CREWS = [((0.02, 0.05, 0.2), (0.02, 0.05, 0.2)), ((0.55, 0.03, 0.03), (0.03, 0.03, 0.035)),
         ((0.035, 0.035, 0.04), (0.035, 0.035, 0.04)), ((0.8, 0.3, 0.03), (0.04, 0.05, 0.08))]


def crew(templates, rng, pose, at, turn, colours):
    """One of a team: `person`, dressed in the team's overalls."""
    global TOPS, LEGS, SHORTS
    kept = TOPS, LEGS, SHORTS
    TOPS, LEGS, SHORTS = [colours[0]], [colours[1]], [colours[1]]
    try:
        t = rng.choice([t for t in templates if t["name"] == pose])
        return person(t, rng, at, turn, rng.uniform(0.96, 1.05))
    finally:
        TOPS, LEGS, SHORTS = kept


def screens(name, seed):
    """A timing screen: rows of a list, drawn as bars."""
    def draw():
        rect("bg", 0, 0, 0.5, 0.3, 0, material("scr bg", (0.0, 0.015, 0.05)))
        r = random.Random(seed)
        for i in range(9):
            z = 0.265 - i * 0.03
            rect("n", 0.02, z - 0.009, 0.045, z + 0.009, -0.001, material("scr amber", (0.95, 0.6, 0.05)))
            rect("a", 0.06, z - 0.009, 0.06 + r.uniform(0.12, 0.2), z + 0.009, -0.001, material("scr ink", (0.8, 0.86, 0.92)))
            rect("b", 0.38, z - 0.009, 0.48, z + 0.009, -0.001,
                 material("scr green" if r.random() < 0.3 else "scr ink", (0.1, 0.8, 0.25)))
    return picture(name, design(name, (0, 0, 0.5, 0.3), 128, draw, grime=0), 0.2, emit=1.2)


def pit_perch():
    clear(256)

    def draw_sign():
        navy = material("ps navy", (0.01, 0.02, 0.07))
        ink = material("ps white", (0.92, 0.92, 0.9))
        red = material("ps red", (0.75, 0.03, 0.03))
        rect("field", -1.7, 0, 1.7, 0.34, 0, navy)
        rect("stripe", -1.7, 0, 1.7, 0.035, -0.001, red)
        text(CIRCUIT + "  ·  PIT WALL", 0.2, (0, -0.002, 0.19), ink, depth=0, bold=0.02, italic=0.1, spacing=1.2, fit=(3.1, 0.2))
    sign = picture("perch sign", design("perch_sign", (-1.7, 0, 1.7, 0.34), 512, draw_sign, grime=0.05, streaks=0.2,
                                        seed=33), 0.4)
    scr = screens("perch_screen", 5)
    s, d = steel(), dark_steel()
    tread = photo("tread plate", "tread", (0.75, 0.76, 0.78), 0.45, 0.7)
    body = paint("perch paint", (0.015, 0.03, 0.1), 0.45, 0.2, tile=1.5)
    top = photo("perch roof", "corrugated", (0.75, 0.76, 0.78), 0.5, 0.6)
    # A floor of tread plate 0.9 m up on a steel frame, panelled below.
    for x in (-1.56, 1.56):
        for y in (0.06, 1.44):
            rod(s, (x, y, 0), (x, y, 3.2), 0.035, square=True)
    slab(tread, -1.6, 1.6, 0.0, 1.5, 0.84, 0.9)
    for x in (-1.6, 1.58):
        slab(body, x, x + 0.02, 0.05, 1.45, 0.05, 0.84)
    slab(body, -1.6, 1.6, 1.47, 1.49, 0.05, 0.84)
    # Steps up from the lane, a rail round the lane's side.
    # (The steps run along the wall from the platform's end: across the
    # lane they would stand in the fast lane.)
    for i in range(5):
        box(tread, (0.3, 0.86, 0.04), (2.86 - 0.28 * i, 1.0, 0.18 * (i + 1) - 0.02))
    for y in (0.57, 1.43):
        rod(s, (3.0, y, 0.05), (1.6, y, 0.95), 0.04, square=True)
        rod(s, (3.0, y, 1.0), (1.6, y, 1.9), 0.022)
        rod(s, (3.0, y, 0.0), (3.0, y, 1.0), 0.022)
    railing(s, (-1.56, 1.46, 0.9), (1.56, 1.46, 0.9), height=1.0, posts=4)
    railing(s, (-1.56, 0.3, 0.9), (-1.56, 1.46, 0.9), height=1.0, posts=2)
    # The roof, its edge the circuit's name toward the lane and the road.
    slab(top, -1.75, 1.75, -0.15, 1.65, 3.2, 3.27)
    slab(body, -1.75, 1.75, 1.65, 1.68, 3.0, 3.34)
    slab(body, -1.75, 1.75, -0.18, -0.15, 3.0, 3.34)
    quad(sign, [(1.7, 1.682, 3.0), (-1.7, 1.682, 3.0), (-1.7, 1.682, 3.34), (1.7, 1.682, 3.34)], facing=(0, 1, 0))
    quad(sign, [(-1.7, -0.182, 3.0), (1.7, -0.182, 3.0), (1.7, -0.182, 3.34), (-1.7, -0.182, 3.34)], facing=(0, -1, 0))
    # A desk along the wall's side with three screens, stools at it.
    slab(d, -1.45, 1.45, 0.08, 0.5, 1.82, 1.86)
    for x in (-1.4, 0, 1.4):
        rod(s, (x, 0.12, 0.9), (x, 0.12, 1.82), 0.02, square=True)
    for x in (-0.95, -0.15, 0.65):
        slab(d, x, x + 0.56, 0.13, 0.16, 1.9, 2.26)
        rod(d, (x + 0.28, 0.16, 1.86), (x + 0.28, 0.16, 1.95), 0.02, square=True)
        quad(scr, [(x + 0.53, 0.162, 1.92), (x + 0.03, 0.162, 1.92), (x + 0.03, 0.162, 2.24), (x + 0.53, 0.162, 2.24)],
             facing=(0, 1, 0))
    seat = paint("stool seat", (0.03, 0.03, 0.035), 0.6, tile=0.6)
    for x in (-0.7, 0.2):
        cyl(seat, 0.17, 0.05, (x, 0.95, 1.55), n=12)
        rod(s, (x, 0.95, 0.9), (x, 0.95, 1.53), 0.025)
        cyl(s, 0.2, 0.02, (x, 0.95, 0.91), n=10)
    if bundle:
        templates = make_templates()
        rng = random.Random(41)
        crew(templates, rng, "sit_lean", (-0.7, 0.98, 1.57), 0.05, CREWS[1])
        crew(templates, rng, "sit", (0.2, 0.98, 1.57), -0.1, CREWS[1])
        crew(templates, rng, "stand_hips", (1.1, 0.75, 0.9), 0.2, CREWS[2])
        for t in templates:
            bpy.data.objects.remove(t["obj"])
    finish("pit_perch", " crew")


if wanted("pit_perch"):
    pit_perch()


def pit_kit(k):
    clear(256)
    rng = random.Random(50 + k)
    s, d = steel(), dark_steel()
    tyre = paint("slick", (0.03, 0.03, 0.032), 0.85, tile=0.7)
    rim = paint("rim paint", (0.5, 0.51, 0.53), 0.3, 0.85, tile=0.5)
    mark = material("tyre mark", [(0.85, 0.7, 0.05), (0.8, 0.8, 0.78), (0.75, 0.05, 0.04)][k % 3], 0.6)
    team = paint("team paint", CREWS[k % 3][0] if k % 3 != 2 else (0.05, 0.4, 0.14), 0.4, 0.2, tile=1.0)
    red = paint("extinguisher red", (0.6, 0.03, 0.02), 0.35, 0.1, tile=0.6)
    yellow = paint("jack yellow", (0.85, 0.6, 0.03), 0.45, 0.1, tile=0.8)
    cone_mat = paint("cone orange", (0.95, 0.27, 0.02), 0.55, tile=0.6)
    band = material("cone band", (0.9, 0.9, 0.88), 0.3)
    foot = rubber()

    def wheel(at, axis="Z"):
        cyl(tyre, 0.34, 0.3, at, n=18, axis=axis)
        cyl(mark, 0.27, 0.304, at, n=18, axis=axis)
        cyl(rim, 0.215, 0.31, at, n=14, axis=axis)
        cyl(d, 0.07, 0.316, at, n=8, axis=axis)

    def stack(x, y, n=4):
        for i in range(n):
            wheel((x + rng.uniform(-0.02, 0.02), y + rng.uniform(-0.02, 0.02), 0.15 + 0.3 * i))

    def trolley(x, y, wheels=4):
        """A flat cart, its handle at +x, with wheels stood on it."""
        slab(team, x - 0.75, x + 0.75, y - 0.36, y + 0.36, 0.2, 0.25)
        for cx in (x - 0.62, x + 0.62):
            for cy in (y - 0.28, y + 0.28):
                cyl(foot, 0.08, 0.05, (cx, cy, 0.08), n=10, axis="Y")
                rod(s, (cx, cy, 0.08), (cx, cy, 0.2), 0.015)
        for cy in (y - 0.3, y + 0.3):
            rod(s, (x + 0.73, cy, 0.25), (x + 0.86, cy, 1.0), 0.016)
        rod(s, (x + 0.86, y - 0.3, 1.0), (x + 0.86, y + 0.3, 1.0), 0.018)
        for i in range(wheels):
            wheel((x - 0.52 + 0.33 * i, y, 0.25 + 0.34), "X")

    def jack(x, y):
        """A quick-lift jack: a long handle on two small wheels."""
        for cx in (x - 0.22, x + 0.22):
            cyl(foot, 0.09, 0.06, (cx, y, 0.09), n=10, axis="X")
        rod(yellow, (x - 0.26, y, 0.09), (x + 0.26, y, 0.09), 0.02)
        for cx in (x - 0.18, x + 0.18):
            rod(yellow, (cx, y, 0.09), (x + (cx - x) * 0.3, y - 1.45, 0.92), 0.022)
            rod(yellow, (cx, y, 0.09), (cx, y + 0.3, 0.06), 0.022)
        rod(yellow, (x - 0.3, y - 1.45, 0.92), (x + 0.3, y - 1.45, 0.92), 0.02)
        slab(d, x - 0.2, x + 0.2, y + 0.28, y + 0.36, 0.03, 0.1)

    def bottles(x, y):
        """Two air bottles on a sack truck."""
        for cx in (x - 0.13, x + 0.13):
            cyl(team, 0.115, 1.25, (cx, y, 0.73), n=12)
            cyl(d, 0.05, 0.12, (cx, y, 1.41), n=8)
        slab(s, x - 0.3, x + 0.3, y - 0.16, y + 0.05, 0.04, 0.1)
        for cx in (x - 0.3, x + 0.3):
            rod(s, (cx, y + 0.14, 0.1), (cx, y + 0.14, 1.45), 0.016)
            cyl(foot, 0.1, 0.05, (cx, y + 0.16, 0.1), n=10, axis="X")
        rod(s, (x - 0.3, y + 0.14, 1.45), (x + 0.3, y + 0.14, 1.45), 0.016)
        rod(foot, (x, y - 0.02, 1.45), (x + 0.5, y - 0.6, 0.03), 0.012)

    def cone(x, y):
        cyl(cone_mat, 0.15, 0.62, (x, y, 0.34), n=14, r2=0.028)
        cyl(band, 0.112, 0.09, (x, y, 0.4), n=14, r2=0.097, caps=False)
        box(foot, (0.36, 0.36, 0.035), (x, y, 0.018))

    def extinguisher(x, y):
        cyl(red, 0.09, 0.55, (x, y, 0.3), n=10)
        cyl(d, 0.035, 0.12, (x, y, 0.63), n=6)
        rod(foot, (x, y, 0.66), (x + 0.12, y - 0.05, 0.35), 0.01)

    def boom(x):
        """The air line's boom, swung out from over the door."""
        rod(d, (x, 0.0, 3.85), (x, -4.6, 3.6), 0.04, square=True)
        rod(s, (x, 0.0, 4.6), (x, -3.0, 3.72), 0.012)
        slab(d, x - 0.08, x + 0.08, -0.06, 0.0, 3.7, 4.65)
        rod(foot, (x, -4.55, 3.58), (x + 0.05, -4.4, 1.5), 0.012)
        rod(foot, (x, -2.4, 3.7), (x - 0.05, -2.3, 1.9), 0.012)
        cyl(yellow, 0.05, 0.18, (x + 0.05, -4.4, 1.42), n=8)

    def chest(x, y):
        slab(team, x - 0.45, x + 0.45, y - 0.28, y + 0.28, 0.15, 1.05)
        for i in range(5):
            z = 0.25 + i * 0.16
            box(s, (0.6, 0.02, 0.02), (x, y - 0.29, z + 0.08))
            slab(d, x - 0.44, x + 0.44, y - 0.283, y - 0.28, z, z + 0.008)
        for cx in (x - 0.38, x + 0.38):
            for cy in (y - 0.2, y + 0.2):
                cyl(foot, 0.06, 0.04, (cx, cy, 0.08), n=8, axis="X")

    # What every bay has: the boom, an extinguisher at each pier, cones
    # at the corners of its box on the lane (the box is painted 1.6 to
    # 5.4 m from the door, `pits.rs`).
    boom(-2.2 if k % 2 else 2.2)
    extinguisher(-2.75, -0.35)
    extinguisher(2.75, -0.35)
    places = [  # stacks, trolleys, jacks, bottles, chests, cones
        dict(stacks=[(-2.3, -1.0), (-1.55, -0.95), (2.3, -1.6)], trolleys=[(0.9, -1.0, 4)], jacks=[(-0.4, -2.2)],
             bottles=[(2.2, -0.7)], chests=[], cones=[(-2.5, -1.7), (2.5, -5.4)]),
        dict(stacks=[(2.25, -0.95), (2.3, -1.75)], trolleys=[(-1.3, -1.2, 3)], jacks=[(0.9, -1.9)],
             bottles=[(-2.4, -0.6)], chests=[(1.2, -0.7)], cones=[(-2.5, -5.4), (2.5, -1.7), (0, -5.45)]),
        dict(stacks=[(-2.3, -0.9), (2.3, -0.9), (1.5, -0.95)], trolleys=[(-0.6, -1.3, 4)], jacks=[(1.6, -2.4)],
             bottles=[(-2.35, -1.8)], chests=[(-1.0, -0.55)] if False else [], cones=[(2.5, -5.4)]),
    ][k % 3]
    for x, y in places["stacks"]:
        stack(x, y, 4 if rng.random() < 0.7 else 3)
    for x, y, n in places["trolleys"]:
        trolley(x, y, n)
    for x, y in places["jacks"]:
        jack(x, y)
    for x, y in places["bottles"]:
        bottles(x, y)
    for x, y in places["chests"]:
        chest(x, y)
    for x, y in places["cones"]:
        cone(x, y)
    # The team's board, leant on the pit wall (11.5 m from the door).
    def draw_board():
        rect("f", 0, 0, 0.6, 0.8, 0, material("pb black", (0.02, 0.02, 0.022)))
        ink = material("pb ink", [(0.95, 0.8, 0.05), (0.92, 0.92, 0.9), (0.2, 0.85, 0.3)][k % 3])
        for i, line in enumerate((f"P{k + 2}", f"+{0.4 + 0.7 * k:.1f}", f"L{12 - k}")):
            text(line, 0.2, (0.3, -0.002, 0.66 - i * 0.25), ink, depth=0, bold=0.03, fit=(0.5, 0.2))
    board = picture("pit board", design(f"pit_board_{k}", (0, 0, 0.6, 0.8), 128, draw_board, grime=0.05, seed=60 + k), 0.5)
    bx = (-1.8, -2.55, 2.1)[k % 3]
    quad(board, [(bx + 0.3, -11.3, 0.02), (bx - 0.3, -11.3, 0.02), (bx - 0.3, -11.46, 0.8), (bx + 0.3, -11.46, 0.8)],
         facing=(0, 1, 0.2))
    slab(d, bx - 0.31, bx + 0.31, -11.5, -11.47, 0.0, 0.82)
    if k % 3 == 0:
        # The pit lane's speed limit, on a post at the wall where its line
        # crosses the lane.
        def draw_limit():
            ring("red", (0.3, 0.3), 0.3, 0.0, 0, material("sl red", (0.75, 0.03, 0.03)), 48)
            ring("white", (0.3, 0.3), 0.235, 0.0, -0.001, material("sl white", (0.92, 0.92, 0.9)), 48)
            text("60", 0.3, (0.3, -0.002, 0.3), material("sl black", (0.02, 0.02, 0.02)), depth=0, bold=0.03, fit=(0.36, 0.3))
        limit = picture("speed limit", design("pit_limit", (0, 0, 0.6, 0.6), 128, draw_limit, grime=0.04,
                                              seed=70, alpha=True), 0.4, alpha=True)
        x = 2.85
        rod(s, (x, -11.35, 0), (x, -11.35, 2.7), 0.03)
        slab(s, x - 0.012, x + 0.012, -11.66, -11.04, 2.08, 2.7)
        quad(limit, [(x + 0.014, -11.65, 2.09), (x + 0.014, -11.05, 2.09), (x + 0.014, -11.05, 2.69), (x + 0.014, -11.65, 2.69)],
             facing=(1, 0, 0))
        quad(limit, [(x - 0.014, -11.05, 2.09), (x - 0.014, -11.65, 2.09), (x - 0.014, -11.65, 2.69), (x - 0.014, -11.05, 2.69)],
             facing=(-1, 0, 0))
    if bundle:
        templates = make_templates()
        mine, other, marshal = CREWS[k % 3], CREWS[(k + 1) % 3], CREWS[3]
        people = [
            [("stand_hips", (-0.9, -1.9, 0), 0.4, mine), ("stand", (0.3, -2.3, 0), 2.7, mine),
             ("stand", (1.7, -10.9, 0), 0.1, mine), ("stand_hips", (-2.3, -10.2, 0), 2.2, marshal)],
            [("stand", (-0.2, -2.4, 0), 1.3, mine), ("stand_hips", (0.5, -2.9, 0), -1.9, mine),
             ("stand_camera", (-1.6, -7.6, 0), 3.3, None), ("stand", (-2.3, -9.3, 0), 0.3, mine)],
            [("stand_hips", (0.4, -1.6, 0), 0.0, mine), ("stand", (-1.5, -2.2, 0), -0.8, mine),
             ("stand", (-0.4, -10.9, 0), 0.15, mine), ("stand_hips", (0.5, -10.7, 0), -0.4, other)],
        ][k % 3]
        for pose, at, turn, colours in people:
            if colours:
                crew(templates, rng, pose, at, turn, colours)
            else:
                person(rng.choice([t for t in templates if t["name"] == pose]), rng, at, turn, 1.0)
        for t in templates:
            bpy.data.objects.remove(t["obj"])
    finish(f"pit_kit_{k}", " crew")


for k in range(3):
    if wanted(f"pit_kit_{k}"):
        pit_kit(k)


# --- The timing tower: a 14 m pylon at the end of the pit straight, a lit
# board of round lamps showing the first two places (cars 7 and 12) in a
# lettering of its own, the circuit's name above, a ladder at the back.
FONT = {   # five by seven, drawn for the tower
    "0": ["01110", "10011", "10101", "10101", "10101", "11001", "01110"],
    "1": ["00110", "01110", "10110", "00110", "00110", "00110", "11111"],
    "2": ["01110", "10011", "00011", "00110", "01100", "11000", "11111"],
    "7": ["11111", "00011", "00110", "00110", "01100", "01100", "01100"],
}


def lamp_board(path, cols, rows, lines, cell=8):
    """A board of round lamps, cols x rows, each `cell` pixels: `lines`
    lists (glyphs, scale, col, row, colour) to light, and bars as
    ("bar", col, row, w, h, colour). Unlit lamps are dark."""
    W, H = cols * cell, rows * cell
    lit = np.zeros((rows, cols, 3), np.float32)
    on = np.zeros((rows, cols), bool)
    for item in lines:
        if item[0] == "bar":
            _, c0, r0, w, h, colour = item
            on[r0:r0 + h, c0:c0 + w] = True
            lit[r0:r0 + h, c0:c0 + w] = colour
            continue
        glyphs, scale, c0, r0, colour = item
        c = c0
        for ch in glyphs:
            for gr, line in enumerate(FONT[ch]):
                for gc, bit in enumerate(line):
                    if bit == "1":
                        rr, cc = r0 + gr * scale, c + gc * scale
                        on[rr:rr + scale, cc:cc + scale] = True
                        lit[rr:rr + scale, cc:cc + scale] = colour
            c += 6 * scale
    yy, xx = np.mgrid[0:cell, 0:cell]
    dist = np.sqrt((yy - (cell - 1) / 2) ** 2 + (xx - (cell - 1) / 2) ** 2)
    dot = np.clip((cell * 0.4 - dist) / 1.2, 0, 1)[:, :, None]
    glow = np.clip((cell * 0.62 - dist) / (cell * 0.3), 0, 1)[:, :, None] * 0.25
    img = np.zeros((H, W, 4), np.float32)
    img[:, :, 3] = 1
    off = np.array([0.05, 0.05, 0.055], np.float32)
    for r in range(rows):
        for c in range(cols):
            colour = lit[r, c] if on[r, c] else off
            px = colour * dot + (colour * glow if on[r, c] else 0) + 0.012 * (1 - dot)
            img[r * cell:(r + 1) * cell, c * cell:(c + 1) * cell, :3] = px
    img = img[::-1].copy()      # rows were counted from the top; pictures start at the bottom
    im = bpy.data.images.new("lamps", W, H)
    im.pixels.foreach_set(np.clip(img, 0, 1).ravel())
    im.file_format = "JPEG"
    im.save(filepath=path, quality=90)
    bpy.data.images.remove(im)
    return path


def timing_tower():
    clear(512)
    amber, white_ = (1.0, 0.62, 0.08), (0.95, 0.95, 0.9)
    leds = lamp_board(os.path.join(PREP, "design_timing_lamps.jpg"), 60, 56, [
        ("1", 3, 2, 4, amber), ("bar", 19, 4, 3, 21, (0.95, 0.68, 0.02)), ("7", 3, 42, 4, white_),
        ("2", 3, 2, 31, amber), ("bar", 19, 31, 3, 21, (0.15, 0.35, 0.95)), ("12", 3, 26, 31, white_),
    ])
    board = picture("timing lamps", leds, 0.3, emit=2.5)

    def draw_head():
        navy = material("th navy", (0.01, 0.02, 0.07))
        white = material("th white", (0.92, 0.92, 0.9))
        red = material("th red", (0.75, 0.03, 0.03))
        rect("field", -1.6, 0, 1.6, 1.0, 0, navy)
        rect("stripe", -1.6, 0.0, 1.6, 0.07, -0.001, red)
        text("VALMORE", 0.42, (0, -0.002, 0.62), white, depth=0, bold=0.035, italic=0.12, spacing=1.05, fit=(2.9, 0.42))
        text("P A R K", 0.18, (0, -0.002, 0.26), white, depth=0, bold=0.01, fit=(2.9, 0.18))
    head = picture("tower head", design("timing_head", (-1.6, 0, 1.6, 1.0), 512, draw_head, grime=0.05,
                                        streaks=0.3, seed=16), 0.4)
    body = paint("tower grey", (0.16, 0.17, 0.19), 0.45, 0.4, tile=2.0)
    s, d, cold, c = steel(), dark_steel(), old_concrete(), concrete()
    # Footing and the column, clad, with seams and a service door.
    slab(cold, -1.3, 1.3, -0.9, 0.9, -0.2, 0.45)
    slab(body, -0.6, 0.6, -0.4, 0.4, 0.45, 9.0)
    for z in (2.5, 4.5, 6.5):
        slab(d, -0.61, 0.61, -0.41, 0.41, z, z + 0.02)
    slab(d, -0.35, 0.35, 0.4, 0.43, 0.5, 2.4)
    # The head: a frame round the lamps and the name above.
    slab(body, -1.7, 1.7, -0.45, 0.45, 9.0, 14.0)
    slab(d, -1.62, 1.62, -0.48, -0.45, 9.3, 12.4)
    sheet(board, -1.5, 1.5, 9.4, 12.2, -0.49)
    slab(d, -1.62, 1.62, -0.48, -0.45, 12.6, 13.8)
    sheet(head, -1.6, 1.6, 12.7, 13.7, -0.49)
    slab(s, -1.75, 1.75, -0.5, 0.5, 13.98, 14.05)
    # Hoods over the board against the sun.
    prism(d, [(-0.45, 12.5), (-0.8, 12.42), (-0.8, 12.38), (-0.45, 12.45)], -1.7, 1.7)
    cyl(material("warning lamp", (0.9, 0.04, 0.02), 0.3, emit=2.0), 0.08, 0.15, (0, 0, 14.12), n=10)
    # The back: a ladder in a cage up to a platform.
    for x in (-0.25, 0.25):
        rod(s, (x, 0.65, 0.45), (x, 0.65, 9.0), 0.022)
    for k in range(28):
        z = 0.75 + k * 0.3
        rod(s, (-0.25, 0.65, z), (0.25, 0.65, z), 0.014)
    for k in range(8):
        z = 2.6 + k * 0.85
        for a0, a1 in ((0, 1), (1, 2), (2, 3), (3, 4)):
            p = lambda a: (0.38 * math.cos(math.pi * a / 4), 0.65 + 0.38 * math.sin(math.pi * a / 4), z)
            rod(s, p(a0), p(a1), 0.012)
    for a in (0, 2, 4):
        rod(s, (0.38 * math.cos(math.pi * a / 4), 0.65 + 0.38 * math.sin(math.pi * a / 4), 2.6),
            (0.38 * math.cos(math.pi * a / 4), 0.65 + 0.38 * math.sin(math.pi * a / 4), 9.0), 0.012)
    slab(photo("tower tread", "tread", (1, 1, 1), 0.45, 0.8, size=256, tile=(0.5, 0.5)), -1.7, 1.7, 0.45, 1.1, 8.95, 9.0)
    railing(s, (-1.7, 1.08, 9.0), (1.7, 1.08, 9.0), height=1.0, posts=4)
    rod(rubber(), (0.5, 0.42, 0.45), (0.5, 0.42, 9.0), 0.03)
    finish("timing_tower")


if wanted("timing_tower"):
    timing_tower()




# --- The main grandstand: 40 m long (x -20..20), 13 m deep (back along
# +y from its front at y = 0), 10.8 m tall to the top of its roof.
# Fourteen rows of seats over a front wall of banners, three aisles, a
# walkway at the back, a roof on lattice girders. Its people are pictures
# on cards (two triangles each, cut out by alpha): 32 people posed,
# dressed and lit in Blender, photographed to one picture.
CARD_W, CARD_H, CARD_COLS, CARD_ROWS, CARD_SEAT = 0.875, 1.75, 8, 4, 0.45
MROWS = 14
m_row_y = lambda r: 1.0 + 0.8 * r
m_floor = lambda r: 1.6 + 0.45 * r
m_seat_x = lambda k: -19.75 + 0.5 * k
M_AISLES = {19, 20, 39, 40, 59, 60}


def crowd_cards(path):
    """24 seated people (the bottom three rows of cards) and 8 standing
    (the top row), each centred in a card 0.875 by 1.75 m: a seated one
    has its seat 0.45 m above the card's foot, a standing one its feet at
    the foot. Photographed from the front, lit from the front and above,
    with a clear background."""
    clear()
    rng = random.Random(23)
    if bundle:
        templates = make_templates()
        seated = [t for t in templates if t["name"].startswith("sit")]
        standing = [t for t in templates if not t["name"].startswith("sit") and t["name"] != "stand_cheer"]
        weights = seated_weights(seated)
    for j in range(CARD_ROWS):
        for i in range(CARD_COLS):
            cx, cz = (i + 0.5) * CARD_W, j * CARD_H
            if not bundle:
                shirt = material(f"card shirt {i}", TOPS[(i * 3 + j) % len(TOPS)], 0.8)
                skin = material(f"card skin {j}", SKINS[(i + j) % len(SKINS)], 0.6)
                base = cz + (CARD_SEAT if j < 3 else 0.9)
                box(shirt, (0.38, 0.22, 0.55), (cx, 0, base + 0.28))
                cyl(skin, 0.1, 0.22, (cx, 0, base + 0.68), n=10)
                continue
            if j < 3:
                t = rng.choices(seated, weights)[0]
                person(t, rng, (cx, 0, cz + CARD_SEAT), rng.uniform(-0.12, 0.12), rng.uniform(0.95, 1.04))
            else:
                t = standing[i % len(standing)]
                person(t, rng, (cx, 0.1, cz + 0.02), rng.uniform(-0.2, 0.2), rng.uniform(0.93, 0.98))
    if bundle:
        for t in templates:
            bpy.data.objects.remove(t["obj"])
    for mname, (mat, bm) in KIT.items():
        me = bpy.data.meshes.new(mname)
        bm.to_mesh(me)
        o = bpy.data.objects.new(mname, me)
        bpy.context.scene.collection.objects.link(o)
        me.materials.append(mat)
    KIT.clear()
    scene = bpy.context.scene
    W = CARD_COLS * CARD_W
    cam = bpy.data.objects.new("card cam", bpy.data.cameras.new("card cam"))
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = W
    cam.location = (W / 2, -30, CARD_ROWS * CARD_H / 2)
    cam.rotation_euler = (math.pi / 2, 0, 0)
    scene.collection.objects.link(cam)
    scene.camera = cam
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 3.2
    sun.rotation_euler = (math.radians(55), 0, math.radians(-25))
    scene.collection.objects.link(sun)
    world = bpy.data.worlds.new("cards")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.6, 0.62, 0.66, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.9
    scene.world = world
    for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scene.render.engine = engine
            break
        except TypeError:
            pass
    scene.render.film_transparent = True
    scene.view_settings.view_transform = "Standard"
    scene.render.resolution_x = scene.render.resolution_y = 512
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path


def main_stand():
    cards = crowd_cards(os.path.join(PREP, "design_crowd_cards.png"))
    clear(512)
    c, cold = concrete(), old_concrete()
    seat_mat = paint("seat red", (0.42, 0.03, 0.03), 0.45, tile=1.0)
    nosing = paint("step nosing", (0.85, 0.62, 0.04), 0.6, tile=1.0)
    grey = paint("structure grey", (0.34, 0.36, 0.39), 0.45, 0.4, tile=2.0)
    s = steel()
    roof = photo("stand roof", "corrugated", (0.85, 0.87, 0.9), 0.45, 0.7)
    clad = photo("stand cladding", "cladding", (0.7, 0.72, 0.75), 0.5, 0.2, grey=(0.8, 0.07), rot=True)
    people = picture("crowd cards", cards, rough=0.85, alpha=True, cull=True)
    top = MROWS - 1
    # Tiers, seats and aisles.
    for r in range(MROWS):
        y, f = m_row_y(r), m_floor(r)
        slab(c, -20, 20, (0.25 if r == 0 else y - 0.4), 12.4, 0, f)
        k = 0
        while k < 80:
            if k in M_AISLES:
                x = m_seat_x(k) + 0.25
                box(c, (1.0, 0.4, 0.225), (x, y - 0.2, f + 0.1125))
                box(nosing, (1.0, 0.04, 0.012), (x, y - 0.385, f + 0.006))
                box(nosing, (1.0, 0.04, 0.012), (x, y + 0.015, f + 0.231))
                k += 2
                continue
            thin_seat(seat_mat, m_seat_x(k), y, f)
            k += 1
    slab(c, -20, 20, 11.0, 12.4, 0, m_floor(top))           # the walkway at the back
    # The front: a dirty wall with banners, a coping and a rail.
    slab(cold, -20, 20, 0.0, 0.25, 0, m_floor(0) + 0.75)
    slab(c, -20.05, 20.05, -0.03, 0.28, m_floor(0) + 0.75, m_floor(0) + 0.82)
    railing(s, (-19.9, 0.12, m_floor(0) + 0.82), (19.9, 0.12, m_floor(0) + 0.82), height=0.3, posts=21, mid=False)
    banners = []
    for k, (brand, word, field, ink) in enumerate((("VOLTERN", "TYRES", (0.015, 0.015, 0.018), (0.08, 0.6, 0.2)),
                                                    ("HALSTEAD", "BANK", (0.02, 0.18, 0.1), (0.88, 0.75, 0.42)))):
        def draw(brand=brand, word=word, field=field, ink=ink):
            f_ = material(f"mb field {brand}", field)
            i_ = material(f"mb ink {brand}", ink)
            w_ = material("mb white", (0.92, 0.92, 0.9))
            rect("field", 0, 0, 9.5, 1.6, 0, f_)
            rect("rule", 0, 0.12, 9.5, 0.2, -0.001, i_)
            text(brand, 0.9, (3.9, -0.002, 0.92), w_, depth=0, bold=0.035, italic=0.18, spacing=1.05, fit=(6.0, 0.85))
            text(word, 0.5, (8.0, -0.002, 0.92), i_, depth=0, bold=0.035, italic=0.18, fit=(2.4, 0.5))
        banners.append(picture(f"front banner {k}", design(f"main_banner_{k}", (0, 0, 9.5, 1.6), 1024, draw,
                                                           grime=0.05, dirt=0.3, seed=30 + k), 0.45))
    for k, x0 in enumerate((-19.75, -9.75, 0.25, 10.25)):
        sheet(banners[k % 2], x0, x0 + 9.5, 0.35, 1.95, -0.006)
    # Handrails down the aisles.
    for k0 in (19, 39, 59):
        x = m_seat_x(k0) + 0.25
        p0 = (x, m_row_y(0) - 0.4, m_floor(0) + 0.9)
        p1 = (x, m_row_y(top) + 0.4, m_floor(top) + 0.9)
        rod(s, p0, p1, 0.022)
        for r in range(0, MROWS, 3):
            rod(s, (x, m_row_y(r), m_floor(r)), (x, m_row_y(r), m_floor(r) + 0.9 + 0.0), 0.02)
    # Raked side walls.
    for x in (-20.1, 20.1):
        prism(c, [(0.0, 0), (12.6, 0), (12.6, m_floor(top) + 1.2), (0.0, m_floor(0) + 0.82)], x - 0.1, x + 0.1)
    # The back: cladding inside and out, three exits with frames.
    slab(clad, -20.2, 20.2, 12.4, 12.55, 0, 10.5)
    for x in (-10, 0, 10):
        slab(material("exit dark", (0.02, 0.02, 0.025), 0.9), x - 0.9, x + 0.9, 12.38, 12.4, m_floor(top), m_floor(top) + 2.3)
        slab(grey, x - 1.0, x + 1.0, 12.36, 12.4, m_floor(top) + 2.3, m_floor(top) + 2.4)
        for sx in (-1.0, 0.9):
            slab(grey, x + sx, x + sx + 0.1, 12.36, 12.4, m_floor(top), m_floor(top) + 2.3)
    slab(cold, -20.2, 20.2, 12.55, 12.62, 0, 0.6)
    # Columns, girders, purlins, the roof.
    for x in (-20, -12, -4, 4, 12, 20):
        box(grey, (0.3, 0.025, 10.45), (x, 12.65, 5.225))
        box(grey, (0.3, 0.025, 10.45), (x, 12.95, 5.225))
        box(grey, (0.02, 0.3, 10.45), (x, 12.8, 5.225))
        box(cold, (0.7, 0.7, 0.12), (x, 12.8, 0.06))
        truss_girder(grey, x, (12.95, -1.5), ((12.8, 8.6), (-1.3, 10.0)), 10.4, n=9, r=0.04)
    for y in (-1.3, 0.5, 2.3, 4.1, 5.9, 7.7, 9.5, 11.3, 12.8):
        box(grey, (40.6, 0.1, 0.16), (0, y, 10.4))
    slab(roof, -20.3, 20.3, -1.5, 13.0, 10.48, 10.54)

    def draw_fascia():
        navy = material("mf navy", (0.012, 0.02, 0.06))
        white = material("mf white", (0.92, 0.92, 0.9))
        red = material("mf red", (0.7, 0.03, 0.03))
        rect("field", -20.3, 0, 20.3, 0.8, 0, navy)
        rect("stripe", -20.3, 0, 20.3, 0.07, -0.001, red)
        text(CIRCUIT + "  ·  MAIN GRANDSTAND", 0.5, (0, -0.002, 0.42), white, depth=0, bold=0.025, spacing=1.3, fit=(17, 0.5))
        for x, name in ((-14.5, "ONDRAX ENERGY"), (14.5, "BREVIK LUBRICANTS")):
            text(name, 0.34, (x, -0.002, 0.42), white, depth=0, bold=0.02, spacing=1.2, fit=(8.5, 0.34))
    fascia = picture("main fascia", design("main_fascia", (-20.3, 0, 20.3, 0.8), 2048, draw_fascia,
                                           grime=0.04, streaks=0.3, seed=33), 0.45)
    slab(grey, -20.32, 20.32, -1.55, -1.5, 9.9, 10.7)
    sheet(fascia, -20.3, 20.3, 9.9, 10.7, -1.555)
    cyl(s, 0.1, 40.6, (0, 13.1, 10.45), n=8, axis="X")
    for x in (-19.8, 0, 19.8):
        rod(s, (x, 13.1, 10.4), (x, 13.1, 0.0), 0.06)
    # Loudspeakers and a television platform under the roof.
    for x in (-14, -6, 6, 14):
        box(black(), (0.45, 0.4, 0.65), (x, -1.0, 9.5), rx=-0.3)
        rod(grey, (x, -0.95, 9.8), (x, -0.95, 10.4), 0.025)
    slab(photo("tv platform", "tread", (1, 1, 1), 0.45, 0.8, size=256, tile=(0.5, 0.5)), -1.5, 1.5, -1.3, 0.6, 8.7, 8.8)
    railing(s, (-1.5, -1.25, 8.8), (1.5, -1.25, 8.8), height=1.0, posts=4)
    for x in (-1.4, 1.4):
        rod(grey, (x, -1.2, 8.8), (x, -1.2, 10.4), 0.04, square=True)
    box(black(), (0.5, 0.7, 0.4), (0.3, -0.7, 9.35))
    box(black(), (0.12, 0.3, 0.12), (0.3, -1.15, 9.4))
    rod(dark_steel(), (0.3, -0.7, 8.8), (0.3, -0.7, 9.15), 0.04)
    # People: about three seats in four taken, and some standing at the back.
    rng = random.Random(31)
    inset = 1 / 512

    def card(x, y, z, i, j):
        u0, u1 = i / CARD_COLS + inset, (i + 1) / CARD_COLS - inset
        v0, v1 = j / CARD_ROWS + inset, (j + 1) / CARD_ROWS - inset
        quad(people, [(x - CARD_W / 2, y, z), (x + CARD_W / 2, y, z), (x + CARD_W / 2, y, z + CARD_H),
                      (x - CARD_W / 2, y, z + CARD_H)], ((u0, v0), (u1, v0), (u1, v1), (u0, v1)), facing=(0, -1, 0))
    n = 0
    for r in range(MROWS):
        for k in range(80):
            if k in M_AISLES or rng.random() > 0.78:
                continue
            card(m_seat_x(k) + rng.uniform(-0.03, 0.03), m_row_y(r) - 0.23, m_floor(r) + 0.435 - CARD_SEAT,
                 rng.randrange(CARD_COLS), rng.randrange(3))
            n += 1
    x = -19.2
    while x < 19.5:
        if rng.random() < 0.45:
            card(x, rng.uniform(11.3, 12.0), m_floor(top), rng.randrange(CARD_COLS), 3)
            n += 1
        x += rng.uniform(0.6, 1.4)
    print(f"props main_stand: {n} people on cards")
    finish("main_stand")


if wanted("main_stand"):
    main_stand()


# ======================================================================
# The land beyond the circuit: a farm and a paddock. Each stands on the
# middle of its footprint, its front toward -y.
# ======================================================================

def window(frame_mat, glass_mat, sill_mat, x, y, z0, w, h, facing=-1, axis="Y", bars=True):
    """A framed window in a wall whose outside faces `facing` along y (or
    x when axis is "X"): dark glass set back, a frame, a cross of bars
    and a sill."""
    o = facing * 0.06
    if axis == "Y":
        X, Y = x, y
    else:
        X, Y = y, x       # along the wall, across it
    zc = z0 + h / 2
    pieces = [(glass_mat, X, Y + o * 0.2, zc, w, 0.02, h),
              (frame_mat, X, Y + o, z0 + h - 0.04, w + 0.1, 0.06, 0.08),
              (frame_mat, X, Y + o, z0 + 0.04, w + 0.1, 0.06, 0.08),
              (frame_mat, X - w / 2, Y + o, zc, 0.08, 0.06, h),
              (frame_mat, X + w / 2, Y + o, zc, 0.08, 0.06, h),
              (sill_mat, X, Y + o * 1.8, z0 - 0.05, w + 0.24, 0.16, 0.06)]
    if bars:
        pieces += [(frame_mat, X, Y + o * 0.7, zc, 0.04, 0.04, h), (frame_mat, X, Y + o * 0.7, zc, w, 0.04, 0.04)]
    for mat, cx, cy, cz, sx, sy, sz in pieces:
        if axis == "Y":
            box(mat, (sx, sy, sz), (cx, cy, cz))
        else:
            box(mat, (sy, sx, sz), (cy, cx, cz))


def gable_roof(mat, x0, x1, half, eave_z, ridge_z, over=0.4, t=0.06):
    """Two roof slopes along x, from eaves at y = +-(half + over) up to a
    ridge at y = 0."""
    slope = (ridge_z - eave_z) / half
    ye = half + over
    ze = eave_z - over * slope
    for s in (-1, 1):
        prism(mat, [(s * ye, ze), (0, ridge_z), (0, ridge_z + t), (s * ye, ze + t)], x0, x1)
    return ye, ze


def barn():
    """A farm barn, 18 by 10 m and 7.7 m to its ridge: boards weathered
    grey on a dirty concrete plinth, a rusted corrugated roof, two big
    sliding doors of green painted steel on a track, small windows,
    gutters, and round bales beside it."""
    clear(512)
    planks = photo("barn boards", "planks", (1, 1, 1), 0.85)
    roof = photo("barn roof", "rusty corrugated", (1, 1, 1), 0.6, 0.4)
    door = photo("barn doors", "green rust", (1, 1, 1), 0.55, 0.3)
    cold = old_concrete()
    trim = paint("barn trim", (0.3, 0.06, 0.04), 0.7, tile=2.0)
    s, d = steel(), dark_steel()
    slab(cold, -9.1, 9.1, -5.1, 5.1, -0.1, 0.45)
    for side in (-1, 1):
        slab(planks, -9, 9, side * 5 - 0.08, side * 5 + 0.08, 0.45, 4.5)
        prism(planks, [(-5, 4.5), (5, 4.5), (0, 7.6)], side * 9 - 0.08, side * 9 + 0.08)
        slab(planks, side * 9 - 0.08, side * 9 + 0.08, -5, 5, 0.45, 4.5)
    ye, ze = gable_roof(roof, -9.45, 9.45, 5.0, 4.5, 7.6, over=0.45)
    rod(s, (-9.45, 0, 7.7), (9.45, 0, 7.7), 0.16, n=4)            # ridge cap
    for side in (-1, 1):
        for sy in (-1, 1):                                      # barge boards
            rod(trim, (side * 9.4, sy * ye, ze - 0.05), (side * 9.4, 0, 7.6), 0.07, square=True)
        cyl(s, 0.08, 18.9, (0, side * (ye + 0.05), ze - 0.06), n=8, axis="X")      # gutters
        rod(s, (side * 8.9, side * (ye + 0.05), ze - 0.1), (side * 8.9, side * (ye + 0.05), 0.2), 0.045)
    # Sliding doors on a track, braced; a door frame.
    rod(d, (-7.5, -5.15, 4.35), (7.5, -5.15, 4.35), 0.06, square=True)
    for x0, x1 in ((-3.9, -0.05), (0.05, 3.9)):
        slab(door, x0, x1, -5.2, -5.12, 0.45, 4.2)
        for z in (0.6, 2.3, 4.05):
            slab(d, x0, x1, -5.24, -5.2, z - 0.05, z + 0.05)
        rod(d, (x0 + 0.1, -5.22, 0.6), (x1 - 0.1, -5.22, 2.3), 0.04, square=True)
        rod(d, (x0 + 0.1, -5.22, 2.3), (x1 - 0.1, -5.22, 4.05), 0.04, square=True)
        for x in (x0 + 0.4, x1 - 0.4):
            cyl(d, 0.07, 0.05, (x, -5.25, 4.3), n=10, axis="Y")
        box(s, (0.04, 0.05, 0.4), (x1 - 0.2 if x0 < 0 else x0 + 0.2, -5.26, 1.6))
    slab(trim, -4.05, 4.05, -5.14, -5.08, 4.2, 4.32)
    for x in (-4.05, 3.95):
        slab(trim, x, x + 0.1, -5.14, -5.08, 0.45, 4.3)
    # Small windows high on the walls.
    g, frame = glass(), paint("white frame", (0.85, 0.85, 0.82), 0.5, tile=1.0)
    for x in (-7, -5.5, 5.5, 7):
        window(frame, g, frame, x, -5.08, 2.6, 0.9, 0.8)
        window(frame, g, frame, x, 5.08, 2.6, 0.9, 0.8, facing=1)
    for y in (-2, 2):
        window(frame, g, frame, 9.08, y, 2.6, 0.9, 0.8, facing=1, axis="X")
    # Round bales wrapped in black film, and a pallet.
    film = paint("bale film", (0.04, 0.045, 0.05), 0.3, 0.0, tile=1.2)
    for x, y in ((10.2, -3.2), (10.2, -1.8), (10.4, -2.5)):
        cyl(film, 0.65, 1.2, (x, y, 0.65 if y != -2.5 else 1.75), n=18, axis="Y")
    finish("barn")


if wanted("barn"):
    barn()


def house():
    """A small farmhouse, 10 by 7 m and 8.8 m to its ridge: two storeys of
    weathered plaster on a brick plinth, a tiled roof, a brick chimney,
    framed windows with shutters, a door under a porch, gutters."""
    clear(512)
    plaster = photo("house plaster", "plaster", (0.93, 0.88, 0.78), 0.9, grey=(0.82, 0.06), tile=(1.4, 1.4))
    brick = photo("house brick", "brick", (1, 1, 1), 0.85, size=256)
    tiles = photo("house tiles", "roof tiles", (1, 1, 1), 0.75, tile=(1.5, 1.2))
    frame = paint("window white", (0.85, 0.85, 0.82), 0.45, tile=1.0)
    shutter = photo("shutter green", "planks", (0.35, 0.55, 0.42), 0.7, grey=(0.8, 0.12), tile=(1.0, 1.0))
    sill = concrete()
    g, s, d = glass(), steel(), dark_steel()
    slab(brick, -5.05, 5.05, -3.55, 3.55, -0.1, 0.6)
    slab(plaster, -5, 5, -3.5, 3.5, 0.6, 5.6)
    for side in (-1, 1):
        prism(plaster, [(-3.5, 5.6), (3.5, 5.6), (0, 8.6)], min(side * 5, side * 4.8), max(side * 5, side * 4.8))
    ye, ze = gable_roof(tiles, -5.35, 5.35, 3.5, 5.6, 8.6, over=0.45, t=0.12)
    rod(material("ridge tile", (0.35, 0.18, 0.12), 0.8), (-5.35, 0, 8.7), (5.35, 0, 8.7), 0.13, n=6)
    for side in (-1, 1):
        cyl(s, 0.07, 10.8, (0, side * (ye + 0.04), ze - 0.06), n=8, axis="X")
        rod(s, (side * 4.95, side * (ye + 0.04), ze - 0.1), (side * 4.95, side * (ye + 0.04), 0.1), 0.04)
        for sy in (-1, 1):
            rod(frame, (side * 5.32, sy * ye, ze - 0.02), (side * 5.32, 0, 8.6), 0.05, square=True)
    # Chimney.
    slab(brick, 2.9, 3.6, 0.6, 1.3, 7.0, 9.6)
    slab(sill, 2.85, 3.65, 0.55, 1.35, 9.6, 9.7)
    for x in (3.1, 3.4):
        cyl(material("pot", (0.45, 0.22, 0.12), 0.8), 0.08, 0.35, (x, 0.95, 9.87), n=8)
    rod(s, (3.25, 1.25, 9.7), (3.25, 1.25, 11.0), 0.015)
    rod(s, (2.8, 1.25, 10.8), (3.7, 1.25, 10.8), 0.01)
    # Windows: front, back and sides; shutters on the front.
    for z0 in (1.4, 4.0):
        for x in (-3.6, -1.3, 1.3, 3.6):
            if z0 < 2 and x == -1.3:
                continue
            window(frame, g, sill, x, -3.5, z0, 1.0, 1.25)
            for sx in (-1, 1):
                slab(shutter, x + sx * 0.55 - (0.5 if sx < 0 else 0), x + sx * 0.55 + (0.5 if sx > 0 else 0),
                     -3.58, -3.53, z0, z0 + 1.25)
            window(frame, g, sill, x, 3.5, z0, 1.0, 1.25, facing=1)
        for y in (-1.5, 1.5):
            window(frame, g, sill, 5.0, y, z0, 0.9, 1.15, facing=1, axis="X")
            window(frame, g, sill, -5.0, y, z0, 0.9, 1.15, facing=-1, axis="X")
    # The door, its frame, a porch roof on brackets and a step.
    door = photo("house door", "planks", (0.45, 0.12, 0.08), 0.7, grey=(0.8, 0.12), tile=(1.0, 1.0))
    slab(door, -1.75, -0.85, -3.56, -3.5, 0.6, 2.75)
    slab(frame, -1.85, -0.75, -3.6, -3.5, 2.75, 2.85)
    for x in (-1.85, -0.85):
        slab(frame, x, x + 0.1, -3.6, -3.5, 0.6, 2.85)
    cyl(material("door knob", (0.7, 0.55, 0.2), 0.3, 0.9), 0.035, 0.06, (-1.0, -3.6, 1.65), n=8, axis="Y")
    slab(sill, -2.1, -0.5, -4.2, -3.5, 0.0, 0.3)
    slab(sill, -2.0, -0.6, -3.9, -3.5, 0.3, 0.6)
    prism(tiles, [(-3.5, 3.15), (-4.4, 2.95), (-4.4, 3.03), (-3.5, 3.23)], -2.3, -0.3)
    for x in (-2.2, -0.4):
        rod(frame, (x, -3.5, 2.6), (x, -4.3, 2.97), 0.04, square=True)
    lamp = material("porch lamp", (1.0, 0.85, 0.6), 0.3, emit=0.0)
    box(lamp, (0.14, 0.14, 0.22), (-2.05, -3.6, 2.3))
    finish("house")


if wanted("house"):
    house()


def shed():
    """A small steel shed, 5 by 4 m, 3 m tall at the front: weathered
    corrugated sheets on a concrete pad, a roof sloping back, double
    doors of painted steel with straps and a padlock, a side window, a
    water butt."""
    clear(256)
    sheets = photo("shed sheets", "worn corrugated", (1, 1, 1), 0.55, 0.5)
    door = photo("shed doors", "green rust", (0.8, 0.85, 0.8), 0.55, 0.3)
    cold = old_concrete()
    s, d = steel(), dark_steel()
    slab(cold, -2.7, 2.7, -2.2, 2.2, -0.1, 0.12)
    slab(sheets, -2.5, 2.5, -2.0, -1.94, 0.12, 3.0)
    slab(sheets, -2.5, 2.5, 1.94, 2.0, 0.12, 2.5)
    for x in (-2.5, 2.44):
        prism(sheets, [(-2.0, 0.12), (2.0, 0.12), (2.0, 2.5), (-2.0, 3.0)], x, x + 0.06)
    prism(sheets, [(-2.35, 3.08), (2.35, 2.47), (2.35, 2.52), (-2.35, 3.13)], -2.75, 2.75)
    for x in (-2.52, 2.52):                                       # corner flashings
        for y in (-2.0, 2.0):
            slab(s, x - 0.04, x + 0.04, y - 0.04, y + 0.04, 0.12, 3.0 if y < 0 else 2.5)
    for x0, x1 in ((-1.4, -0.02), (0.02, 1.4)):
        slab(door, x0, x1, -2.04, -1.98, 0.15, 2.3)
        for z in (0.5, 1.9):
            slab(d, x0 + 0.05 if x0 < 0 else x1 - 0.7, x0 + 0.7 if x0 < 0 else x1 - 0.05, -2.06, -2.04, z, z + 0.08)
    box(d, (0.12, 0.03, 0.06), (0, -2.06, 1.2))
    box(material("padlock", (0.7, 0.55, 0.2), 0.3, 0.9), (0.05, 0.03, 0.07), (0.0, -2.08, 1.12))
    slab(d, -1.5, 1.5, -2.06, -1.96, 2.3, 2.38)
    window(paint("shed frame", (0.3, 0.32, 0.3), 0.5, tile=1.0), glass(), s, 2.5, 0.0, 1.4, 0.9, 0.6, facing=1, axis="X", bars=False)
    cyl(s, 0.06, 5.6, (0, 2.42, 2.45), n=8, axis="X")
    rod(s, (2.6, 2.42, 2.45), (2.6, 2.42, 1.0), 0.035)
    cyl(paint("butt blue", (0.05, 0.18, 0.4), 0.5, tile=1.0), 0.32, 0.95, (2.6, 2.45, 0.6), n=14)
    finish("shed")


if wanted("shed"):
    shed()


def hospitality():
    """A paddock hospitality block, 20 m wide: two storeys of steel cabins
    (four on four), a deck in front under an awning, an upper walkway with
    a rail and a stair, the host's name along the top, flags."""
    clear(512)
    clad = photo("cabin cladding", "cladding", (0.88, 0.89, 0.9), 0.5, 0.2, grey=(0.8, 0.08), rot=True)
    frame = paint("cabin frame", (0.2, 0.22, 0.25), 0.45, 0.4, tile=1.5)
    deck = photo("cabin deck", "deck", (0.9, 0.9, 0.9), 0.75)
    tread = photo("cabin tread", "tread", (1, 1, 1), 0.45, 0.8, size=256, tile=(0.5, 0.5))
    canvas = paint("awning", (0.02, 0.18, 0.1), 0.7, tile=2.0)
    g, s, d, cold = glass(), steel(), dark_steel(), old_concrete()

    def draw_sign():
        green = material("hs green", (0.02, 0.18, 0.1))
        gold = material("hs gold", (0.88, 0.75, 0.42))
        white = material("hs white", (0.92, 0.92, 0.9))
        rect("field", -10, 0, 10, 0.9, 0, green)
        rect("rule", -10, 0.08, 10, 0.12, -0.001, gold)
        ring("roundel", (-8.6, 0.48), 0.33, 0.28, -0.001, gold)
        text("H", 0.36, (-8.6, -0.002, 0.48), gold, depth=0, bold=0.02)
        text("HALSTEAD  HOSPITALITY", 0.5, (0.6, -0.002, 0.5), white, depth=0, bold=0.02, spacing=1.25, fit=(15, 0.5))
    sign = picture("hospitality sign", design("hospitality_sign", (-10, 0, 10, 0.9), 1536, draw_sign,
                                               grime=0.04, streaks=0.25, seed=40), 0.4)
    y0, y1 = -0.5, 2.5            # the cabins' front and back
    slab(cold, -10.2, 10.2, y0 - 0.1, y1 + 0.1, -0.1, 0.3)
    for floor_z in (0.3, 3.1):
        for i in range(4):
            x0 = -10 + i * 5
            slab(clad, x0 + 0.05, x0 + 4.95, y0 + 0.04, y1, floor_z + 0.1, floor_z + 2.7)
            # Corner posts and rails of each cabin's frame.
            for x in (x0 + 0.08, x0 + 4.92):
                for y in (y0 + 0.08, y1 - 0.08):
                    slab(frame, x - 0.08, x + 0.08, y - 0.08, y + 0.08, floor_z, floor_z + 2.8)
            for z in (floor_z + 0.05, floor_z + 2.75):
                slab(frame, x0, x0 + 5, y0, y0 + 0.16, z - 0.05, z + 0.05)
                slab(frame, x0, x0 + 5, y1 - 0.16, y1, z - 0.05, z + 0.05)
            window(frame, g, frame, x0 + 1.6, y0 + 0.04, floor_z + 0.9, 2.2, 1.4)
            slab(d, x0 + 3.4, x0 + 4.3, y0 - 0.02, y0 + 0.04, floor_z + 0.1, floor_z + 2.2)
            box(s, (0.03, 0.04, 0.3), (x0 + 3.55, y0 - 0.04, floor_z + 1.1))
    for x in (-10.0, 10.0):
        slab(clad, x - 0.04, x + 0.04, y0, y1, 0.4, 5.8)
    # The deck and the awning over it, on posts.
    slab(deck, -10.2, 10.2, -3.5, y0, 0.0, 0.3)
    for x in (-10.0, -5.0, 0.0, 5.0, 10.0):
        rod(s, (x, -3.4, 0.3), (x, -3.4, 2.9), 0.05, n=8)
    prism(canvas, [(-3.6, 2.85), (y0, 3.05), (y0, 3.1), (-3.6, 2.9)], -10.2, 10.2)
    slab(canvas, -10.2, 10.2, -3.62, -3.58, 2.55, 2.9)
    # The upper walkway, its rail and a stair down at the right.
    slab(tread, -10.2, 10.2, y0 - 1.2, y0, 3.0, 3.1)
    for x in (-10.1, -5, 0, 5, 10.1):
        rod(d, (x, y0 - 1.1, 3.0), (x, y0, 2.6), 0.04, square=True)
    railing(s, (-10.1, y0 - 1.15, 3.1), (10.1, y0 - 1.15, 3.1), height=1.05, posts=11)
    stairs(tread, s, 10.25, 11.25, y1, 0.3, y0 - 0.1, 3.1)
    # The name along the top, and flags.
    slab(frame, -10.1, 10.1, y0 - 0.12, y0 - 0.02, 5.9, 6.9)
    sheet(sign, -10, 10, 5.95, 6.85, y0 - 0.125)
    slab(clad, -10.05, 10.05, y0, y1, 5.9, 6.0)
    for k, (x, colour) in enumerate(((-6.5, (0.02, 0.18, 0.1)), (6.5, (0.88, 0.75, 0.42)))):
        rod(white(), (x, y0 - 0.3, 6.9), (x, y0 - 0.3, 9.4), 0.03)
        sheet(material(f"hflag {k}", colour, 0.8), x + 0.03, x + 1.23, 8.5, 9.3, y0 - 0.3, nu=5, nv=1,
              bend=lambda u, v, k=k: 0.1 * math.sin(u * 5 + k) * u)
    # Tables and parasols on the deck.
    for x in (-7.5, -2.5, 2.5, 7.5):
        cyl(paint("table white", (0.85, 0.85, 0.83), 0.5, tile=1.0), 0.45, 0.04, (x, -2.0, 1.05), n=14)
        rod(d, (x, -2.0, 0.3), (x, -2.0, 1.05), 0.03)
        rod(s, (x, -2.0, 1.05), (x, -2.0, 2.6), 0.02)
        cyl(canvas, 1.1, 0.4, (x, -2.0, 2.45), n=8, r2=0.05, smooth=False)
    finish("hospitality")


if wanted("hospitality"):
    hospitality()
