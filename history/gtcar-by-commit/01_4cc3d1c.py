# An invented GT3-class race car, built from nothing by script in Blender:
#
#   Blender --background --python games/racing/tools/gtcar.py -- <out-dir> \
#       [--check <pictures-dir>] [--grey] [--views a,b,...] [--sky <file.hdr>]
#
# Writes <out-dir>/gtcar.glb (the car, red livery in its paint),
# livery_red.jpg (car 7), livery_blue.jpg (car 12), gtcar_shadow.glb (a
# light hull for shadows). `--check` renders the car to look at.
#
# Space: Blender's (z up, nose toward -y, the car's left at +x), which the
# glTF exporter turns into the game's (+y up, nose toward +z). The origin
# is on the ground under the car; wheel nodes WheelFrontL/R, WheelRearL/R
# sit at the Car Concept's wheel centres.
#
# How: the body is a control cage lofted from cross-sections (14 points a
# side, one section per station along the car, the wheel arches part of the
# grid) under a subdivision surface. Openings are cage cells pushed in.
# Everything else (aero, wheels, lamps, cabin) is built from small
# functions below. The paint's coordinates are laid by projection (sides,
# top, nose, tail, each to its own rectangle of one picture), so the livery
# is painted in numpy in the car's own metres.
#
# All brands are invented (the design's line X1).

import math
import os
import sys
import tempfile
import time

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = ARGS[0] if ARGS and not ARGS[0].startswith("--") else None


def opt(name, default=None):
    return ARGS[ARGS.index(name) + 1] if name in ARGS else default


CHECK = opt("--check")
GREY = "--grey" in ARGS
VIEWS = opt("--views")
SKY = opt("--sky")
T0 = time.time()


def log(*a):
    print(f"gtcar [{time.time() - T0:5.1f}s]", *a, flush=True)


cos, sin, pi, rad = math.cos, math.sin, math.pi, math.radians

# ---------------------------------------------------------------------------
# The contract with the game.

WZ = 0.3838                                   # wheel centre height = tyre radius
WHEELS = {"WheelFrontL": (0.976, -1.485), "WheelFrontR": (-0.976, -1.485),
          "WheelRearL": (0.982, 1.314), "WheelRearR": (-0.982, 1.314)}
TYRE_R = 0.3838
TYRE_W = {"F": 0.300, "R": 0.325}
TYRE_IN = {"F": 0.043, "R": 0.050}            # the tyre's middle sits this far inboard of its node

FA = dict(y=-1.485, R=0.452, xin=0.57)        # front arch: centre, radius, the well's inner wall
RA = dict(y=1.314, R=0.455, xin=0.66)
THETAS = (12, 30, 50, 70, 90, 110, 130, 150, 168)


# ---------------------------------------------------------------------------
# Small tools.

def curve(keys, soft=0.10):
    """A smooth function through (roughly) the keys: straight lines between
    them, rounded over `soft` metres."""
    keys = sorted(keys)
    xs = np.array([k[0] for k in keys])
    vs = np.array([k[1] for k in keys])
    grid = np.linspace(xs[0] - 1.0, xs[-1] + 1.0, 4001)
    lin = np.interp(grid, xs, vs)
    n = max(3, int(soft / (grid[1] - grid[0])) | 1)
    ker = np.hanning(n + 2)[1:-1]
    ker /= ker.sum()
    sm = np.convolve(np.pad(lin, (n, n), mode="edge"), ker, mode="same")[n:-n]
    return lambda y: float(np.interp(y, grid, sm))


def lerp(a, b, t):
    return a + (b - a) * t


