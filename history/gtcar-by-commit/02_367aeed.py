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
        if cutout:                      # a Round node is how the glTF exporter knows a cut-out (MASK)
            rnd = m.node_tree.nodes.new("ShaderNodeMath")
            rnd.operation = "ROUND"
            m.node_tree.links.new(t.outputs["Alpha"], rnd.inputs[0])
            m.node_tree.links.new(rnd.outputs[0], b.inputs["Alpha"])
            m.surface_render_method = "DITHERED"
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

W = curve([(-2.38, 0.90), (-2.2, 1.00), (-1.94, 1.075), (-1.485, 1.10), (-1.03, 1.085), (-0.9, 1.085),
           (0.7, 1.085), (0.86, 1.09), (1.314, 1.105), (1.77, 1.085), (2.0, 1.045), (2.22, 1.0)], 0.12)
ZS = curve([(-2.38, 0.50), (-2.2, 0.63), (-1.94, 0.80), (-1.7, 0.875), (-1.2, 0.878), (-0.92, 0.862),
            (-0.6, 0.85), (0.2, 0.86), (0.7, 0.915), (1.0, 0.955), (1.6, 0.96), (1.9, 0.945), (2.22, 0.93)], 0.2)
ZV = curve([(-2.38, 0.47), (-2.2, 0.55), (-1.9, 0.64), (-1.5, 0.735), (-0.92, 0.835), (-0.36, 0.86),
            (0.3, 0.87), (0.85, 0.88), (1.3, 0.885), (1.8, 0.89), (2.22, 0.895)], 0.2)
XV = curve([(-2.38, 0.60), (-1.9, 0.70), (-1.5, 0.73), (-0.92, 0.80), (-0.36, 0.85), (0.3, 0.84),
            (0.85, 0.76), (1.3, 0.72), (1.8, 0.70), (2.22, 0.69)], 0.25)
ZCF = curve([(-2.38, 0.49), (-2.2, 0.57), (-1.9, 0.66), (-1.5, 0.755), (-1.25, 0.82), (-1.0, 0.88)], 0.2)
ZCR = curve([(-0.60, 1.14), (-0.44, 1.178), (-0.1, 1.20), (0.3, 1.19), (0.9, 1.105), (1.5, 1.01),
             (1.95, 0.945), (2.22, 0.93)], 0.3)
XR = curve([(-0.36, 0.60), (0.3, 0.585), (0.9, 0.53), (1.5, 0.48), (2.22, 0.46)], 0.3)
ZF = curve([(-2.38, 0.105), (-2.0, 0.105), (-1.94, 0.075), (1.62, 0.075), (2.22, 0.33)], 0.06)
# Between the wheels the side is cut in above a sill that stands out.
D4 = curve([(-0.92, 0.94), (-0.6, 0.915), (0.0, 0.905), (0.45, 0.915), (0.58, 0.925)], 0.15)
D5 = curve([(-0.92, 1.03), (-0.64, 0.975), (-0.36, 0.96), (0.2, 0.957), (0.58, 0.995)], 0.1)
D6 = curve([(-0.92, 0.99), (-0.64, 0.94), (-0.36, 0.93), (0.32, 0.935), (0.58, 0.975)], 0.1)
SILL = 1.068

Y_COWL, Y_HEAD = -0.92, -0.36
Y_NOSE, Y_TAIL = -2.38, 2.22
Y_VENT, Y_INTAKE = -0.975, 0.70             # where the front wing ends and the rear one begins
BONNET_T = (0.975, 0.955, 0.93, 0.87, 0.475, 0.0)
HEAD_DY = (0.0, 0.015, 0.03, 0.0, -0.06, -0.08)


def nose_y(x):
    """The nose's leading edge in plan."""
    return Y_NOSE + 0.34 * (min(abs(x), 1.1) / 0.95) ** 2.4


def stations():
    s = [(-2.38, None, 0), (-2.29, None, 0), (-2.14, None, 0), (FA["y"] - FA["R"], None, 0)]
    s += [(FA["y"] - FA["R"] * cos(rad(t)), FA, t) for t in THETAS]
    s += [(FA["y"] + FA["R"], None, 0), (Y_VENT, None, 0), (Y_COWL, None, 0), (-0.64, None, 0), (Y_HEAD, None, 0),
          (-0.05, None, 0), (0.20, None, 0), (0.32, None, 0), (0.58, None, 0), (Y_INTAKE, None, 0),
          (RA["y"] - RA["R"], None, 0)]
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
    door = Y_COWL - 1e-6 <= y <= 0.58 + 1e-6
    if door:
        x2, x3, x4, x5, x6 = SILL - 0.03, SILL, D4(y), D5(y), D6(y)
        z3, z4, z5 = 0.235, 0.40, zs - 0.13
    else:
        x2, x3, x4, x5 = w - 0.035, w - 0.004, w, w - 0.006
        x6 = w - 0.07 - 0.04 * sstep((-2.0 - y) / 0.3)
        z3, z4, z5 = zf + (zs - zf) * 0.2, zf + (zs - zf) * 0.385, zs - (zs - zf) * 0.17
    # The wings' tops stand above the bonnet and the engine cover: a flat
    # top, then a wall down to the valley.
    g = max(sstep((-1.0 - y) / 0.3), sstep((y - 0.5) / 0.35))
    p7 = (xv + 0.07 * g, y, lerp(zv, zs - 0.02, 0.85 * g))
    low = [(0.0, y, zf), (w - 0.14, y, zf), (x2, y, zf + 0.03), (x3, y, z3), (x4, y, z4), (x5, y, z5), (x6, y, zs), p7]
    if arch:
        zl = WZ + arch["R"] * sin(rad(theta))
        xin = arch["xin"]
        low[1] = (xin, y, zf)
        low[2] = (xin, y, WZ + (arch["R"] + 0.03) * sin(rad(theta)))
        low[3] = (w - 0.07, y, zl + 0.02)
        low[4] = (w, y, zl)
        low[5] = (w - 0.002, y, lerp(zl, zs, 0.55))
    if abs(y - Y_NOSE) < 1e-6:
        low[1] = (0.50, y, zf)
        low[2] = (0.64, y, zf + 0.02)
    if abs(y - Y_COWL) < 1e-6:          # the step behind the front wheel, turned to face back
        low[4] = (low[4][0], Y_VENT + 0.02, low[4][2])
    if abs(y - 0.58) < 1e-6:            # and the intake's mouth ahead of the rear wheel
        low[4] = (low[4][0], Y_INTAKE - 0.035, low[4][2])
    if y < Y_COWL - 1e-6:
        top = bonnet_rows(y)
    elif y <= Y_HEAD + 1e-6:
        a, b = bonnet_rows(Y_COWL), cabin_rows(Y_HEAD, 1.0)
        t = (y - Y_COWL) / (Y_HEAD - Y_COWL)
        top = [tuple(lerp(p, q, t) for p, q in zip(pa, pb)) for pa, pb in zip(a, b)]
        top = [(x, yy, z + 0.018 * sin(pi * t)) for x, yy, z in top]
    else:
        top = cabin_rows(y, 1.0 - sstep((y - Y_HEAD) / 0.3))
    pts = low + top
    if y > 1.8:                         # the tail's deck flat across, with a small kick at its end
        k = sstep((y - 1.8) / 0.32)
        for j in range(6, 14):
            x, yy, z = pts[j]
            deck = 0.915 + 0.014 * (1 - (x / 1.0) ** 2) + 0.03 * sstep((y - 2.05) / 0.17)
            pts[j] = (x, yy, lerp(z, deck, k))
    return pts