def sstep(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


MATS = {}


def material(name, colour=(0.5, 0.5, 0.5), rough=0.5, metal=0.0, emit=None, alpha=None, coat=0.0,
             image=None, cutout=False, two_sided=False, strength=1.0):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*colour, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.05
    if emit is not None:
        b.inputs["Emission Color"].default_value = (*emit, 1.0)
        b.inputs["Emission Strength"].default_value = strength
    if alpha is not None:
        b.inputs["Alpha"].default_value = alpha
        m.surface_render_method = "BLENDED"
    if image is not None:
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = image
        m.node_tree.links.new(t.outputs["Color"], b.inputs["Base Color"])
        if cutout:
            m.node_tree.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
            m.surface_render_method = "DITHERED"
            m.alpha_threshold = 0.5
            m.blend_method = "CLIP"
    m.use_backface_culling = not two_sided
    MATS[name] = m
    return m


OBJECTS = []      # everything that is the car


def new_object(name, bm, mats, parent=None, smooth=True, loc=(0, 0, 0), rot=(0, 0, 0), keep=False):
    """A mesh object from a bmesh; `mats` the materials its faces index."""
    if not keep:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler = loc, rot
    if parent is not None:
        o.parent = parent
    OBJECTS.append(o)
    return o


def link_copy(name, mesh, parent, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler, o.parent = loc, rot, parent
    OBJECTS.append(o)
    return o


def sharp(o, angle=35):
    """Smooth shading that keeps edges sharper than `angle` hard."""
    me = o.data
    bm = bmesh.new()
    bm.from_mesh(me)
    lim = rad(angle)
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > lim:
            e.smooth = False
    bm.to_mesh(me)
    bm.free()
    return o


def lathe(bm, prof, n=48, mat=0, start=0.0, sweep=2 * pi, uv=None, cap=False):
    """Turns a profile of (along the axle, radius) about the x axis. A
    profile running toward -x faces outward. `uv` gives (v per profile
    point, u repeats) for coordinates round the ring."""
    full = abs(sweep - 2 * pi) < 1e-6
    rings = []
    steps = n if full else n + 1
    for k in range(steps):
        ang = start + sweep * k / n
        rings.append([bm.verts.new((a, r * cos(ang), r * sin(ang))) for a, r in prof])
    layer = bm.loops.layers.uv.verify() if uv else None
    for k in range(n):
        A, B = rings[k], rings[(k + 1) % steps]
        for j in range(len(prof) - 1):
            if prof[j][1] < 1e-6 and prof[j + 1][1] < 1e-6:
                continue
            f = bm.faces.new((A[j], A[j + 1], B[j + 1], B[j]))
            f.material_index = mat
            if uv:
                vs, rep = uv
                us = (k / n * rep, (k + 1) / n * rep)
                for loop, (u, v) in zip(f.loops, ((us[0], vs[j]), (us[0], vs[j + 1]),
                                                  (us[1], vs[j + 1]), (us[1], vs[j]))):
                    loop[layer].uv = (u, v)
    if cap and not full:
        for ring, flip in ((rings[0], False), (rings[-1], True)):
            vs = ring[:-1] if (ring[0].co - ring[-1].co).length < 1e-6 else ring
            f = bm.faces.new(vs if flip else vs[::-1])
            f.material_index = mat
    bmesh.ops.remove_doubles(bm, verts=[v for r in rings for v in r], dist=1e-6)


def prism(bm, a, b, mat=0, caps=True):
    """A tube between two polygons of the same count."""
    A = [bm.verts.new(p) for p in a]
    B = [bm.verts.new(p) for p in b]
    n = len(A)
    for k in range(n):
        f = bm.faces.new((A[k], A[(k + 1) % n], B[(k + 1) % n], B[k]))
        f.material_index = mat
    if caps:
        bm.faces.new(A[::-1]).material_index = mat
        bm.faces.new(B).material_index = mat
    return A, B


def box(bm, lo, hi, mat=0, matrix=None):
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    a = [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]
    b = [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)]
    if matrix is not None:
        a = [matrix @ Vector(p) for p in a]
        b = [matrix @ Vector(p) for p in b]
    return prism(bm, a, b, mat)


def tube(bm, pts, r, n=8, mat=0):
    """A round tube along a polyline."""
    pts = [Vector(p) for p in pts]
    rings = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        u = d.cross(Vector((0, 0, 1)))
        if u.length < 1e-3:
            u = d.cross(Vector((1, 0, 0)))
        u.normalize()
        w = d.cross(u)
        rings.append([bm.verts.new(p + (u * cos(2 * pi * k / n) + w * sin(2 * pi * k / n)) * r) for k in range(n)])
    for A, B in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((A[k], A[(k + 1) % n], B[(k + 1) % n], B[k])).material_index = mat
    bm.faces.new(rings[0][::-1]).material_index = mat
    bm.faces.new(rings[-1]).material_index = mat


def plate(bm, outline, x0, x1, mat=0):
    """A flat plate from an outline in (y, z), between two x."""
    a = [(x0, y, z) for y, z in outline]
    b = [(x1, y, z) for y, z in outline]
    return prism(bm, a, b, mat)


# ---------------------------------------------------------------------------
# The body: curves along the car, then a section at each station.

W = curve([(-2.38, 0.90), (-2.2, 1.00), (-1.94, 1.075), (-1.485, 1.10), (-1.03, 1.085), (-0.97, 0.99),
           (-0.6, 0.975), (0.0, 0.965), (0.60, 0.985), (0.80, 1.085), (1.314, 1.105), (1.77, 1.085),
           (2.0, 1.04), (2.22, 1.0)], 0.05)
ZS = curve([(-2.38, 0.50), (-2.2, 0.62), (-1.94, 0.775), (-1.485, 0.878), (-1.03, 0.865), (-0.6, 0.85),
            (0.2, 0.86), (0.85, 0.945), (1.314, 0.985), (1.77, 0.975), (2.22, 0.955)], 0.25)
ZV = curve([(-2.38, 0.47), (-2.2, 0.55), (-1.9, 0.64), (-1.5, 0.735), (-0.92, 0.835), (-0.36, 0.86),
            (0.3, 0.87), (0.85, 0.885), (1.3, 0.895), (1.8, 0.905), (2.22, 0.915)], 0.2)
XV = curve([(-2.38, 0.60), (-1.9, 0.70), (-1.5, 0.73), (-0.92, 0.80), (-0.36, 0.85), (0.3, 0.84),
            (0.85, 0.76), (1.3, 0.72), (1.8, 0.70), (2.22, 0.69)], 0.25)
ZCF = curve([(-2.38, 0.49), (-2.2, 0.57), (-1.9, 0.66), (-1.5, 0.755), (-1.25, 0.82), (-1.0, 0.88)], 0.2)
ZCR = curve([(-0.60, 1.14), (-0.44, 1.178), (-0.1, 1.20), (0.3, 1.19), (0.9, 1.105), (1.5, 1.01),
             (1.95, 0.96), (2.22, 0.95)], 0.3)
XR = curve([(-0.36, 0.60), (0.3, 0.585), (0.9, 0.53), (1.5, 0.48), (2.22, 0.46)], 0.3)
ZF = curve([(-2.38, 0.17), (-2.05, 0.17), (-1.95, 0.075), (1.62, 0.075), (2.22, 0.33)], 0.08)

Y_COWL, Y_HEAD = -0.92, -0.36
Y_NOSE, Y_TAIL = -2.38, 2.22
BONNET_T = (0.985, 0.965, 0.94, 0.875, 0.475, 0.0)
HEAD_DY = (0.0, 0.015, 0.03, 0.0, -0.06, -0.08)


def stations():
    s = [(-2.38, None, 0), (-2.29, None, 0), (-2.14, None, 0), (FA["y"] - FA["R"], None, 0)]
    s += [(FA["y"] - FA["R"] * cos(rad(t)), FA, t) for t in THETAS]
    s += [(FA["y"] + FA["R"], None, 0), (Y_COWL, None, 0), (-0.64, None, 0), (Y_HEAD, None, 0), (-0.05, None, 0),
          (0.20, None, 0), (0.32, None, 0), (0.58, None, 0), (RA["y"] - RA["R"], None, 0)]
    s += [(RA["y"] - RA["R"] * cos(rad(t)), RA, t) for t in THETAS]
    s += [(RA["y"] + RA["R"], None, 0), (1.96, None, 0), (2.12, None, 0), (2.22, None, 0)]
    return s


def cabin_rows(y, fade):
    zc, xv, zv, xr = ZCR(y), XV(y), ZV(y), XR(y)
    p8 = (xv - 0.02, zv + 0.004)
    p10 = (xr, max(zc - 0.062, zv + 0.012))
    p9 = ((p8[0] + p10[0]) / 2 + 0.022, (p8[1] + p10[1]) / 2 + 0.012)
    p11 = (xr - 0.07, max(zc - 0.034, zv + 0.02))
    p12 = (0.48 * xr, max(zc - 0.008, zv + 0.03))
    p13 = (0.0, max(zc, zv + 0.035))
    return [(p[0], y + d * fade, p[1]) for p, d in zip((p8, p9, p10, p11, p12, p13), HEAD_DY)]


def bonnet_rows(y):
    yc = Y_NOSE + (y - Y_NOSE) * ((-1.25 - Y_NOSE) / (Y_COWL - Y_NOSE))
    xv, zv = XV(y), ZV(y)
    out = []
    for t in BONNET_T:
        yy = lerp(yc, y, t ** 1.2)
        zc = ZCF(yy)
        out.append((xv * t, yy, zc - (zc - zv) * t ** 2.5))
    return out


def section(y, arch, theta):
    """The 14 points of half a section, from the floor's middle up and over
    to the roof's middle."""
    w, zs, zf, xv, zv = W(y), ZS(y), ZF(y), XV(y), ZV(y)
    low = [(0.0, y, zf), (w - 0.14, y, zf), (w - 0.035, y, zf + 0.03), (w - 0.004, y, zf + (zs - zf) * 0.2),
           (w, y, zf + (zs - zf) * 0.385), (w - 0.006, y, zs - (zs - zf) * 0.17), (lerp(xv, w, 0.55), y, zs),
           (xv, y, zv)]
    if arch:
        zl = WZ + arch["R"] * sin(rad(theta))
        xin = arch["xin"]
        low[1] = (xin, y, zf)
        low[2] = (xin, y, WZ + (arch["R"] + 0.03) * sin(rad(theta)))
        low[3] = (w - 0.07, y, zl + 0.02)
        low[4] = (w, y, zl)
        low[5] = (w - 0.002, y, lerp(zl, zs, 0.55))
    if y < Y_COWL - 1e-6:
        top = bonnet_rows(y)
    elif y <= Y_HEAD + 1e-6:
        a, b = bonnet_rows(Y_COWL), cabin_rows(Y_HEAD, 1.0)
        t = (y - Y_COWL) / (Y_HEAD - Y_COWL)
        top = [tuple(lerp(p, q, t) for p, q in zip(pa, pb)) for pa, pb in zip(a, b)]
        top = [(x, yy, z + 0.018 * sin(pi * t)) for x, yy, z in top]
    else:
        top = cabin_rows(y, 1.0 - sstep((y - Y_HEAD) / 0.3))
    return low + top


def round_ends(p):
    """The nose and tail rounded in plan: corners pulled back."""
    x, y, z = p
    if y < -1.9:
        y += 0.34 * (abs(x) / 0.95) ** 2.4 * sstep((-1.9 - y) / 0.45)
    if y > 1.9:
        y -= 0.12 * (abs(x) / 1.0) ** 2.4 * sstep((y - 1.9) / 0.3)
    return (x, y, z)


PAINT, GLASS, DARK, CARBON, MESH, LOUVRE = range(6)


def body_cage():
    S = stations()
    ys = [s[0] for s in S]
    idx = lambda y: min(range(len(ys)), key=lambda i: abs(ys[i] - y))
    bm = bmesh.new()
    crease = bm.edges.layers.float.new("crease_edge")
    grid = []
    for (y, arch, th) in S:
        grid.append([bm.verts.new(round_ends(p)) for p in section(y, arch, th)])
    n, m = len(grid), 14
    cell = {}
    for i in range(n - 1):
        for j in range(m - 1):
            cell[i, j] = bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    # The nose and tail faces: rows paired across.
    caps = {"nose": [], "tail": []}
    for which, i in (("nose", 0), ("tail", n - 1)):
        g = grid[i]
        for j in range(6):
            vs = (g[j], g[j + 1], g[12 - j], g[13 - j])
            caps[which].append(bm.faces.new(vs))

    def edge(a, b):
        return bm.edges.get((a, b))

    i_fa0, i_fa1 = idx(FA["y"] - FA["R"]), idx(FA["y"] + FA["R"])
    i_ra0, i_ra1 = idx(RA["y"] - RA["R"]), idx(RA["y"] + RA["R"])
    i_cowl, i_head, i_bp0, i_bp1 = idx(Y_COWL), idx(Y_HEAD), idx(0.20), idx(0.32)
    i_deck = idx(1.96)
    for j in range(m - 1):
        for i in range(n - 1):
            cell[i, j].material_index = CARBON if j == 0 else PAINT
    for a0, a1 in ((i_fa0, i_fa1), (i_ra0, i_ra1)):
        for i in range(a0, a1):
            for j in (1, 2, 3):
                cell[i, j].material_index = DARK
            edge(grid[i][4], grid[i + 1][4])[crease] = 1.0
        for i in (a0, a1):
            for j in (1, 2, 3):
                edge(grid[i][j], grid[i][j + 1])[crease] = 1.0
    for i in range(i_cowl, i_head):
        for j in (11, 12):
            cell[i, j].material_index = GLASS
    for i in range(i_cowl, i_bp0):
        for j in (8, 9):
            cell[i, j].material_index = GLASS
    for i in range(i_bp1, i_deck):
        for j in (11, 12):
            cell[i, j].material_index = LOUVRE
    # The belt under the glass and the screen's edges a little crisp.
    for i in range(i_cowl, i_bp0):
        edge(grid[i][8], grid[i + 1][8])[crease] = 0.6
    for j in range(10, 13):
        edge(grid[i_head][j], grid[i_head][j + 1])[crease] = 0.3
    info = dict(grid=grid, cell=cell, caps=caps, idx=idx, crease=crease, n=n)
    return bm, info


def build_body(mats):
    bm, info = body_cage()
    cut_openings(bm, info)
    bmesh.ops.mirror(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], axis="X", merge_dist=1e-5)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    cage = bpy.data.meshes.new("cage")
    bm.to_mesh(cage)
    bm.free()
    o = bpy.data.objects.new("cage", cage)
    bpy.context.scene.collection.objects.link(o)
    mod = o.modifiers.new("sub", "SUBSURF")
    mod.levels = mod.render_levels = 2
    mod.uv_smooth = "PRESERVE_BOUNDARIES"
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bpy.data.objects.remove(o)
    me.name = "Body"
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    body = bpy.data.objects.new("Body", me)
    bpy.context.scene.collection.objects.link(body)
    OBJECTS.append(body)
    return body


def cut_openings(bm, info):
    pass


# ---------------------------------------------------------------------------
# Wheels.

def wheel_meshes(kind):
    """Tyre, rim and disc for a front ("F") or rear ("R") wheel, built about
    the tyre's middle, the outer face toward +x."""
    w = TYRE_W[kind]
    h = w / 2
    R = TYRE_R
    out = {}
    # Tyre: bead, sidewall, shoulder, tread and back.
    side = [(h - 0.034, 0.232), (h - 0.012, 0.246), (h + 0.004, 0.275), (h + 0.008, 0.305), (h + 0.002, 0.338),
            (h - 0.012, 0.362), (h - 0.034, 0.3765), (h - 0.065, 0.3822)]
    prof = side + [(0.0, R)] + [(-a, r) for a, r in side[::-1]]
    vs = [0.0, 0.10, 0.36, 0.62, 0.86, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 0.86, 0.62, 0.36, 0.10, 0.0]
    bm = bmesh.new()
    lathe(bm, prof, 56, uv=(vs, 2))
    for f in bm.faces:
        c = f.calc_center_median()
        r = math.hypot(c.y, c.z)
        f.material_index = 0 if r > 0.366 else (1 if c.x > 0 else 0)
    out["Tyre"] = (bm, ("Rubber", "Tyrewall"))
    # Rim: the barrel seen from outside, the lip, spokes dished in to the hub.
    hr = h - 0.028
    bm = bmesh.new()
    lathe(bm, [(-hr, 0.25), (-hr, 0.218), (hr - 0.03, 0.218), (hr - 0.006, 0.226), (hr + 0.002, 0.240),
               (hr - 0.004, 0.2505), (hr - 0.02, 0.2505)], 40)
    a_rim, a_hub = hr - 0.022, hr - 0.105
    r0, r1, rs = 0.058, 0.224, 0.118

    def a_of(r):
        return a_hub + (a_rim - a_hub) * ((r - r0) / (r1 - r0)) ** 1.5

    def ring(r, phi, half, deep):
        er = Vector((0, cos(phi), sin(phi)))
        et = Vector((0, -sin(phi), cos(phi)))
        c = Vector((a_of(r), 0, 0)) + er * r
        return [c + et * half, c - et * half, c - et * half * 0.7 - Vector((deep, 0, 0)),
                c + et * half * 0.7 - Vector((deep, 0, 0))]

    for k in range(10):
        phi = 2 * pi * k / 10
        segs = [ring(r, phi, lerp(0.021, 0.015, t), 0.03) for t, r in ((0, r0), (0.5, (r0 + rs) / 2), (1, rs))]
        for a, b in zip(segs, segs[1:]):
            prism(bm, a, b, caps=False)
        for sgn in (-1, 1):
            arm = []
            for t in (0.0, 0.35, 0.7, 1.0):
                r = lerp(rs, r1, t)
                arm.append(ring(r, phi + sgn * rad(11.5) * t ** 0.8 + sgn * 0.012 / r * (1 - t) * 0, lerp(0.011, 0.009, t), 0.026))
            for a, b in zip(arm, arm[1:]):
                prism(bm, a, b, caps=False)
    # Hub and the centre-lock nut.
    lathe(bm, [(a_hub + 0.012, 0.0), (a_hub + 0.012, 0.045), (a_hub + 0.002, 0.066), (a_hub - 0.03, 0.068)][::-1][::-1], 24)
    out["Rim"] = (bm, ("Wheel",))
    bm = bmesh.new()
    lathe(bm, [(a_hub + 0.055, 0.0), (a_hub + 0.055, 0.026), (a_hub + 0.012, 0.030)][::1], 6)
    lathe(bm, [(a_hub + 0.062, 0.0), (a_hub + 0.062, 0.014), (a_hub + 0.055, 0.016)], 12)
    out["Nut"] = (bm, ("Nut",))
    # Disc with a bell.
    ad = a_hub - 0.055
    bm = bmesh.new()
    lathe(bm, [(ad + 0.016, 0.112), (ad + 0.016, 0.196), (ad - 0.016, 0.196), (ad - 0.016, 0.112)], 40)
    for f in bm.faces:
        f.material_index = 0
    lathe(bm, [(a_hub - 0.03, 0.0), (a_hub - 0.03, 0.07), (ad + 0.03, 0.085), (ad + 0.03, 0.118), (ad + 0.016, 0.118)], 24, mat=1)
    out["Disc"] = (bm, ("Disc", "Bell"))
    # The caliper, for a wheel with it behind the axle and one with it ahead.
    for name, mid in (("PadBehind", rad(15)), ("PadAhead", rad(165))):
        bm = bmesh.new()
        lathe(bm, [(ad + 0.05, 0.13), (ad + 0.05, 0.205), (ad + 0.035, 0.214), (ad - 0.035, 0.214), (ad - 0.05, 0.205),
                   (ad - 0.05, 0.13), (ad + 0.05, 0.13)], 8, start=mid - rad(33), sweep=rad(66), cap=True)
        out[name] = (bm, ("Caliper",))
    out["a_hub"] = a_hub
    return out