def round_ends(p):
    """The nose and tail rounded in plan: corners pulled back."""
    x, y, z = p
    if y < -1.9:
        y += 0.34 * (abs(x) / 0.95) ** 2.4 * sstep((-1.9 - y) / 0.45)
    if y > 1.9:
        y -= 0.12 * (abs(x) / 1.0) ** 2.4 * sstep((y - 1.9) / 0.3)
    return (x, y, z)


PAINT, GLASS, DARK, CARBON, MESH, LOUVRE, LAMP = range(7)
NOTES = {}        # places found while cutting the cage, for the parts set into it


def recess(bm, crease, faces, rim, depth, floor, wall=DARK, c_out=0.75, c_in=0.6):
    """Pushes cage faces in: a rim left in the paint, then walls down to a
    floor `depth` below."""
    faces = list(faces)
    if rim > 0:
        bmesh.ops.inset_region(bm, faces=faces, thickness=rim, depth=0.0, use_boundary=False, use_even_offset=True)
    r = bmesh.ops.inset_region(bm, faces=faces, thickness=0.004, depth=-depth, use_boundary=False,
                               use_even_offset=True)
    inner = set(v for f in faces for v in f.verts)
    for f in r["faces"]:
        f.material_index = wall
        for e in f.edges:
            a, b = e.verts[0] in inner, e.verts[1] in inner
            if a and b:
                e[crease] = c_in
            elif not a and not b:
                e[crease] = c_out
    for f in faces:
        f.material_index = floor
    return faces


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
            caps[which].append(bm.faces.new((g[j], g[j + 1], g[12 - j], g[13 - j])))

    def edge(a, b):
        return bm.edges.get((a, b))

    i_fa0, i_fa1 = idx(FA["y"] - FA["R"]), idx(FA["y"] + FA["R"])
    i_ra0, i_ra1 = idx(RA["y"] - RA["R"]), idx(RA["y"] + RA["R"])
    i_cowl, i_head, i_bp0, i_bp1 = idx(Y_COWL), idx(Y_HEAD), idx(0.20), idx(0.32)
    i_vent, i_int0, i_int1 = idx(Y_VENT), idx(0.58), idx(Y_INTAKE)
    i_deck = idx(1.96)
    th_i = lambda base, t: base + 1 + THETAS.index(t)
    for j in range(m - 1):
        for i in range(n - 1):
            cell[i, j].material_index = CARBON if j == 0 else PAINT
    for i in range(i_fa1, i_ra0):            # the sill black
        cell[i, 1].material_index = CARBON
        cell[i, 2].material_index = CARBON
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
    # Edges kept crisp: the belt, the screen's base and head, the wings'
    # shoulders, the sill's top, the nose and tail faces.
    for i in range(i_cowl, i_bp0):
        edge(grid[i][8], grid[i + 1][8])[crease] = 0.6
    for j in range(10, 13):
        edge(grid[i_head][j], grid[i_head][j + 1])[crease] = 0.3
        edge(grid[i_cowl][j], grid[i_cowl][j + 1])[crease] = 0.5
    for i in range(n - 1):
        y = ys[i]
        if y < -1.0 or y > 0.6:
            edge(grid[i][6], grid[i + 1][6])[crease] = 0.45
            edge(grid[i][7], grid[i + 1][7])[crease] = 0.3
        if i_fa1 <= i < i_ra0:
            edge(grid[i][3], grid[i + 1][3])[crease] = 0.7
            edge(grid[i][2], grid[i + 1][2])[crease] = 0.5
    for i in (0, n - 1):
        for j in range(13):
            edge(grid[i][j], grid[i][j + 1])[crease] = 0.75 if i else 0.6
    for j in (3, 4):
        edge(grid[i_vent][j], grid[i_vent][j + 1])[crease] = 0.8
        edge(grid[i_int1][j], grid[i_int1][j + 1])[crease] = 0.8
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    # Openings.
    recess(bm, crease, caps["nose"][0:2], 0.03, 0.24, DARK)
    recess(bm, crease, [caps["nose"][2]], 0.035, 0.12, DARK)
    NOTES["lamp"] = [[v.co.copy() for v in cell[i, 6].verts] for i in (0, 1)]
    recess(bm, crease, [cell[0, 6], cell[1, 6]], 0.014, 0.035, LAMP)
    recess(bm, crease, [cell[th_i(i_fa0, t), 12] for t in (50, 70, 90)], 0.035, 0.05, DARK)
    recess(bm, crease, [cell[th_i(i_fa0, t), 6] for t in (50, 70, 90, 110)], 0.02, 0.012, LOUVRE)
    recess(bm, crease, [cell[i_vent, 3], cell[i_vent, 4]], 0.012, 0.06, DARK)
    recess(bm, crease, [cell[i_int0, 3], cell[i_int0, 4]], 0.012, 0.16, DARK)
    recess(bm, crease, caps["tail"][0:5], 0.05, 0.07, MESH)
    recess(bm, crease, [cell[i, j] for i in range(i_bp1, i_deck) for j in (11, 12)], 0.035, 0.022, LOUVRE)
    for v in bm.verts:
        if abs(v.co.x) < 0.006:
            v.co.x = 0.0
    return bm