def build_wheels(M):
    made = {}
    for kind in ("F", "R"):
        parts = wheel_meshes(kind)
        made[kind] = {}
        for part, v in parts.items():
            if part == "a_hub":
                continue
            bm, names = v
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
            me = bpy.data.meshes.new(f"Wheel{kind}{part}")
            bm.to_mesh(me)
            bm.free()
            for nm in names:
                me.materials.append(M[nm])
            me.polygons.foreach_set("use_smooth", [part in ("Tyre", "Disc")] * len(me.polygons))
            made[kind][part] = me
    for name, (x, y) in WHEELS.items():
        kind = "F" if "Front" in name else "R"
        left = x > 0
        node = bpy.data.objects.new(name, None)
        node.empty_display_size = 0.2
        node.location = (x, y, WZ)
        bpy.context.scene.collection.objects.link(node)
        OBJECTS.append(node)
        rot = (0, 0, 0) if left else (0, 0, pi)
        off = (-TYRE_IN[kind] if left else TYRE_IN[kind], 0, 0)
        for part in ("Tyre", "Rim", "Nut", "Disc"):
            o = link_copy(f"{name}{part}", made[kind][part], node, off, rot)
            if part in ("Rim", "Nut"):
                sharp(o, 40) if o.data.users == 1 else None
        # Front calipers behind the axle, rear ones ahead of it; the right
        # wheels are the left ones turned half round.
        behind = (kind == "F")
        pad = "PadBehind" if behind == left else "PadAhead"
        link_copy(f"{name}BrakePad", made[kind][pad], node, off, rot)
    for kind in made:
        for part in ("Rim", "Nut", "PadBehind", "PadAhead"):
            me = made[kind][part]
            me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
            bm = bmesh.new()
            bm.from_mesh(me)
            for e in bm.edges:
                if len(e.link_faces) == 2 and e.calc_face_angle(0) > rad(32):
                    e.smooth = False
            bm.to_mesh(me)
            bm.free()