def build_body(mats):
    bm = body_cage()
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


class Surface:
    """The finished body, to set parts onto."""

    def __init__(self, body):
        me = body.data
        me.calc_loop_triangles()
        vs = [v.co.copy() for v in me.vertices]
        tris = [tuple(t.vertices) for t in me.loop_triangles]
        self.bvh = BVHTree.FromPolygons(vs, tris)

    def top(self, x, y, z0=2.0):
        hit = self.bvh.ray_cast(Vector((x, y, z0)), Vector((0, 0, -1)))
        return hit[0].z if hit[0] is not None else None

    def side(self, y, z, sign=1):
        hit = self.bvh.ray_cast(Vector((sign * 1.8, y, z)), Vector((-sign, 0, 0)))
        return hit[0].x if hit[0] is not None else None

    def back(self, x, z, y0=3.0, d=-1):
        hit = self.bvh.ray_cast(Vector((x, y0, z)), Vector((0, d, 0)))
        return hit[0].y if hit[0] is not None else None


# ---------------------------------------------------------------------------
# Aero and the parts set into the body.

def sheet(bm, rows, thick, mat=0, off=None):
    """A skin through a grid of points, given a thickness (downward, or
    along `off`)."""
    off = Vector(off) if off is not None else Vector((0, 0, -thick))
    top = [[bm.verts.new(p) for p in row] for row in rows]
    bot = [[bm.verts.new(Vector(p) + off) for p in row] for row in rows]
    n, m = len(rows), len(rows[0])
    for layer in (top, bot):
        for a, b in zip(layer, layer[1:]):
            for j in range(m - 1):
                bm.faces.new((a[j], a[j + 1], b[j + 1], b[j])).material_index = mat
    for i in range(n - 1):
        for j in (0, m - 1):
            bm.faces.new((top[i][j], top[i + 1][j], bot[i + 1][j], bot[i][j])).material_index = mat
    for j in range(m - 1):
        for i in (0, n - 1):
            bm.faces.new((top[i][j], top[i][j + 1], bot[i][j + 1], bot[i][j])).material_index = mat


def slats(bm, surf, x0, x1, ys, nx=5, deep=0.06, rise=0.03, thick=0.006, mat=0, lift=0.004):
    """Louvre blades across an opening, each following the surface under it
    and tipped up at the back. x0, x1 may be functions of y."""
    for y in ys:
        a = x0(y) if callable(x0) else x0
        b = x1(y) if callable(x1) else x1
        front, rear = [], []
        for k in range(nx):
            x = lerp(a, b, k / (nx - 1))
            z = surf.top(x, y)
            z2 = surf.top(x, y + deep)
            if z is None or z2 is None:
                break
            front.append((x, y, z + lift))
            rear.append((x, y + deep, max(z2 + lift, z + lift - 0.01) + rise))
        else:
            sheet(bm, [front, rear], thick, mat)


def build_aero(M, surf):
    carbon = [M["Carbon"], M["Dark"]]
    # Splitter: a plate out ahead of the nose, round the corners to the wheels.
    bm = bmesh.new()
    xs = np.linspace(-1.085, 1.085, 29)
    front = [(x, nose_y(x) - 0.14 + 0.05 * (abs(x) / 1.085) ** 3, 0.098) for x in xs]
    rear = [(x, -1.86, 0.098) for x in xs]
    sheet(bm, [front, rear], 0.03)
    for s in (-1, 1):
        plate(bm, [(-2.06, 0.068), (-1.93, 0.068), (-1.93, 0.21), (-1.99, 0.21), (-2.07, 0.11)], s * 1.075, s * 1.087)
        x = 0.655 * s
        tube(bm, [(x, nose_y(x) - 0.115, 0.095), (x, nose_y(x) + 0.006, 0.33)], 0.007, 6)
    new_object("Splitter", bm, carbon)
    # Dive planes on the bumper's corners.
    bm = bmesh.new()
    for s in (-1, 1):
        for (ya, yb, za, zb, wa, wb) in ((-2.23, -1.975, 0.27, 0.35, 0.03, 0.115), (-2.17, -1.975, 0.43, 0.53, 0.025, 0.10)):
            inner, outer = [], []
            for k in range(6):
                t = k / 5
                y, z = lerp(ya, yb, t), lerp(za, zb, t ** 1.6)
                x = surf.side(y, z, s)
                if x is None:
                    continue
                inner.append((x - 0.012 * s, y, z))
                outer.append((x + s * lerp(wa, wb, t), y, z + 0.012 * t))
            if len(inner) > 1:
                sheet(bm, [inner, outer], 0.007)
    new_object("DivePlanes", bm, carbon)
    # Skirts under the sills.
    bm = bmesh.new()
    for s in (-1, 1):
        box(bm, (min(s * 0.93, s * 1.098), -1.03, 0.060), (max(s * 0.93, s * 1.098), 0.86, 0.078))
        plate(bm, [(0.70, 0.078), (0.86, 0.078), (0.86, 0.20), (0.80, 0.20)], s * 1.088, s * 1.098)
    new_object("Skirts", bm, carbon)
    # Diffuser: strakes under the rising floor, a lip behind.
    bm = bmesh.new()
    for x in (-0.86, -0.62, -0.38, -0.13, 0.13, 0.38, 0.62, 0.86):
        plate(bm, [(1.60, 0.062), (2.31, 0.062), (2.33, 0.335), (2.20, 0.325), (1.62, 0.085)], x - 0.006, x + 0.006)
    sheet(bm, [[(x, 2.16, 0.325) for x in (-0.86, 0.86)], [(x, 2.33, 0.345) for x in (-0.86, 0.86)]], 0.012)
    new_object("Diffuser", bm, carbon)
    # Rear wing: two elements between endplates, hung from swan necks.
    wy, wz, span = 2.03, 1.165, 0.94
    main = [(0.0, 0.0), (0.03, 0.016), (0.12, 0.024), (0.24, 0.03), (0.335, 0.062), (0.332, 0.05), (0.24, 0.008),
            (0.12, -0.022), (0.04, -0.02)]
    flap = [(0.275, 0.075), (0.31, 0.094), (0.375, 0.125), (0.425, 0.168), (0.422, 0.155), (0.37, 0.108), (0.31, 0.078)]
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    A, B = prism(bm, [(-span, wy + y, wz + z) for y, z in main], [(span, wy + y, wz + z) for y, z in main], 0)
    NOTES["wing"] = (wy, wz, span)
    for s in (-1, 1):
        plate(bm, [(wy - 0.06, wz - 0.06), (wy - 0.03, wz + 0.06), (wy + 0.40, wz + 0.185), (wy + 0.455, wz + 0.175),
                   (wy + 0.44, wz - 0.03), (wy + 0.33, wz - 0.13), (wy + 0.04, wz - 0.13)],
              s * span, s * (span + 0.012), 0)
    wing = new_object("Wing", bm, [M["Paint"]])
    sharp(wing, 40)
    bm = bmesh.new()
    prism(bm, [(-span, wy + y, wz + z) for y, z in flap], [(span, wy + y, wz + z) for y, z in flap])
    box(bm, (-span, wy + 0.418, wz + 0.166), (span, wy + 0.424, wz + 0.19))          # gurney
    for s in (-1, 1):
        x = s * 0.40
        neck = [(1.76, 0.88), (1.83, 1.06), (1.92, wz + 0.07), (2.02, wz + 0.10), (wy + 0.14, wz + 0.09),
                (wy + 0.25, wz + 0.036), (wy + 0.10, wz + 0.026), (2.03, wz + 0.04), (1.97, wz - 0.02),
                (1.93, 1.06), (1.95, 0.88)]
        plate(bm, neck, x - 0.007, x + 0.007)
    o = new_object("WingMounts", bm, carbon)
    sharp(o, 40)
    # Mirrors on stalks.
    bm = bmesh.new()
    for s in (-1, 1):
        c = Vector((s * 1.0, -0.86, 0.975))
        a = [c + Vector((s * dx, 0.065, dz)) for dx, dz in ((-0.085, -0.045), (0.085, -0.04), (0.09, 0.04), (-0.08, 0.045))]
        b = [c + Vector((s * dx, -0.035, dz)) for dx, dz in ((-0.05, -0.022), (0.05, -0.02), (0.055, 0.02), (-0.05, 0.022))]
        if s < 0:
            a, b = a[::-1], b[::-1]
        A, B = prism(bm, a, b, 0, caps=False)
        bm.faces.new(B).material_index = 0
        bm.faces.new(A[::-1]).material_index = 1
    mirrors = new_object("Mirrors", bm, [M["Paint"], M["MirrorGlass"]], smooth=False)
    bm = bmesh.new()
    for s in (-1, 1):
        tube(bm, [(s * 0.86, -0.84, 0.855), (s * 0.95, -0.85, 0.935), (s * 1.0, -0.85, 0.95)], 0.011, 6)
    new_object("MirrorStalks", bm, carbon)
    # Louvres: bonnet extractor, over the front wheels, the engine cover.
    bm = bmesh.new()
    slats(bm, surf, -0.27, 0.27, np.linspace(-1.93, -1.66, 4), nx=5, deep=0.055, rise=0.028)
    for s in (-1, 1):
        slats(bm, surf, s * 0.845, s * 1.0, np.linspace(-1.73, -1.33, 6), nx=3, deep=0.05, rise=0.022)
    slats(bm, surf, lambda y: -(XR(y) - 0.115), lambda y: XR(y) - 0.115, np.linspace(0.42, 1.80, 10), nx=7,
          deep=0.085, rise=0.03)
    new_object("Louvres", bm, carbon)
    # Roof scoop.
    bm = bmesh.new()
    rows = []
    for y, hw, h in ((-0.30, 0.10, 0.07), (-0.05, 0.11, 0.08), (0.30, 0.10, 0.065), (0.62, 0.07, 0.03)):
        row = []
        for k in range(7):
            a = pi * k / 6
            x = hw * cos(a)
            zt = surf.top(x, y) or 1.2
            row.append((x, y, zt - 0.006 + h * sin(a) ** 0.7))
        rows.append(row)
    vs = [[bm.verts.new(p) for p in row] for row in rows]
    for a, b in zip(vs, vs[1:]):
        for j in range(6):
            bm.faces.new((a[j], a[j + 1], b[j + 1], b[j])).material_index = 0
    bm.faces.new(vs[0]).material_index = 1
    scoop = new_object("RoofScoop", bm, [M["Paint"], M["Dark"]])
    # Aerials and a wiper.
    bm = bmesh.new()
    for x, y, h in ((0.28, 0.12, 0.16), (-0.25, 0.22, 0.10)):
        zt = surf.top(x, y) or 1.19
        tube(bm, [(x, y, zt - 0.005), (x, y + 0.03, zt + h)], 0.004, 5)
        tube(bm, [(x, y - 0.012, zt - 0.004), (x, y + 0.012, zt + 0.012)], 0.012, 6)
    on = lambda x, y, up=0.012: Vector((x, y, (surf.top(x, y) or 1.0) + up))
    tube(bm, [on(0.02, -1.19), on(0.12, -1.0, 0.02), on(0.22, -0.84)], 0.006, 5)
    tube(bm, [on(0.17, -1.04, 0.008), on(0.22, -0.84, 0.008), on(0.26, -0.66, 0.008)], 0.005, 5)
    new_object("Aerials", bm, [M["Dark"]])
    # Tow loops, front and rear.
    bm = bmesh.new()
    for c, n in ((Vector((0.52, nose_y(0.52) - 0.03, 0.20)), Vector((0, -1, 0))), (Vector((-0.55, 2.27, 0.42)), Vector((0, 1, 0)))):
        pts = [c + Vector((0.035 * cos(a), 0, 0.035 * sin(a))) + n * 0.03 for a in np.linspace(0, 2 * pi, 13)]
        tube(bm, pts, 0.008, 6)
        tube(bm, [c - n * 0.06, c + n * 0.03 - Vector((0, 0, 0.035))], 0.008, 6)
    new_object("TowHooks", bm, [M["Tow"]])
    return wing, mirrors, scoop