# ---------------------------------------------------------------------------
# Materials.

def make_materials():
    M = {}
    M["Paint"] = material("Paint", (0.62, 0.03, 0.03), 0.28, 0.0, coat=1.0)
    M["Glass"] = material("Glass", (0.03, 0.04, 0.05), 0.04, 0.0, alpha=0.38)
    M["Dark"] = material("Underbody", (0.012, 0.012, 0.013), 0.85)
    M["Carbon"] = material("Carbon", (0.03, 0.03, 0.034), 0.34, 0.1)
    M["Mesh"] = material("Mesh", (0.02, 0.02, 0.02), 0.6, 0.3)
    M["Louvre"] = material("Louvre", (0.02, 0.02, 0.022), 0.45)
    M["Rubber"] = material("Rubber", (0.022, 0.022, 0.024), 0.82)
    M["Tyrewall"] = material("Tyrewall", (0.03, 0.03, 0.032), 0.7)
    M["Wheel"] = material("Wheel", (0.09, 0.09, 0.10), 0.36, 0.9)
    M["Nut"] = material("WheelNut", (0.75, 0.08, 0.05), 0.35, 0.8)
    M["Disc"] = material("Disc", (0.32, 0.31, 0.30), 0.42, 0.9)
    M["Bell"] = material("DiscBell", (0.05, 0.05, 0.055), 0.5, 0.7)
    M["Caliper"] = material("Caliper", (0.85, 0.55, 0.03), 0.4, 0.2)
    return M


# ---------------------------------------------------------------------------
# Pictures to look at.

VIEW = {
    "side": ((9.5, -0.1, 0.85), (0, -0.1, 0.55), 90),
    "front34": ((2.7, -5.4, 0.6), (0.0, -0.5, 0.5), 45),
    "rear34": ((3.4, 5.2, 1.25), (0.0, 0.6, 0.5), 45),
    "chase": ((0.0, 7.0, 2.2), (0.0, -1.0, 0.75), "fov50"),
    "rearclose": ((1.1, 4.7, 0.8), (0.1, 2.0, 0.55), 50),
    "wheel": ((2.9, -2.1, 0.5), (1.0, -1.485, 0.39), 85),
    "cabin": ((2.5, -1.0, 1.25), (0.0, -0.35, 0.85), 70),
    "top": ((0.0, 0.0, 10.5), (0.0, 0.0, 0.0), 80),
    "front": ((0.0, -8.0, 0.7), (0.0, 0.0, 0.55), 85),
    "rear": ((0.0, 8.0, 0.8), (0.0, 0.0, 0.6), 85),
}
SKY_GUESSES = ["target/download/evening_road_01_puresky_4k.hdr",
               "../../../../../games/racing/target/download/evening_road_01_puresky_4k.hdr"]


def find_sky():
    if SKY and os.path.exists(SKY):
        return SKY
    here = os.path.dirname(os.path.abspath(__file__))
    racing = os.path.dirname(here)
    cands = [os.path.join(racing, "target/download/evening_road_01_puresky_4k.hdr"),
             os.path.join(racing, "../../../../../games/racing/target/download/evening_road_01_puresky_4k.hdr"),
             os.path.expanduser("~/mixar-src/tachyon/games/racing/target/download/evening_road_01_puresky_4k.hdr")]
    for c in cands:
        if os.path.exists(c):
            return os.path.normpath(c)
    return None