# Lamps, faces and the cabin.

def tail_y(x):
    return Y_TAIL - 0.12 * (min(abs(x), 1.0) / 1.0) ** 2.4


def build_faces(M, surf):
    # The tail: a bumper beam across the foot of the recessed panel, lamps
    # set on the panel, twin pipes through it, a rain light.
    bm = bmesh.new()
    xs = np.linspace(-0.925, 0.925, 15)
    sheet(bm, [[(x, tail_y(x) + 0.004, z) for x in xs] for z in (0.375, 0.46, 0.545)], 0.08, off=(0, -0.08, 0))
    beam = new_object("RearBumper", bm, [M["Paint"]])

    def on_panel(x, z, out):
        y = surf.back(x, z)
        if y is None or y < tail_y(x) - 0.2:
            y = tail_y(x) - 0.07
        return (x, y + out, z)

    def ribbon(bm, x0, x1, z0, z1, out, thick, mat, n=6):
        rows = [[on_panel(lerp(x0, x1, k / (n - 1)), z, out) for k in range(n)] for z in (z0, z1)]
        sheet(bm, rows, thick, mat, off=(0, thick, 0))

    bm = bmesh.new()
    for s in (-1, 1):
        ribbon(bm, s * 0.37, s * 0.895, 0.585, 0.83, 0.003, 0.006, 0)
        ribbon(bm, s * 0.39, s * 0.88, 0.782, 0.812, 0.012, 0.008, 1)
        ribbon(bm, s * 0.848, s * 0.88, 0.62, 0.782, 0.012, 0.008, 1, n=2)
        ribbon(bm, s * 0.60, s * 0.88, 0.603, 0.630, 0.012, 0.008, 1)
        ribbon(bm, s * 0.42, s * 0.80, 0.70, 0.715, 0.011, 0.006, 1)
    new_object("RearLamps", bm, [M["Taillens"], M["Brakelight"]], smooth=False)
    bm = bmesh.new()
    box(bm, (-0.05, tail_y(0) + 0.004, 0.425), (0.05, tail_y(0) + 0.014, 0.50), 0)
    new_object("RainLight", bm, [M["Rainlight"]], smooth=False)
    bm = bmesh.new()
    for x in (-0.115, 0.115):
        y0 = (surf.back(x, 0.635) or 2.14) - 0.02
        y1 = tail_y(x) + 0.035
        ring = lambda y, r: [(x + r * cos(a), y, 0.635 + r * sin(a)) for a in np.linspace(0, 2 * pi, 17)[:-1]]
        prism(bm, ring(y0, 0.056), ring(y1, 0.056), 0, caps=False)
        prism(bm, ring(y1, 0.056), ring(y1, 0.046), 0, caps=False)
        prism(bm, ring(y1, 0.046), ring(y1 - 0.09, 0.044), 1, caps=False)
        bm.faces.new([bm.verts.new(p) for p in ring(y1 - 0.09, 0.044)]).material_index = 1
    new_object("Exhausts", bm, [M["Exhaust"], M["Dark"]])
    # The mouth's grille, a wire mesh standing ahead of the dark behind it.
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    xs = np.linspace(-0.62, 0.62, 13)
    for a, b in zip(xs, xs[1:]):
        vs = [bm.verts.new(p) for p in ((a, nose_y(a) + 0.075, 0.125), (b, nose_y(b) + 0.075, 0.125),
                                        (b, nose_y(b) + 0.075, 0.48), (a, nose_y(a) + 0.075, 0.48))]
        f = bm.faces.new(vs)
        for loop in f.loops:
            loop[uv].uv = (loop.vert.co.x * 9.0, loop.vert.co.z * 9.0)
    for s in (-1, 1):                 # and in the brake ducts
        vs = [bm.verts.new(p) for p in ((s * 0.63, nose_y(0.63) + 0.09, 0.13), (s * 0.90, nose_y(0.90) + 0.06, 0.13),
                                        (s * 0.90, nose_y(0.90) + 0.06, 0.48), (s * 0.63, nose_y(0.63) + 0.09, 0.48))]
        f = bm.faces.new(vs)
        for loop in f.loops:
            loop[uv].uv = (loop.vert.co.x * 9.0, loop.vert.co.z * 9.0)
    new_object("Grille", bm, [M["Mesh"]], smooth=False)
    # Headlamps: LED blocks and a running strip on the housing's floor, a lens over.
    bm = bmesh.new()
    c0, c1 = NOTES["lamp"]
    outer = [c0[0], c0[1], c1[1]]         # along the crest
    inner = [c0[3], c0[2], c1[2]]         # along the valley
    for s in (-1, 1):
        flip = lambda v: Vector((s * v.x, v.y, v.z))

        def at(t, u, lift):
            k = min(int(t * 2), 1)
            f = t * 2 - k
            p = flip(lerp(lerp(inner[k], inner[k + 1], f), lerp(outer[k], outer[k + 1], f), u))
            z = surf.top(p.x, p.y)
            return Vector((p.x, p.y, (z if z is not None else p.z - 0.03) + lift))

        for k in range(4):
            t0, t1 = 0.20 + k * 0.17, 0.20 + k * 0.17 + 0.115
            a = [at(t0, 0.44, 0.004), at(t0, 0.76, 0.004), at(t0, 0.76, 0.02), at(t0, 0.44, 0.02)]
            b = [at(t1, 0.44, 0.004), at(t1, 0.76, 0.004), at(t1, 0.76, 0.02), at(t1, 0.44, 0.02)]
            prism(bm, a, b, 0)
        ts = np.linspace(0.14, 0.9, 6)
        sheet(bm, [[at(t, 0.24, 0.012) for t in ts], [at(t, 0.33, 0.012) for t in ts]], 0.008, 0)
        sheet(bm, [[at(t, 0.16, 0.029) for t in ts], [at(t, 0.86, 0.029) for t in ts]], 0.003, 1)
    new_object("Headlamps", bm, [M["Headlamp"], M["Lens"]], smooth=False)
    return beam