def stage(sun_from=(0.75, 0.55)):
    """Ground, the game's photographed sky turned so its sun stands toward
    `sun_from` (x, y), a camera."""
    scene = bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, 0))
    g = bpy.context.object
    g.name = "ground"
    g.data.materials.append(material("asphalt", (0.085, 0.085, 0.09), 0.72))
    world = bpy.data.worlds.new("sky")
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes["Background"]
    sky = find_sky()
    want = math.atan2(sun_from[1], sun_from[0])
    if sky:
        img = bpy.data.images.load(sky)
        w, h = img.size
        px = np.empty(w * h * 4, np.float32)
        img.pixels.foreach_get(px)
        lum = px.reshape(h, w, 4)[:, :, :3].sum(axis=2)
        iy, ix = np.unravel_index(np.argmax(lum), lum.shape)
        del px, lum
        # Blender's equirect: u = 0.5 looks along -y... the sun's azimuth as it stands, then turn.
        az = (ix / w - 0.5) * 2 * pi          # measured from -y toward... found by test: direction (-sin, -cos)
        el = (iy / h - 0.5) * pi
        have = math.atan2(-cos(az), -sin(az))
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = img
        mp = nt.nodes.new("ShaderNodeMapping")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp.vector_type = "POINT"
        mp.inputs["Rotation"].default_value = (0, 0, -(want - have))
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
        nt.links.new(env.outputs["Color"], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = 1.0
        log(f"sky {sky}: sun at azimuth {math.degrees(have):.0f}, elevation {math.degrees(el):.0f} degrees")
        sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
        sun.data.energy = 3.0
        sun.data.color = (1.0, 0.86, 0.68)
        sun.data.angle = rad(3)
        d = Vector((cos(want) * cos(el), sin(want) * cos(el), sin(el)))
        sun.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        scene.collection.objects.link(sun)
    else:
        log("no sky picture found; a plain sky")
        bg.inputs["Color"].default_value = (0.5, 0.6, 0.8, 1)
    scene.world = world
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.clip_start, cam.data.clip_end = 0.1, 800
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.engine = "BLENDER_EEVEE"
    try:
        scene.eevee.taa_render_samples = 32
        scene.eevee.use_raytracing = True
        scene.eevee.ray_tracing_options.resolution_scale = "1"
    except Exception as e:
        log("eevee option", e)
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 90
    return cam


def shoot(cam, where, names, suffix=""):
    scene = bpy.context.scene
    os.makedirs(where, exist_ok=True)
    for name in names:
        eye, at, lens = VIEW[name]
        cam.location = eye
        d = Vector(at) - Vector(eye)
        cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler() if name != "top" else (0, 0, rad(90))
        if lens == "fov50":
            cam.data.sensor_fit = "VERTICAL"
            cam.data.angle_y = rad(50)
        else:
            cam.data.sensor_fit = "AUTO"
            cam.data.lens = lens
        scene.render.filepath = os.path.join(where, f"{name}{suffix}.jpg")
        bpy.ops.render.render(write_still=True)
        log("picture", scene.render.filepath)


# ---------------------------------------------------------------------------

def count_triangles():
    n = 0
    for o in OBJECTS:
        if o.type == "MESH":
            o.data.calc_loop_triangles()
            n += len(o.data.loop_triangles)
    return n


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    M = make_materials()
    body = build_body([M["Paint"], M["Glass"], M["Dark"], M["Carbon"], M["Mesh"], M["Louvre"]])
    build_wheels(M)
    log("triangles", count_triangles())
    if CHECK:
        if GREY:
            clay = material("clay", (0.55, 0.55, 0.57), 0.35, 0.0, coat=0.5)
            for o in OBJECTS:
                if o.type == "MESH":
                    for k, slot in enumerate(o.material_slots):
                        if slot.material.name in ("Paint",):
                            o.data.materials[k] = clay
        cam = stage()
        names = VIEWS.split(",") if VIEWS else ["side", "front34", "rear34", "chase", "top"]
        shoot(cam, CHECK, names)


main()