def build_cabin(M, body, surf):
    inter = [M["Interior"], M["Cage"], M["Seat"], M["Harness"], M["Display"], M["Extinguisher"], M["Dark"]]
    # A lining: the cabin's painted panels again, facing in.
    me = body.data
    bm = bmesh.new()
    bm.from_mesh(me)
    keep = [f for f in bm.faces if f.material_index == PAINT and -1.3 < f.calc_center_median().y < 0.5
            and f.calc_center_median().z > 0.3]
    drop = [f for f in bm.faces if f not in set(keep)]
    bmesh.ops.delete(bm, geom=drop, context="FACES")
    for v in bm.verts:
        v.co -= v.normal * 0.012
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    for f in bm.faces:
        f.material_index = 0
    new_object("CabinLining", bm, [M["Interior"]], keep=True)
    bm = bmesh.new()
    # Floor, the wall behind the seat, the scuttle under the screen.
    box(bm, (-0.86, -1.6, 0.082), (0.86, 0.45, 0.115), 0)
    box(bm, (-0.80, 0.40, 0.1), (0.80, 0.44, 0.9), 0)
    box(bm, (-0.52, 0.40, 0.9), (0.52, 0.44, 1.12), 0)
    scuttle = [[(x, -1.28 + 0.3 * (abs(x) / 0.8) ** 2, 0.795 + 0.01) for x in np.linspace(-0.78, 0.78, 9)],
               [(x, -0.80, 0.80) for x in np.linspace(-0.78, 0.78, 9)]]
    sheet(bm, scuttle, 0.02, 0)
    box(bm, (-0.78, -0.82, 0.50), (0.78, -0.78, 0.80), 0)          # the dash's face
    box(bm, (-0.16, -0.775, 0.62), (0.16, -0.70, 0.78), 0)          # a binnacle
    box(bm, (-0.085, -0.698, 0.665), (0.085, -0.694, 0.755), 4)     # its display
    box(bm, (0.30, -0.775, 0.60), (0.52, -0.74, 0.74), 0)           # a switch panel
    for k in range(6):
        x = 0.325 + (k % 3) * 0.07
        z = 0.69 - (k // 3) * 0.06
        box(bm, (x, -0.742, z), (x + 0.03, -0.732, z + 0.03), (3, 4, 5)[k % 3])
    # Steering wheel: a flat-bottomed rim on a column, with buttons.
    c = Vector((0.0, -0.60, 0.70))
    tilt = Matrix.Rotation(rad(-22), 4, "X")
    rim = []
    for a in np.linspace(0, 2 * pi, 17):
        r = 0.155
        p = Vector((r * cos(a), 0, max(r * sin(a), -0.105)))
        rim.append(c + tilt @ p)
    tube(bm, rim, 0.016, 6, 6)
    box(bm, (-0.105, -0.012, -0.05), (0.105, 0.012, 0.045), 6, Matrix.Translation(c) @ tilt)
    for k, (x, z) in enumerate(((-0.07, 0.02), (-0.035, 0.02), (0.035, 0.02), (0.07, 0.02), (-0.06, -0.025), (0.06, -0.025))):
        box(bm, (x - 0.011, -0.02, z - 0.009), (x + 0.011, -0.012, z + 0.009), (3, 4, 5, 3, 5, 4)[k], Matrix.Translation(c) @ tilt)
    tube(bm, [c + Vector((0, 0.01, 0)), Vector((0, -0.78, 0.66))], 0.022, 6, 6)
    # Seat: a shell behind and beside the driver, with a head surround.
    back = []
    for z, y, hw, wing in ((0.12, -0.14, 0.24, 0.10), (0.30, -0.06, 0.27, 0.16), (0.55, -0.02, 0.28, 0.14),
                           (0.78, 0.01, 0.27, 0.10), (0.86, 0.04, 0.20, 0.14), (1.04, 0.075, 0.19, 0.16)):
        back.append([(-hw, y - wing, z), (-hw * 0.93, y, z), (-hw * 0.5, y + 0.03, z), (0, y + 0.04, z),
                     (hw * 0.5, y + 0.03, z), (hw * 0.93, y, z), (hw, y - wing, z)])
    sheet(bm, back, 0.02, 2, off=(0, 0.02, 0))
    box(bm, (-0.25, -0.62, 0.10), (0.25, -0.12, 0.125), 2)
    for s in (-1, 1):
        box(bm, (s * 0.25 - 0.012, -0.62, 0.10), (s * 0.25 + 0.012, -0.12, 0.26), 2)
        # Harness: straps from the shoulders back to the bar behind.
        sheet(bm, [[(s * 0.07, -0.10, 0.86), (s * 0.12, -0.10, 0.86)], [(s * 0.07, 0.03, 0.885), (s * 0.12, 0.03, 0.885)],
                   [(s * 0.08, 0.22, 0.84), (s * 0.13, 0.22, 0.84)]], 0.006, 3)
    # Roll cage.
    T = 0.021
    for s in (-1, 1):
        hoop = [(s * 0.76, 0.24, 0.10), (s * 0.74, 0.24, 0.60), (s * 0.67, 0.24, 0.90), (s * 0.53, 0.24, 1.075),
                (s * 0.30, 0.24, 1.12), (0, 0.24, 1.13)]
        tube(bm, hoop, T, 8, 1)
        tube(bm, [(s * 0.52, 0.24, 1.08), (s * 0.515, -0.05, 1.095), (s * 0.50, -0.34, 1.065), (s * 0.60, -0.62, 0.95),
                  (s * 0.70, -0.90, 0.80), (s * 0.74, -1.02, 0.50), (s * 0.74, -1.05, 0.11)], T, 8, 1)
        tube(bm, [(s * 0.76, -1.0, 0.52), (s * 0.80, -0.4, 0.44), (s * 0.75, 0.24, 0.30)], T * 0.9, 8, 1)
        tube(bm, [(s * 0.76, -1.0, 0.22), (s * 0.80, -0.4, 0.40), (s * 0.75, 0.24, 0.62)], T * 0.9, 8, 1)
        tube(bm, [(s * 0.52, 0.24, 1.08), (s * 0.45, 0.42, 0.98)], T * 0.9, 8, 1)
    tube(bm, [(-0.50, -0.34, 1.065), (0, -0.345, 1.105), (0.50, -0.34, 1.065)], T * 0.9, 8, 1)
    tube(bm, [(-0.73, 0.24, 0.62), (0.52, 0.24, 1.07)], T * 0.9, 8, 1)
    tube(bm, [(-0.70, 0.24, 0.82), (0.70, 0.24, 0.82)], T * 0.9, 8, 1)
    tube(bm, [(-0.70, -0.92, 0.795), (0.70, -0.92, 0.795)], T * 0.9, 8, 1)
    # Fire bottle on the floor to the right, a drink bottle's worth of detail.
    tube(bm, [(-0.50, -0.42, 0.20), (-0.50, -0.02, 0.20)], 0.065, 10, 5)
    tube(bm, [(-0.50, -0.50, 0.20), (-0.50, -0.42, 0.20)], 0.022, 6, 6)
    box(bm, (-0.58, -0.30, 0.115), (-0.42, -0.26, 0.275), 6)
    box(bm, (-0.58, -0.14, 0.115), (-0.42, -0.10, 0.275), 6)
    cabin = new_object("Cabin", bm, inter)
    sharp(cabin, 40)
    # A net in the left window, a sliding vent's frame in the right one.
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    quad = []
    for y, z in ((-0.62, 0.885), (0.14, 0.885), (0.14, 1.07), (-0.36, 1.07)):
        x = surf.side(y, z, 1)
        quad.append(((x if x is not None else 0.8) - 0.035, y, z))
    f = bm.faces.new([bm.verts.new(p) for p in quad])
    for loop in f.loops:
        loop[uv].uv = (loop.vert.co.y * 7.0, loop.vert.co.z * 7.0)
    new_object("WindowNet", bm, [M["Net"]], smooth=False)
    bm = bmesh.new()
    pts = []
    for y, z in ((-0.42, 0.93), (-0.12, 0.93), (-0.12, 1.02), (-0.42, 1.02), (-0.42, 0.93)):
        x = surf.side(y, z, -1)
        pts.append(((x if x is not None else -0.8) - 0.004, y, z))
    tube(bm, pts, 0.006, 4)
    tube(bm, [lerp(Vector(pts[0]), Vector(pts[1]), 0.5), lerp(Vector(pts[3]), Vector(pts[2]), 0.5)], 0.005, 4)
    new_object("WindowVent", bm, [M["Dark"]], smooth=False)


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
    side = [(h - 0.034, 0.242), (h - 0.012, 0.255), (h + 0.004, 0.280), (h + 0.008, 0.308), (h + 0.002, 0.340),
            (h - 0.012, 0.363), (h - 0.034, 0.3768), (h - 0.065, 0.3824)]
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
    lathe(bm, [(-hr, 0.26), (-hr, 0.228), (hr - 0.03, 0.228), (hr - 0.006, 0.236), (hr + 0.002, 0.250),
               (hr - 0.004, 0.2605), (hr - 0.02, 0.2605)], 40)
    a_rim, a_hub = hr - 0.022, hr - 0.105
    r0, r1, rs = 0.058, 0.234, 0.122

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

def wire_picture(kind, size=64):
    """A small see-through picture: a diamond wire mesh, or a window net's
    webbing."""
    v, u = np.mgrid[0:size, 0:size] / size
    if kind == "mesh":
        d = np.minimum(np.abs(((u + v) * 2) % 1 - 0.5), np.abs(((u - v) * 2) % 1 - 0.5))
        a = (d < 0.11).astype(np.float32)
        rgb = (0.09, 0.09, 0.095)
    else:
        a = ((np.abs(u % 0.5 - 0.25) < 0.075) | (np.abs(v % 0.5 - 0.25) < 0.075)).astype(np.float32)
        rgb = (0.02, 0.02, 0.022)
    px = np.empty((size, size, 4), np.float32)
    px[:, :, 0], px[:, :, 1], px[:, :, 2], px[:, :, 3] = rgb[0], rgb[1], rgb[2], a
    img = bpy.data.images.new(kind, size, size, alpha=True)
    img.pixels.foreach_set(px.ravel())
    img.pack()
    return img


def make_materials():
    M = {}
    M["Paint"] = material("Paint", (0.62, 0.03, 0.03), 0.28, 0.0, coat=1.0)
    M["Glass"] = material("Glass", (0.03, 0.04, 0.05), 0.04, 0.0, alpha=0.38)
    M["Dark"] = material("Underbody", (0.012, 0.012, 0.013), 0.85)
    M["Carbon"] = material("Carbon", (0.03, 0.03, 0.034), 0.34, 0.1)
    M["Mesh"] = material("Mesh", (0.02, 0.02, 0.02), 0.5, 0.4, image=wire_picture("mesh"), cutout=True, two_sided=True)
    M["Net"] = material("Net", (0.02, 0.02, 0.02), 0.8, image=wire_picture("net"), cutout=True, two_sided=True)
    M["Taillens"] = material("Taillens", (0.10, 0.004, 0.004), 0.12)
    M["Brakelight"] = material("Brakelight", (0.5, 0.02, 0.01), 0.3, emit=(1.0, 0.05, 0.02), strength=2.0)
    M["Rainlight"] = material("Rainlight", (0.4, 0.02, 0.01), 0.3, emit=(1.0, 0.04, 0.02), strength=0.6)
    M["Exhaust"] = material("Exhaust", (0.22, 0.2, 0.18), 0.35, 1.0)
    M["Headlamp"] = material("Headlamp", (0.9, 0.9, 0.9), 0.2, emit=(1.0, 0.97, 0.9), strength=3.0)
    M["Lens"] = material("Lens", (0.6, 0.65, 0.7), 0.03, alpha=0.18)
    M["Interior"] = material("Interior", (0.035, 0.035, 0.038), 0.75)
    M["Cage"] = material("Cage", (0.42, 0.43, 0.45), 0.4, 0.3)
    M["Seat"] = material("Seat", (0.02, 0.02, 0.022), 0.6)
    M["Harness"] = material("Harness", (0.55, 0.03, 0.03), 0.8)
    M["Display"] = material("Display", (0.05, 0.1, 0.12), 0.3, emit=(0.25, 0.8, 0.9), strength=1.5)
    M["Extinguisher"] = material("Extinguisher", (0.6, 0.03, 0.02), 0.4)
    M["Louvre"] = material("Louvre", (0.02, 0.02, 0.022), 0.45)
    M["Rubber"] = material("Rubber", (0.022, 0.022, 0.024), 0.82)
    M["Tyrewall"] = material("Tyrewall", (0.03, 0.03, 0.032), 0.7)
    M["Wheel"] = material("Wheel", (0.09, 0.09, 0.10), 0.36, 0.9)
    M["Nut"] = material("WheelNut", (0.75, 0.08, 0.05), 0.35, 0.8)
    M["Disc"] = material("Disc", (0.32, 0.31, 0.30), 0.42, 0.9)
    M["Bell"] = material("DiscBell", (0.05, 0.05, 0.055), 0.5, 0.7)
    M["Caliper"] = material("Caliper", (0.85, 0.55, 0.03), 0.4, 0.2)
    M["MirrorGlass"] = material("MirrorGlass", (0.25, 0.28, 0.3), 0.05, 1.0)
    M["Tow"] = material("TowHook", (0.8, 0.03, 0.02), 0.45)
    M["Lamp"] = material("LampHousing", (0.12, 0.12, 0.13), 0.25, 0.9)
    return M


# ---------------------------------------------------------------------------
# Pictures to look at.

VIEW = {
    "side": ((16.0, -0.05, 0.9), (0, -0.05, 0.58), 85),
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
    body = build_body([M["Paint"], M["Glass"], M["Dark"], M["Carbon"], M["Mesh"], M["Louvre"], M["Lamp"]])
    surf = Surface(body)
    wing, mirrors, scoop = build_aero(M, surf)
    beam = build_faces(M, surf)
    build_cabin(M, body, surf)
    build_wheels(M)
    log("triangles", count_triangles())
    if CHECK:
        if GREY:
            clay = material("clay", (0.30, 0.31, 0.33), 0.35, 0.0, coat=0.5)
            for o in OBJECTS:
                if o.type == "MESH":
                    for k, slot in enumerate(o.material_slots):
                        if slot.material.name in ("Paint",):
                            o.data.materials[k] = clay
        drv = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app/assets/props/driver_7.glb")
        if os.path.exists(drv) and "--no-driver" not in ARGS:
            bpy.ops.import_scene.gltf(filepath=drv)
            for o in bpy.context.selected_objects:
                if o.type == "MESH" and "people" in o.name:
                    vs = np.array([o.matrix_world @ v.co for v in o.data.vertices])
                    hands = vs[(vs[:, 2] > 0.55) & (vs[:, 1] < -0.4)]
                    if len(hands):
                        log("driver: hands about", hands.mean(axis=0).round(3), "from", hands.min(axis=0).round(3), "to", hands.max(axis=0).round(3))
        cam = stage()
        names = VIEWS.split(",") if VIEWS else ["side", "front34", "rear34", "chase", "top"]
        shoot(cam, CHECK, names)


main()
