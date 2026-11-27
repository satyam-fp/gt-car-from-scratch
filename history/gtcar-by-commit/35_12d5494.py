# An invented GT-class race car, built from nothing by script in Blender:
#
#   Blender --background --python games/racing/tools/gtcar.py -- <out-dir> \
#       [--check <pictures-dir>] [--views a,b,...] [--blue-all] [--no-blue] \
#       [--no-driver] [--grey] [--sky <file.hdr>] [--steer <degrees>] [--bump <metres>] \
#       [--size 2048] [--blur]
#
# The liveries are 4096 square by default (about 1.1 MB each; the build then
# takes 10 s and 2.4 GB for a moment); `--size 2048` makes them 2048 (5 s,
# 1.1 GB). `--blur` shows the wheels' stand-ins for speed in the check pictures.
#
# Writes into <out-dir> (about five seconds):
#   gtcar.glb          the car in its three shapes (below), its paint white: no
#                      livery inside (the page gives each car its own)
#   livery_red.jpg     car 7
#   livery_blue.jpg    car 12 (another scheme, not only another hue)
#   livery_yellow.jpg, _green, _white, _black, _pink, _teal: the field's other
#                      six (23, 31, 4, 55, 90, 61; SCHEMES), 2048 square
#   gtcar_shadow.glb   a hull and four wheel discs, about 3,600 triangles, for shadows
# Three shapes from the one body (V12, the tenth builder): what differs
# hangs from the nodes ShapeA (Wing, WingMounts, WingBrackets,
# WingFasteners, RoofScoop, RearLamps, RearLampLens), ShapeB (Ducktail, Fin,
# BarLamp, LampBlanksB) and ShapeC (WingLow, WingLowPlates, RoundLamps,
# RoundLampLens, LampBlanksC); the page keeps one a car (`game.rs`,
# `SHAPES`). `kit_b`, `kit_c`, `build_kits`; SCHEMES says which livery is
# for which shape. `--shapes AB` builds only those; with `--check`,
# `--shape B --paint blue` renders that shape in that livery.
# Each shape also carries LampSpill<letter> and RoadSpill<letter> (materials
# LampSpill, RoadSpill): what its rear lamps throw on the tail and the road,
# nothing in the file, lit by the page with the brake (`lamp_spill`;
# `effects.rs`, `lamps`).
# The tail's face is one function, `tail_y(x, z)`: the cage's last section
# and the face's own rows lie on it (`body_cage`, TAIL_ROWS), `round_ends`
# draws the sections behind the rear arch up to it, and every part of the
# tail is set by it. Change the tail's form there and nowhere else, then
# probe the body against it with rays (the body stands 0.5 to 1.2 cm inside).
# `--check` renders the car under the game's photographed sky to look at:
# front34, rear34, side, chase, rearclose, wheel, cabin, top in red, and
# front34 and chase in blue (other views: see VIEW). `--grey` is the bare
# shape in clay, without livery or files.
#
# What the game is given (the Car Concept's own arrangement, which the
# game's code is written to):
#   - one root node, GTCar, whose own frame is z up with the nose toward -y
#     and the car's left at +x; turned to the game's +y up, nose toward +z.
#     The origin is on the ground under the car.
#   - wheel nodes WheelFrontL, WheelFrontR, WheelRearL, WheelRearR, children
#     of the root at the Car Concept's wheel centres, not turned; the axle is
#     x. The game moves a wheel node along the root's z and steers it about z.
#   - under each wheel node: ...Tyre, ...Rim, ...Nut, ...Disc (the game sets
#     their rotation about x itself, so none carries one: the right wheels
#     are meshes of their own) and ...BrakePad, the caliper, which it holds;
#     and ...TyreBlur and ...RimBlur, the tyre and rim as they look at speed
#     (materials TyrewallBlur, RimBlur), to be shown in place of ...Tyre and
#     ...Rim when the wheel turns fast, and not spun.
#   - the driver's eyes, for the inside view: (0, 0.93, 0.20) in the game's
#     frame (x, y up, z forward), inside the helmet (its inside faces culled).
#   - materials by name: Paint (the livery, in the one set of coordinates,
#     TEXCOORD_0), Glass, Brakelight; and Carbon, Underbody, Louvre, Mesh and
#     Net (cut-outs), Rubber, Tyrewall, Wheel, WheelNut, Disc, DiscBell,
#     Caliper, Headlamp, Lens, LampHousing, Taillens, Rainlight, Exhaust,
#     MirrorGlass, TowHook, Interior, Cage, Seat, Harness, Display,
#     Extinguisher, Indicator, Fastener.
#   - the front lamps, the cabin and the small parts (V12, the tenth builder's
#     helper C): Headlamps is a fluted chrome bed (ReflectorLit), three
#     projectors and a light guide (Headlamp, lit) and an amber block in the
#     housing cut in the wing; HeadlampLens over it is LampLens, the name the
#     page draws as a mirroring film. The cabin's materials (Interior, Cage,
#     Seat, Harness, Suede, NetWeb) glow a little of themselves. The window's
#     net is modelled webbing (NetWeb), the roof scoop bare carbon.
#   - the tail's lamps (V12, 2026-11-20): Brakelight is the row of blocks in
#     each unit and Taillens the light-guide blade round them (both lit by
#     the game with the brake); the cover over them is Glass, as is the rear
#     screen behind the cabin. Since the third try (depth first): the blocks
#     glow through a picture (a hot core), the cover is a domed lens with a
#     chamfered rim, the mesh is modelled bars (MeshWire) with a bay behind
#     it (Silencer, TailSubframe, Exhausts through ExhaustShield).
#     Parts added under the root: TailFrame,
#     TailMesh, RearLamps, RearLampLens, TailPlate (Paint, its place in the
#     livery), TailPlateStays, TailFasteners, WingBrackets, Fasteners.
#
# How: the body is a control cage lofted from cross-sections (14 points a
# side, one section per station along the car, the wheel arches part of the
# grid, a shut line three sections close together) under a subdivision
# surface. Openings are cage cells pushed in. Everything else (aero, wheels,
# lamps, cabin) is built from the small functions below. The paint's
# coordinates are laid by projection (sides, top, nose, tail, wing, each to
# its own rectangle of one picture), so the livery is painted in numpy in
# the car's own metres: colour blocks from each texel's place on the car,
# then seams, number panels and decals; lettering is Blender's own font,
# drawn once to masks.
#
# The driver (tools/props.py, driver_7.glb) sits where the game has him,
# in the middle of the car: the seat, wheel and cage are built round him.
# The tyre's middle is 4 to 5 cm inboard of its wheel node, so that the car
# is 2.2 m wide. The tail ends near the simulation's body (its box reaches
# 1.89 m behind the origin; the body here 2.08 m, the wing 2.36 m).
#
# All brands are invented (the design's line X1): Tessaro, Brevik, Ondrax,
# Voltern, Halstead from the game, and Zorvane, Pellorin, Drummel, Fennholt,
# Velquist, Cindrel, Tavrin, Quelta, Myrkwell, Jorvex made up here.
# Car 7 alone carries a real name, at its owner's asking: his company's
# (MIXAR, its title sponsor), as a plain word in the livery's lettering.
# Its driver's name is not in the picture: car 7 is the player's, and the
# page draws each player's own name on the tail's band (`app/src/name.rs`,
# which says where the band is and how the letters are set: keep the two
# alike). The band is left plain between its two roundels, and the roof
# rail's driver line is left out.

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
ONLY = opt("--only")                   # `--only yellow,green`: write these liveries only (and the car)
ONLY = ONLY.split(",") if ONLY else None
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
             image=None, cutout=False, two_sided=False, strength=1.0, soft=False, emit_image=None):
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
        b.inputs["Coat Roughness"].default_value = 0.03
    if emit is not None:
        b.inputs["Emission Color"].default_value = (*emit, 1.0)
        b.inputs["Emission Strength"].default_value = strength
        if emit_image is not None:      # where it glows: a hot core falling off, not a flat tile
            t = m.node_tree.nodes.new("ShaderNodeTexImage")
            t.image = emit_image
            m.node_tree.links.new(t.outputs["Color"], b.inputs["Emission Color"])
    if alpha is not None:
        b.inputs["Alpha"].default_value = alpha
        m.surface_render_method = "BLENDED"
    if image is not None:
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = image
        m.node_tree.links.new(t.outputs["Color"], b.inputs["Base Color"])
        if soft:                        # the picture's own alpha, blended
            m.node_tree.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
            m.surface_render_method = "BLENDED"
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
                us = (-k / n * rep, -(k + 1) / n * rep)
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
           (0.7, 1.085), (0.86, 1.09), (1.314, 1.105), (1.77, 1.085), (1.88, 1.076), (2.0, 1.04), (2.08, 1.0)], 0.12)
ZS = curve([(-2.38, 0.50), (-2.2, 0.63), (-1.94, 0.80), (-1.7, 0.905), (-1.2, 0.903), (-0.92, 0.862),
            (-0.6, 0.85), (0.2, 0.86), (0.7, 0.915), (1.0, 0.955), (1.6, 0.96), (1.85, 0.945), (2.08, 0.93)], 0.2)
ZV = curve([(-2.38, 0.47), (-2.2, 0.55), (-1.9, 0.64), (-1.5, 0.735), (-0.92, 0.835), (-0.36, 0.86),
            (0.3, 0.87), (0.85, 0.88), (1.3, 0.885), (1.8, 0.89), (2.08, 0.895)], 0.2)
XV = curve([(-2.38, 0.60), (-1.9, 0.70), (-1.5, 0.73), (-0.92, 0.80), (-0.36, 0.85), (0.3, 0.84),
            (0.85, 0.76), (1.3, 0.72), (1.8, 0.70), (2.08, 0.69)], 0.25)
ZCF = curve([(-2.38, 0.49), (-2.2, 0.57), (-1.9, 0.66), (-1.5, 0.755), (-1.25, 0.82), (-1.0, 0.88)], 0.2)
ZCR = curve([(-0.60, 1.14), (-0.44, 1.178), (-0.1, 1.20), (0.3, 1.19), (0.9, 1.105), (1.4, 1.02),
             (1.85, 0.945), (2.08, 0.93)], 0.3)
XR = curve([(-0.36, 0.60), (0.3, 0.585), (0.9, 0.53), (1.5, 0.48), (2.08, 0.46)], 0.3)
ZF = curve([(-2.38, 0.105), (-2.0, 0.105), (-1.94, 0.075), (1.45, 0.075), (2.08, 0.33)], 0.06)
# Between the wheels the side is cut in above a sill that stands out.
D4 = curve([(-0.92, 0.94), (-0.6, 0.915), (0.0, 0.905), (0.45, 0.915), (0.58, 0.925)], 0.15)
D5 = curve([(-0.92, 1.03), (-0.64, 0.975), (-0.36, 0.96), (0.2, 0.957), (0.58, 0.995)], 0.1)
D6 = curve([(-0.92, 0.99), (-0.64, 0.94), (-0.36, 0.93), (0.32, 0.935), (0.58, 0.975)], 0.1)
SILL = 1.068

Y_COWL, Y_HEAD = -0.92, -0.36
Y_NOSE, Y_TAIL = -2.38, 2.08
Y_VENT, Y_INTAKE = -0.975, 0.70             # where the front wing ends and the rear one begins
BONNET_T = (0.975, 0.955, 0.93, 0.87, 0.475, 0.0)
HEAD_DY = (0.0, 0.015, 0.03, 0.0, -0.06, -0.08)


def nose_y(x):
    """The nose's leading edge in plan."""
    return Y_NOSE + 0.34 * (min(abs(x), 1.1) / 0.95) ** 2.4


CUT_Z = 0.47                      # how high the tail's corners are cut away behind the rear wheels
GROOVES = (-0.80, 0.27, 1.83)     # the door's front and back, the rear bumper's joint
GROOVE_W = 0.009


def stations():
    s = [(-2.38, None, 0), (-2.29, None, 0), (-2.14, None, 0), (FA["y"] - FA["R"], None, 0)]
    s += [(FA["y"] - FA["R"] * cos(rad(t)), FA, t) for t in THETAS]
    s += [(FA["y"] + FA["R"], None, 0), (Y_VENT, None, 0), (Y_COWL, None, 0), (-0.64, None, 0), (Y_HEAD, None, 0),
          (-0.05, None, 0), (0.20, None, 0), (0.32, None, 0), (0.58, None, 0), (Y_INTAKE, None, 0),
          (RA["y"] - RA["R"], None, 0)]
    s += [(RA["y"] - RA["R"] * cos(rad(t)), RA, t) for t in THETAS]
    s += [(RA["y"] + RA["R"], None, 0), (1.88, None, 0), (2.0, None, 0), (Y_TAIL, None, 0)]
    # A shut line cut into the side is three sections close together, the
    # middle one set in.
    for g in GROOVES:
        s += [(g - GROOVE_W, None, 0), (g, None, 0), (g + GROOVE_W, None, 0)]
    return sorted(s, key=lambda k: k[0])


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
    if not arch and y > RA["y"] + RA["R"] - 1e-6:
        # Behind the rear wheels the bumper's corners are cut away, as a GT
        # car's are: the tyres show from behind, the arch is open at its back.
        low[1] = (0.70, y, zf)
        low[2] = (0.74, y, CUT_Z - 0.015)
        low[3] = (w - 0.04, y, CUT_Z - 0.005)
        low[4] = (w, y, CUT_Z + 0.035)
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
    if y > 1.72:                        # the tail's deck flat across, with a small kick at its end
        k = sstep((y - 1.72) / 0.26)
        for j in range(6, 14):
            x, yy, z = pts[j]
            # Crowned across, and falling to its rear edge, where it rolls into
            # the tail's face (it had a kick up there: a sharp top to "a flat wall").
            deck = 0.905 + 0.045 * (1 - (x / 1.0) ** 2) - 0.035 * sstep((y - 1.9) / 0.18)
            pts[j] = (x, yy, lerp(z, deck, k))
    return pts


def round_ends(p):
    """The nose and tail rounded in plan: corners pulled back."""
    x, y, z = p
    if y < -1.9:
        y += 0.34 * (abs(x) / 0.95) ** 2.4 * sstep((-1.9 - y) / 0.45)
    if y > TAIL_FROM:
        # Everything behind the rear arch is drawn up to the tail's face, each
        # section keeping its place in the order (moved by one offset the last
        # sections crossed at the corners once the face wrapped further).
        y = TAIL_FROM + (y - TAIL_FROM) * (tail_y(x, z) - TAIL_FROM) / (Y_TAIL - TAIL_FROM)
    return (x, y, z)


TAIL_FROM = 1.77                  # behind this the sections are drawn up to the tail's face
TAIL_ROWS = (0.12, 0.30, 0.50, 0.68, 0.84)   # the face's own rows of the cage, from its foot to the deck's edge


def tail_y(x, z=0.62):
    """The tail's face, which the cage's last section and the face's own rows
    lie on (`body_cage`) and every part of the tail is set by. In plan a
    crown right across that wraps toward the corners (12 cm of arc and 8 cm
    more in the last 20 cm); in side view it stands furthest back at 0.56 to
    0.64 m, leans forward above that (8 degrees at the lamps, 18 at the
    band's top, 28 where the deck's edge rolls into it) and tucks under
    below toward the diffuser."""
    ax = min(abs(x), 1.0)
    up, down = min(max(z - 0.64, 0.0), 0.32), max(0.56 - z, 0.0)
    lean = 0.04 * (up / 0.2) ** 2 * (1.0 - 0.4 * ax ** 4)
    return Y_TAIL - 0.12 * ax ** 2 - 0.08 * ax ** 6 - lean - 0.10 * (down / 0.23) ** 1.6


PAINT, GLASS, DARK, CARBON, MESH, LOUVRE, LAMP = range(7)
MESH_UV = 50.0        # the wire mesh's cells about 1 cm
WEAVE_UV = 24.0       # the weave's tows about 2.5 mm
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


def face_out(bm):
    """Every face of the body's cage looking outward: made consistent, then
    turned over whole if the sides look in (the guess can go either way)."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    score = 0.0
    for f in bm.faces:
        c = f.calc_center_median()
        if abs(c.x) > 0.85 and 0.3 < c.z < 0.8:
            score += f.normal.x * (1 if c.x > 0 else -1) * f.calc_area()
    if score < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])


def body_cage():
    S = stations()
    ys = [s[0] for s in S]
    idx = lambda y: min(range(len(ys)), key=lambda i: abs(ys[i] - y))
    bm = bmesh.new()
    crease = bm.edges.layers.float.new("crease_edge")
    grid = []
    for (y, arch, th) in S:
        pts = section(y, arch, th)
        if any(abs(y - g) < 1e-6 for g in GROOVES):
            for j in (3, 4, 5, 6):
                x, yy, z = pts[j]
                pts[j] = (x - 0.010, yy, z - (0.006 if j == 6 else 0.0))
        grid.append([bm.verts.new(round_ends(p)) for p in pts])
    n, m = len(grid), 14
    cell = {}
    for i in range(n - 1):
        for j in range(m - 1):
            cell[i, j] = bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    # The nose and tail faces: rows paired across.
    caps = {"nose": [], "tail": []}
    g = grid[0]
    for j in range(6):
        caps["nose"].append(bm.faces.new((g[j], g[j + 1], g[12 - j], g[13 - j])))
    # The tail's face has rows of its own between its foot and the deck's
    # edge, each point on `tail_y`: with four corners a column it was a
    # plane whatever `tail_y` said (the critic: "a flat upright wall"; the
    # lamps and the mesh, set by `tail_y`, stood 5 to 13 cm behind it).
    g = grid[n - 1]
    cols = []
    for j in range(6):
        a, b = g[j].co, g[13 - j].co
        col = [g[j]]
        for t in TAIL_ROWS:
            x, z = lerp(a.x, b.x, t), lerp(a.z, b.z, t)
            col.append(bm.verts.new((x, tail_y(x, z), z)))
        cols.append(col + [g[13 - j]])
    for j in range(5):
        for k in range(len(TAIL_ROWS) + 1):
            caps["tail"].append(bm.faces.new((cols[j][k], cols[j + 1][k], cols[j + 1][k + 1], cols[j][k + 1])))
    caps["tail"].append(bm.faces.new([g[5], g[6], g[7]] + cols[5][:0:-1]))       # the corner under the wing's top

    def edge(a, b):
        return bm.edges.get((a, b))

    i_fa0, i_fa1 = idx(FA["y"] - FA["R"]), idx(FA["y"] + FA["R"])
    i_ra0, i_ra1 = idx(RA["y"] - RA["R"]), idx(RA["y"] + RA["R"])
    i_cowl, i_head, i_bp0, i_bp1 = idx(Y_COWL), idx(Y_HEAD), idx(0.20), idx(0.32)
    i_vent, i_int0, i_int1 = idx(Y_VENT), idx(0.58), idx(Y_INTAKE)
    i_deck = i_ra0 + 1 + THETAS.index(130)       # the louvred cover ends over the rear wheels, where the deck is still full
    th_i = lambda base, t: base + 1 + THETAS.index(t)
    for j in range(m - 1):
        for i in range(n - 1):
            cell[i, j].material_index = CARBON if j == 0 else PAINT
    for i in range(i_fa1, i_ra0):            # under the sill bare
        cell[i, 1].material_index = CARBON
    for a0, a1 in ((i_fa0, i_fa1), (i_ra0, i_ra1)):
        for i in range(a0, a1):
            for j in (1, 2, 3):
                cell[i, j].material_index = DARK
            edge(grid[i][4], grid[i + 1][4])[crease] = 1.0
        for i in (a0, a1):
            if i == i_ra1:
                continue                  # open at its back
            for j in (1, 2, 3):
                edge(grid[i][j], grid[i][j + 1])[crease] = 1.0
    for i in range(i_ra1, n - 1):
        cell[i, 1].material_index = DARK
        cell[i, 2].material_index = DARK
        edge(grid[i][3], grid[i + 1][3])[crease] = 0.8
        edge(grid[i][4], grid[i + 1][4])[crease] = 0.6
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
        if -1.95 < y < -1.0 or y > 0.6:
            edge(grid[i][6], grid[i + 1][6])[crease] = 0.62
            edge(grid[i][7], grid[i + 1][7])[crease] = 0.4
        if 2 <= i < i_fa1 or i >= i_int1:
            edge(grid[i][5], grid[i + 1][5])[crease] = 0.62
        if i_fa1 <= i < i_ra0:
            edge(grid[i][3], grid[i + 1][3])[crease] = 0.7
            edge(grid[i][2], grid[i + 1][2])[crease] = 0.5
    for i in (0, n - 1):
        for j in range(13):
            # The tail's edge: crisp where its corners are cut away, soft down
            # its sides, none along the deck (the deck rolls into the face).
            edge(grid[i][j], grid[i][j + 1])[crease] = (0.9 if j in (1, 2, 3) else 0.3 if j == 0 else 0.15 if j < 6 else 0.0) if i else 0.8
    for g in GROOVES:
        k = idx(g)
        for i, c in ((k - 1, 0.45), (k, 0.7), (k + 1, 0.45)):
            for j in (3, 4, 5):
                edge(grid[i][j], grid[i][j + 1])[crease] = c
    for j in (3, 4):
        edge(grid[i_vent][j], grid[i_vent][j + 1])[crease] = 0.8
        edge(grid[i_int1][j], grid[i_int1][j + 1])[crease] = 0.8
    face_out(bm)
    # Openings.
    recess(bm, crease, caps["nose"][0:2], 0.03, 0.24, DARK)
    recess(bm, crease, [caps["nose"][2]], 0.035, 0.12, DARK)
    NOTES["lamp"] = ([grid[i][6].co.copy() for i in range(4)], [grid[i][7].co.copy() for i in range(4)])
    lamp_cells = [cell[0, 6], cell[1, 6], cell[2, 6], cell[0, 5], cell[1, 5]]
    NOTES["lens"] = [[v.co.copy() for v in f.verts] for f in lamp_cells]
    recess(bm, crease, lamp_cells, 0.016, 0.055, LAMP)
    log("lamp notes: crest", [tuple(round(c, 3) for c in v) for v in NOTES["lamp"][0]],
        "valley", [tuple(round(c, 3) for c in v) for v in NOTES["lamp"][1]],
        "row 5", [tuple(round(c, 3) for c in grid[i][5].co) for i in range(3)])
    recess(bm, crease, [cell[th_i(i_fa0, t), 12] for t in (50, 70, 90)], 0.035, 0.05, DARK)
    recess(bm, crease, [cell[th_i(i_fa0, t), 6] for t in (50, 70, 90, 110)], 0.02, 0.005, LOUVRE)
    recess(bm, crease, [cell[i_vent, 3], cell[i_vent, 4]], 0.012, 0.06, DARK)
    recess(bm, crease, [cell[i_int0, 3], cell[i_int0, 4]], 0.012, 0.16, DARK)
    # Behind the cabin: a rear screen with the cage and the engine's cover
    # under it (V12: "no rear window"), then the louvred outlet.
    i_glass = i_ra0 + 1 + THETAS.index(70)
    recess(bm, crease, [cell[i, j] for i in range(i_bp1, i_glass) for j in (11, 12)], 0.035, 0.010, GLASS)
    recess(bm, crease, [cell[i, j] for i in range(i_glass, i_deck) for j in (11, 12)], 0.035, 0.022, LOUVRE)
    for v in bm.verts:
        if abs(v.co.x) < 0.006:
            v.co.x = 0.0
    return bm


def build_body(mats):
    bm = body_cage()
    bmesh.ops.mirror(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], axis="X", merge_dist=1e-5)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    face_out(bm)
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


def rounded(x0, x1, z0, z1, r, n=4):
    """A rounded rectangle's outline."""
    pts = []
    for cx, cz, a0 in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180), (x1 - r, z0 + r, 270)):
        for k in range(n + 1):
            a = rad(a0 + 90 * k / n)
            pts.append((cx + r * cos(a), cz + r * sin(a)))
    return pts


def carve(body, cutters):
    """Cuts real openings into the finished body: each cutter a closed
    bmesh and the material its inside is left with."""
    made = []
    for bm, mat in cutters:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        me = bpy.data.meshes.new("cutter")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(mat)
        c = bpy.data.objects.new("cutter", me)
        bpy.context.scene.collection.objects.link(c)
        mod = body.modifiers.new("cut", "BOOLEAN")
        mod.operation, mod.object, mod.solver = "DIFFERENCE", c, "EXACT"
        mod.material_mode = "TRANSFER"
        made.append(c)
    me = bpy.data.meshes.new_from_object(body.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    body.modifiers.clear()
    old = body.data
    names = [m.name for m in me.materials]
    body.data = me
    me.name = "Body"
    bpy.data.meshes.remove(old)
    for c in made:
        bpy.data.objects.remove(c)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    sharp(body, 52)
    return names


def band_edges(ax):
    """The tail band's lower and upper edge at |x|: a rounded rectangle."""
    d = ax - (BAND_X - BAND_R)
    dz = BAND_R - math.sqrt(max(BAND_R ** 2 - d * d, 0.0)) if d > 0 else 0.0
    return BAND_Z[0] + dz, BAND_Z[1] - dz


def band_xs(n=41):
    """Stations across the band, close together at its round ends."""
    return [(BAND_X - 0.0008) * sin(t) for t in np.linspace(-pi / 2, pi / 2, n)]


def groove_cutter(hits, width=0.007, depth=0.009):
    """A thin closed ribbon along points on the body, each with the body's
    normal there: what cuts a shut-line (a real gap, dark to its floor)."""
    pts = [(Vector(h[0]), Vector(h[1])) for h in hits if h is not None]
    bm = bmesh.new()
    secs = []
    for i, (p, n) in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)][0] - pts[max(i - 1, 0)][0]).normalized()
        b = n.cross(t).normalized()
        n = t.cross(b).normalized()
        if n.dot(pts[i][1]) < 0:
            n = -n
        h = b * (width / 2)
        secs.append([bm.verts.new(q) for q in (p + h - n * depth, p - h - n * depth, p - h + n * 0.02, p + h + n * 0.02)])
    for A, B in zip(secs, secs[1:]):
        for k in range(4):
            bm.faces.new((A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k]))
    bm.faces.new(secs[0][::-1])
    bm.faces.new(secs[-1])
    return bm


def tail_cutters(M, S0):
    """What is cut out of the finished body at the back: the band across
    the tail that the lamps, the mesh and the pipes stand in, and the
    shut-lines (the engine cover's two edges over the deck and down the
    tail's lip; the bumper's joint under the band). `S0` is the body
    before the cuts, to find the lines' places on it."""
    cuts = []
    bm = bmesh.new()
    secs = []
    for x in band_xs():
        z0, z1 = band_edges(abs(x))
        d = lerp(0.12, 0.07, sstep((abs(x) - 0.55) / 0.4))
        secs.append([bm.verts.new(p) for p in ((x, tail_y(x, z0) - d, z0), (x, Y_TAIL + 0.15, z0),
                                               (x, Y_TAIL + 0.15, z1), (x, tail_y(x, z1) - d, z1))])
    for A, B in zip(secs, secs[1:]):
        for k in range(4):
            bm.faces.new((A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k]))
    bm.faces.new(secs[0][::-1])
    bm.faces.new(secs[-1])
    cuts.append((bm, M["Dark"]))
    bm = bmesh.new()                       # the bay behind the mesh, between the lamps
    box(bm, (-BAY[0], Y_TAIL - BAY[3], BAY[1]), (BAY[0], Y_TAIL - 0.05, BAY[2]))
    cuts.append((bm, M["Dark"]))
    for s in (-1, 1):
        line = lambda y: s * (XR(min(y, 2.05)) + 0.07)
        hits = [S0.ray((line(y), y, 2.0), (0, 0, -1)) for y in np.linspace(0.50, 1.90, 30)]
        hits.append(S0.ray((line(2.0), 2.55, 1.52), (0, -1, -1)))
        hits += [S0.ray((line(2.0), 3.0, z), (0, -1, 0)) for z in (0.89, 0.86, 0.83, 0.80, 0.78)]
        cuts.append((groove_cutter(hits), M["Dark"]))
    hits = [S0.ray((x, 3.0, BUMPER_Z), (0, -1, 0)) for x in np.linspace(-0.975, 0.975, 53)]
    cuts.append((groove_cutter([h for h in hits if h is not None and h[0].y > 1.80]), M["Dark"]))
    return cuts


FILLER = (0.50, 0.745)                    # the fuel filler, on the left: along the car, and up
# The tail (V12, 2026-11-20; docs/MAKING_ASSETS.md, "A race car, from behind").
# A band is cut right across it, 9 cm deep: a wire mesh stands in it with dark
# behind, the lamp units at its ends, the pipes and a plate in its middle.
BAND_X, BAND_Z, BAND_R = 0.95, (0.515, 0.80), 0.05
LAMP_POLY = [(0.49, 0.655), (0.915, 0.655), (0.915, 0.775), (0.53, 0.775), (0.462, 0.715)]   # a lamp unit's outline in (|x|, z)
PIPE_Z = 0.60                             # the exhausts' height
PLATE = (0.0, 0.737)                      # the maker's plate over them (painted in the livery at this place)
BUMPER_Z = 0.487                          # the bumper's joint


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

    def ray(self, origin, direction):
        """Where a ray meets the body, and the body's normal there (or None)."""
        hit = self.bvh.ray_cast(Vector(origin), Vector(direction).normalized())
        return (hit[0].copy(), hit[1].copy()) if hit[0] is not None else None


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


def aerofoil(chord, thick=0.10, rise=0.16, sag=0.065, n=9, at=(0.0, 0.0), turn=0.0):
    """A wing's section in (y behind its leading edge, z above it): an
    aerofoil with its hollow side up, as a race car's is; the trailing edge
    `rise` of the chord above the leading one, the middle sagging `sag` of
    it, the whole turned `turn` degrees more (a flap). A closed outline: from
    the trailing edge forward over the top, and back underneath."""
    c, sn = cos(rad(turn)), sin(rad(turn))

    def pt(s, side):
        t = thick * 5 * (0.2969 * math.sqrt(s) - 0.126 * s - 0.3516 * s ** 2 + 0.2843 * s ** 3 - 0.1036 * s ** 4)
        y, z = s * chord, (rise * s - 4 * sag * s * (1 - s) + side * t) * chord
        return (at[0] + y * c - z * sn, at[1] + y * sn + z * c)

    ss = [(1 - cos(pi * k / n)) / 2 for k in range(n + 1)]
    return [pt(s, 1) for s in ss[::-1]] + [pt(s, -1) for s in ss[1:-1]]


# An endplate's outline, in (y behind the wing's leading edge, z above it):
# a raked leading edge, a top that rises with the flap, a foot cut away
# behind. It fits the livery's END panels.
ENDPLATE = [(-0.07, -0.05), (-0.045, 0.055), (0.05, 0.12), (0.30, 0.195), (0.455, 0.20), (0.46, 0.10), (0.44, -0.04),
            (0.30, -0.135), (0.02, -0.135)]


def build_aero(M, surf):
    carbon = [M["Carbon"], M["Dark"]]
    # Splitter: a plate out ahead of the nose, round the corners to the wheels.
    bm = bmesh.new()
    xs = np.linspace(-1.085, 1.085, 29)
    front = [(x, nose_y(x) - 0.11 + 0.04 * (abs(x) / 1.085) ** 3, 0.098) for x in xs]
    rear = [(x, -1.86, 0.098) for x in xs]
    sheet(bm, [front, rear], 0.03)
    for s in (-1, 1):
        plate(bm, [(-2.06, 0.068), (-1.93, 0.068), (-1.93, 0.21), (-1.99, 0.21), (-2.07, 0.11)], s * 1.075, s * 1.087)
        x = 0.655 * s
    new_object("Splitter", bm, carbon)
    # Dive planes on the bumper's corners.
    bm = bmesh.new()
    for s in (-1, 1):
        for (ya, yb, za, zb, wa, wb) in ((-2.23, -1.975, 0.27, 0.35, 0.05, 0.150), (-2.17, -1.975, 0.43, 0.53, 0.04, 0.125)):
            # A plane, not a rod (the critic's 13: "bent-rod canards"): broad,
            # 5 mm thin, its outer edge turned up into a fence.
            inner, outer, fence = [], [], []
            for k in range(9):
                t = k / 8
                y, z = lerp(ya, yb, t), lerp(za, zb, t ** 1.6)
                x = surf.side(y, z, s)
                if x is None:
                    continue
                w = lerp(wa, wb, t ** 0.7)
                inner.append((x - 0.012 * s, y, z))
                outer.append((x + s * w, y, z + 0.014 * t))
                fence.append((x + s * (w + 0.004), y, z + 0.014 * t + 0.012 + 0.03 * t))
            if len(inner) > 1:
                sheet(bm, [inner, outer], 0.005)
                sheet(bm, [outer, fence], 0.005, off=(-s * 0.005, 0, 0))
    new_object("DivePlanes", bm, carbon)
    # Skirts under the sills.
    bm = bmesh.new()
    for s in (-1, 1):
        box(bm, (min(s * 0.93, s * 1.098), -1.03, 0.060), (max(s * 0.93, s * 1.098), 0.86, 0.078))
        plate(bm, [(0.70, 0.078), (0.86, 0.078), (0.86, 0.20), (0.80, 0.20)], s * 1.088, s * 1.098)
    new_object("Skirts", bm, carbon)
    # Diffuser: the floor rises under the tail (the body's own); a few deep
    # strakes of different lengths divide it, the outer walls tied into the
    # bumper's cut corners.
    bm = bmesh.new()
    # (The tenth builder's helper B: straight blades, each a flat plate whose
    # foot runs level and whose top goes up into the ramp; the old ones were
    # outlines of six corners, "bent blade strakes".)
    for x, y0, ztop in ((0.70, 1.50, CUT_Z - 0.02), (0.47, 1.56, 0.325), (0.235, 1.50, 0.325), (0.0, 1.62, 0.325)):
        for s in ((-1, 1) if x else (1,)):
            yr = tail_y(x, 0.33) + 0.035
            plate(bm, [(y0, 0.058), (yr, 0.105), (yr, ztop), (yr - 0.05, ztop + 0.035), (y0, 0.092)],
                  s * x - 0.005, s * x + 0.005)
    # The tunnel's roof in carbon a little under the body's dark floor, and a
    # lip along its trailing edge under the bumper: between the blades is a
    # lit ramp with an edge, not a hole.
    xs = np.linspace(-0.70, 0.70, 15)
    end = lambda x: tail_y(x, 0.33) + 0.035
    sheet(bm, [[(x, lerp(1.50, end(x), t), lerp(0.086, 0.322, t)) for x in xs] for t in (0.0, 0.5, 1.0)], 0.006)
    sheet(bm, [[(x, end(x) - 0.05, 0.352) for x in xs], [(x, end(x) + 0.022, 0.338) for x in xs]], 0.016)
    new_object("Diffuser", bm, carbon)
    # Rear wing: two elements between endplates, hung from swan necks. Each
    # element an aerofoil's section, hollow side up (`aerofoil`); the
    # endplates 6 mm, shaped (the judge: "plank wing with thick endplates").
    wy, wz, span = 1.90, 1.165, 0.94
    main = aerofoil(0.34, 0.10, 0.16, 0.065)
    flap = aerofoil(0.16, 0.09, 0.0, 0.05, at=(0.285, 0.085), turn=32.0)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    A, B = prism(bm, [(-span, wy + y, wz + z) for y, z in main], [(span, wy + y, wz + z) for y, z in main], 0)
    NOTES["wing"] = (wy, wz, span)
    for s in (-1, 1):
        plate(bm, [(wy + y, wz + z) for y, z in ENDPLATE], s * span, s * (span + 0.006), 0)
    prism(bm, [(-span, wy + y, wz + z) for y, z in flap], [(span, wy + y, wz + z) for y, z in flap], 0)
    wing = new_object("Wing", bm, [M["Paint"]])
    sharp(wing, 40)
    bm = bmesh.new()
    box(bm, (-span, wy + 0.418, wz + 0.166), (span, wy + 0.424, wz + 0.19))          # gurney
    for s in (-1, 1):
        x = s * 0.40
        neck = [(wy - 0.27, 0.88), (wy - 0.20, 1.06), (wy - 0.11, wz + 0.07), (wy - 0.01, wz + 0.10),
                (wy + 0.14, wz + 0.09), (wy + 0.25, wz + 0.036), (wy + 0.10, wz + 0.026), (wy, wz + 0.04),
                (wy - 0.06, wz - 0.02), (wy - 0.10, 1.06), (wy - 0.08, 0.88)]
        plate(bm, neck, x - 0.013, x + 0.013)
    o = new_object("WingMounts", bm, carbon)
    sharp(o, 40)
    # Each neck's foot bolted to the deck through a plate, a saddle where it
    # meets the wing, and the fasteners of both; fasteners round the rear
    # screen and on the endplates.
    bm = bmesh.new()
    studs = bmesh.new()
    wstuds = bmesh.new()                  # the wing's own fasteners: they go with the wing (shape A)
    for s in (-1, 1):
        x = s * 0.40
        zt = max(surf.top(x, y) or 0.9 for y in (wy - 0.27, wy - 0.17, wy - 0.07))
        box(bm, (x - 0.042, wy - 0.295, zt - 0.02), (x + 0.042, wy - 0.055, zt + 0.007), 0)
        box(bm, (x - 0.034, wy - 0.03, wz + 0.02), (x + 0.034, wy + 0.27, wz + 0.041), 0)
        for dx in (-0.029, 0.029):
            for y in (wy - 0.27, wy - 0.08):
                stud(wstuds, (x + dx, y, zt + 0.007), (0, 0, 1), 0.008)
            for y in (wy + 0.0, wy + 0.12, wy + 0.24):
                stud(wstuds, (x + dx, y, wz + 0.041), (0, 0, 1), 0.007)
        for y, z in ((wy + 0.02, wz + 0.02), (wy + 0.20, wz + 0.10), (wy + 0.38, wz + 0.12), (wy + 0.20, wz - 0.08)):
            stud(wstuds, (s * (span + 0.006), y, z), (s, 0, 0), 0.008)
        for y in np.linspace(0.38, 1.12, 7):
            hit = surf.ray((s * (XR(y) - 0.082), y, 2.0), (0, 0, -1))
            if hit:
                stud(studs, hit[0], hit[1], 0.008)
    sharp(new_object("WingBrackets", bm, [M["Lamp"]]), 40)
    new_object("Fasteners", studs, [M["Fastener"]], smooth=False, keep=True)
    new_object("WingFasteners", wstuds, [M["Fastener"]], smooth=False, keep=True)
    # Mirrors (the critic's 13: "wedge mirrors on stalks"): a rounded pod, its
    # glass set in behind a rim, toed in to the driver, on an arm
    # out from the door's shoulder (a round pod on an upright pylon from
    # the wing read as "a ball on a stick" in the page: this one is broad, low
    # and held from its side).
    bm = bmesh.new()
    NS = 14
    for s in (-1, 1):
        c = Vector((s * 0.965, -1.20, 0.975))
        turn = Matrix.Translation(c) @ Matrix.Rotation(rad(-s * 12), 4, "Z")
        secs = ((-0.078, 0.012, 0.006), (-0.052, 0.060, 0.025), (-0.012, 0.088, 0.036), (0.030, 0.094, 0.039),
                (0.040, 0.088, 0.034), (0.034, 0.082, 0.029))
        rings = []
        for y, hw, hh in secs:
            ring = []
            for k in range(NS):
                a = 2 * pi * k / NS
                sq = lambda v: math.copysign(abs(v) ** 0.75, v)       # squarer than an ellipse
                ring.append(bm.verts.new(turn @ Vector((hw * sq(cos(a)), y, hh * sq(sin(a))))))
            rings.append(ring)
        for A, B in zip(rings, rings[1:]):
            for k in range(NS):
                bm.faces.new((A[k], A[(k + 1) % NS], B[(k + 1) % NS], B[k])).material_index = 0
        bm.faces.new(rings[0]).material_index = 0
        bm.faces.new(rings[-1]).material_index = 1
        # The arm, in the pod's own paint: an upright blade from the top of
        # the wing below, its foot 1.5 cm into the body, its head 2 cm up
        # into the pod. It was a carbon blade reaching in to a point found
        # by a ray at the height of the pod, which passed over the body
        # and fell back to 7 cm above the cowl: nothing held the pods,
        # which stood 5 cm over the wings (the owner, 2026-11-21: "car
        # mirrors seem to be floating").
        def top(x, y):
            hit = surf.ray((x, y, 2.0), (0, 0, -1))
            return (hit[0][2] if hit else 0.85) - 0.015
        quad = ((0.908, -1.185), (0.908, -1.105), (0.936, -1.105), (0.936, -1.185))
        foot_ = [(s * x, y, top(s * x, y)) for x, y in quad]
        head_ = [(s * (x + 0.002), y - 0.05, 0.962) for x, y in quad]
        prism(bm, foot_, head_, 0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    mirrors = new_object("Mirrors", bm, [M["Paint"], M["MirrorGlass"]])
    sharp(mirrors, 50)
    # Louvres: bonnet extractor, over the front wheels, the engine cover.
    bm = bmesh.new()
    slats(bm, surf, -0.27, 0.27, np.linspace(-1.93, -1.66, 4), nx=5, deep=0.055, rise=0.028)
    for s in (-1, 1):
        slats(bm, surf, s * 0.845, s * 1.0, np.linspace(-1.73, -1.33, 6), nx=3, deep=0.05, rise=0.008, lift=0.002)
    slats(bm, surf, lambda y: -(XR(y) - 0.115), lambda y: XR(y) - 0.115, np.linspace(1.215, 1.53, 4), nx=7,
          deep=0.085, rise=0.03)
    new_object("Louvres", bm, carbon)
    # Vanes standing in the vents behind the front wheels and the intakes ahead of the rear ones.
    bm = bmesh.new()
    for s in (-1, 1):
        for z in (0.33, 0.44, 0.55, 0.66):
            sheet(bm, [[(s * 0.935, 0.668, z), (s * 1.078, 0.692, z)], [(s * 0.95, 0.84, z + 0.012), (s * 1.07, 0.84, z + 0.012)]], 0.008)
        for z in (0.31, 0.41, 0.51, 0.61):
            sheet(bm, [[(s * 0.957, -0.957, z), (s * 1.075, -0.977, z)], [(s * 0.97, -1.03, z), (s * 1.07, -1.03, z)]], 0.008)
    new_object("DuctVanes", bm, carbon)
    # The fuel filler's cap, in its recess on the left.
    bm = bmesh.new()
    ring = lambda x, r: [(x, FILLER[0] + r * cos(a), FILLER[1] + r * sin(a)) for a in np.linspace(0, 2 * pi, 21)[:-1]]
    xs = surf.side(FILLER[0], FILLER[1], 1) or 0.94
    prism(bm, ring(xs - 0.004, 0.046), ring(xs + 0.006, 0.042))
    new_object("FuelCap", bm, [M["Reflector"]])
    # Roof scoop (the critic's 14: "a pale dome above the engine cover ...
    # reads as neither roof, scoop nor helmet"): bare carbon, square in the
    # shoulder, a lip round an open dark mouth, tapering into the roof behind.
    bm = bmesh.new()
    bm.loops.layers.uv.verify()
    I4 = Matrix.Identity(4)
    rows = []
    for y, hw, h in ((-0.34, 0.088, 0.082), (-0.10, 0.092, 0.086), (0.25, 0.080, 0.058), (0.62, 0.05, 0.012)):
        row = []
        for k in range(9):
            a = pi * k / 8
            x = hw * math.copysign(abs(cos(a)) ** 0.6, cos(a))
            zt = surf.top(x, y) or 1.2
            row.append(Vector((x, y, zt - 0.006 + h * max(sin(a), 0.0) ** 0.5)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for j in range(8):
            mid = (a[j] + a[j + 1]) / 2
            emit(bm, I4, [a[j], a[j + 1], b[j + 1], b[j]], 0, Vector((mid.x, 0, 0.05 + mid.z - a[0].z)))
    mouth = rows[0]
    mc = sum(mouth, Vector()) / len(mouth)
    lip = [mc + (p - mc) * 0.84 for p in mouth]
    throat = [p + Vector((0, 0.09, 0)) for p in lip]
    for j in range(8):
        emit(bm, I4, [mouth[j], mouth[j + 1], lip[j + 1], lip[j]], 0, (0, -1, 0))
        emit(bm, I4, [lip[j], lip[j + 1], throat[j + 1], throat[j]], 1, mc + Vector((0, 0.045, 0)) - (lip[j] + lip[j + 1]) / 2)
    emit(bm, I4, [mouth[0], lip[0], lip[8], mouth[8]], 0, (0, -1, 0))
    emit(bm, I4, throat, 1, (0, -1, 0))
    scoop = new_object("RoofScoop", bm, [M["Carbon"], M["Dark"]], smooth=False, keep=True)
    # Aerials and a wiper.
    bm = bmesh.new()
    for x, y, h in ((0.28, 0.12, 0.16), (-0.25, 0.22, 0.10)):
        zt = surf.top(x, y) or 1.19
        tube(bm, [(x, y, zt - 0.005), (x, y + 0.03, zt + h)], 0.004, 5)
        tube(bm, [(x, y - 0.012, zt - 0.004), (x, y + 0.012, zt + 0.012)], 0.012, 6)
    on = lambda x, y, up=0.012: Vector((x, y, (surf.top(x, y) or 1.0) + up))
    foot = lambda x: -1.25 + 0.3 * (abs(x) / 0.8) ** 2 + 0.06
    # The wiper (the critic's 6: "no wiper"): parked low across the driver's
    # left of the screen, under the eye's line: a boss at the cowl, an arm, a
    # blade's holder on the glass with its spine over it.
    blade = [on(x, foot(x) + 0.04 + 0.30 * (0.03 - x), 0.010) for x in np.linspace(0.03, -0.47, 6)]
    tube(bm, blade, 0.009, 4)
    tube(bm, [p + Vector((0, 0, 0.012)) for p in blade[1:-1]], 0.005, 5)
    pivot = on(0.10, foot(0.10) - 0.06, 0.0)
    tube(bm, [pivot - Vector((0, 0, 0.01)), pivot + Vector((0, 0, 0.028))], 0.017, 8)
    mid = (blade[2] + blade[3]) / 2 + Vector((0, 0, 0.014))
    tube(bm, [pivot + Vector((0, 0, 0.024)), lerp(pivot, mid, 0.5) + Vector((0, 0, 0.032)), mid], 0.0065, 5)
    new_object("Aerials", bm, [M["Dark"]])
    # The screen's sun strip, a painted band just over the glass.
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    bx, by, bw, bh = PANEL["BANNER"]
    head = lambda x: -0.445 + 0.085 * (abs(x) / 0.54) ** 2
    xs = np.linspace(-0.5, 0.5, 11)
    rows = []
    for dy in (-0.018, -0.10, -0.178):
        rows.append([bm.verts.new((x, head(x) + dy, (surf.top(x, head(x) + dy) or 1.1) + 0.0035)) for x in xs])
    for i in range(2):
        for j in range(10):
            f = bm.faces.new((rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]))
            for loop, (jj, ii) in zip(f.loops, ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i))):
                loop[uv].uv = ((bx + bw * jj / 10) / SIZE, 1 - (by + bh * ii / 2) / SIZE)
    under = [[bm.verts.new(v.co - Vector((0, 0, 0.008))) for v in row] for row in rows]
    for i in range(2):                    # its under face, for the driver's eye
        for j in range(10):
            f = bm.faces.new((under[i][j], under[i][j + 1], under[i + 1][j + 1], under[i + 1][j]))
            f.material_index = 1          # dark from inside: the banner is not read back to front
            for loop, (jj, ii) in zip(f.loops, ((j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1))):
                loop[uv].uv = ((bx + bw * jj / 10) / SIZE, 1 - (by + bh * ii / 2) / SIZE)
    new_object("SunStrip", bm, [M["Paint"], M["Interior"]], keep=True)
    # Tow loops, front and rear.
    bm = bmesh.new()
    for c, n in ((Vector((0.52, nose_y(0.52) - 0.03, 0.20)), Vector((0, -1, 0))), (Vector((-0.58, tail_y(0.58, 0.39) + 0.02, 0.39)), Vector((0, 1, 0)))):
        # A loop of 6 mm bar (the critic's 13: "fat tow hooks").
        pts = [c + Vector((0.030 * cos(a), 0, 0.030 * sin(a))) + n * 0.03 for a in np.linspace(0, 2 * pi, 17)]
        tube(bm, pts, 0.0045, 6)
        tube(bm, [c - n * 0.06, c + n * 0.03 - Vector((0, 0, 0.030))], 0.0045, 6)
    new_object("TowHooks", bm, [M["Tow"]])
    return wing, mirrors, scoop


# Lamps, faces and the cabin.

def inset(poly, t):
    """A convex outline (anticlockwise) moved in by t."""
    n = len(poly)
    lines = []
    for k in range(n):
        (x0, z0), (x1, z1) = poly[k], poly[(k + 1) % n]
        dx, dz = x1 - x0, z1 - z0
        L = math.hypot(dx, dz)
        lines.append(((x0 - dz / L * t, z0 + dx / L * t), (dx, dz)))
    out = []
    for k in range(n):
        (p, d), (q, e) = lines[k - 1], lines[k]
        u = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / (d[0] * e[1] - d[1] * e[0])
        out.append((p[0] + d[0] * u, p[1] + d[1] * u))
    return out


def dense(poly, counts):
    """The outline with each edge in `counts[k]` pieces, so that a part
    laid on the tail's curve follows it."""
    out = []
    for k, n in enumerate(counts):
        a, b = poly[k], poly[(k + 1) % len(poly)]
        out += [(lerp(a[0], b[0], j / n), lerp(a[1], b[1], j / n)) for j in range(n)]
    return out


def face(bm, pts, mat, toward):
    """A face of its own corners, turned to look the way `toward` points."""
    f = bm.faces.new([bm.verts.new(p) for p in pts])
    f.material_index = mat
    f.normal_update()
    if f.normal.dot(Vector(toward)) < 0:
        f.normal_flip()
    return f


def stud(bm, p, n, r=0.009, h=0.003, mat=0):
    """A quarter-turn fastener's head: a low cone on a panel."""
    p, n = Vector(p), Vector(n).normalized()
    u = n.cross(Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))).normalized()
    v = n.cross(u)
    foot = [bm.verts.new(p + (u * cos(a) + v * sin(a)) * r - n * 0.001) for a in np.linspace(0, 2 * pi, 9)[:-1]]
    head = [bm.verts.new(p + (u * cos(a) + v * sin(a)) * r * 0.62 + n * h) for a in np.linspace(0, 2 * pi, 9)[:-1]]
    for k in range(8):
        bm.faces.new((foot[k], foot[(k + 1) % 8], head[(k + 1) % 8], head[k])).material_index = mat
    bm.faces.new(head).material_index = mat


# ---------------------------------------------------------------------------
# The tail's parts with depth (V12's third try, 2026-11-20; docs/MAKING_ASSETS.md,
# "A race car, from behind", "Depth first"). Each hard part is made in a space
# of its own from straight sections (u across, v up, w out toward whoever
# follows the car) and then set in place whole by one matrix: nothing is bent
# onto the hull. Every face made by `emit` has corners of its own, so a
# chamfer keeps its own normal and a line of light runs along it.

MESH_IN = 0.075                           # the mesh stands this far in from the tail's rearmost point
BAY = (0.445, 0.521, 0.786, 0.42)         # the bay behind it: half its width, floor, roof, how far in
SHIELD = (0.275, 0.078)                   # the heat shield round the pipes: half its width and height
LAMP_IN, LAMP_OUT, LAMP_Z, LAMP_RAKE = 0.462, 0.915, 0.715, 8.0   # a lamp unit: from, to (|x|), height, lean in degrees


def emit(bm, T, pts, mat, toward, uvs=None):
    """A face of its own corners, given in a part's space, set in the car by
    T (which may mirror), turned to look the way `toward` points."""
    vs = [bm.verts.new(T @ Vector(p)) for p in pts]
    f = bm.faces.new(vs)
    f.material_index = mat
    f.normal_update()
    if f.normal.dot(T.to_3x3() @ Vector(toward)) < 0:
        f.normal_flip()
    layer = bm.loops.layers.uv.active
    if uvs is not None and layer is not None:
        by = dict(zip(vs, uvs))
        for l in f.loops:
            l[layer].uv = by[l.vert]
    return f


def span(poly, v):
    """Where a level line crosses an outline: its least and greatest u."""
    us = []
    for k in range(len(poly)):
        (u0, v0), (u1, v1) = poly[k], poly[(k + 1) % len(poly)]
        if (v0 - v) * (v1 - v) <= 0 and abs(v1 - v0) > 1e-9:
            us.append(u0 + (u1 - u0) * (v - v0) / (v1 - v0))
    return min(us), max(us)


def lamp_space(s, rake=LAMP_RAKE, back=0.0):
    """A lamp unit's own space set on the tail: u along the chord of the
    tail's curve between the unit's ends, v up, w out of the lamp, leaning
    `rake` degrees with the tail. Returns the matrix and half the chord."""
    a = Vector((LAMP_IN, tail_y(LAMP_IN, LAMP_Z), LAMP_Z))
    b = Vector((LAMP_OUT, tail_y(LAMP_OUT, LAMP_Z), LAMP_Z))
    u = (b - a).normalized()
    w = Vector((-u.y, u.x, 0.0))
    v = Vector((0.0, 0.0, 1.0))
    c, sn = cos(rad(rake)), sin(rad(rake))
    v, w = v * c - w * sn, w * c + v * sn
    o = (a + b) / 2 - w * back
    T = Matrix(((u.x, v.x, w.x, o.x), (u.y, v.y, w.y, o.y), (u.z, v.z, w.z, o.z), (0, 0, 0, 1)))
    if s < 0:
        T = Matrix.Diagonal((-1, 1, 1, 1)) @ T
    return T, (b - a).length / 2


def lattice(bm, T, wide, high, pitch=0.018, bar=0.004, proud=0.0022, slope=35.0, mat=0, hole=None):
    """An expanded-metal mesh in a part's own (u, v) plane, looking along
    +w: two families of straight bars, each bar a ridge of two faces (one
    looks up and catches the sky, one down), the second family a little
    behind the first as a woven wire is. `hole` (u0, u1, v0, v1) is left open."""
    hw, hh = wide / 2, high / 2
    for fam, ang in enumerate((slope, -slope)):
        d = Vector((cos(rad(ang)), sin(rad(ang)), 0.0))
        n = Vector((-d.y, d.x, 0.0))
        reach = hw * abs(n.x) + hh * abs(n.y)
        k = -int(reach / pitch) - 1
        while k * pitch <= reach:
            c = n * (k * pitch + (pitch / 2 if fam else 0.0))
            k += 1
            t0, t1 = -1e9, 1e9
            for o, dd, lim in ((c.x, d.x, hw), (c.y, d.y, hh)):
                lo, hi = sorted(((-lim - o) / dd, (lim - o) / dd))
                t0, t1 = max(t0, lo), min(t1, hi)
            runs = [(t0, t1)]
            if hole is not None:                # the part of the bar inside the hole is left out
                a0, a1 = -1e9, 1e9
                for o, dd, lo_, hi_ in ((c.x, d.x, hole[0], hole[1]), (c.y, d.y, hole[2], hole[3])):
                    lo, hi = sorted(((lo_ - o) / dd, (hi_ - o) / dd))
                    a0, a1 = max(a0, lo), min(a1, hi)
                if a1 > a0:
                    runs = [(t0, min(t1, a0)), (max(t0, a1), t1)]
            z, r, h = Vector((0, 0, -0.0015 * fam)), Vector((0, 0, proud)), n * (bar / 2)
            for t0, t1 in runs:
                if t1 - t0 < 0.006:
                    continue
                p0, p1 = c + d * t0 + z, c + d * t1 + z
                emit(bm, T, [p0 - h, p0 + r, p1 + r, p1 - h], mat, -n + Vector((0, 0, 1)))
                emit(bm, T, [p0 + h, p0 + r, p1 + r, p1 + h], mat, n + Vector((0, 0, 1)))


def tail_mesh(M):
    """The mesh across the band: a flat panel between the lamps and one
    under each lamp, turned with the tail's corner."""
    bm = bmesh.new()
    zc, high = (BAND_Z[0] + BAND_Z[1]) / 2, BAND_Z[1] - BAND_Z[0] - 0.004
    T = Matrix(((1, 0, 0, 0), (0, 0, 1, Y_TAIL - MESH_IN), (0, 1, 0, zc), (0, 0, 0, 1)))
    lattice(bm, T, 0.90, high, hole=(-SHIELD[0] + 0.006, SHIELD[0] - 0.006,
                                     PIPE_Z - SHIELD[1] + 0.006 - zc, PIPE_Z + SHIELD[1] - 0.006 - zc))
    for s in (1, -1):
        T, h = lamp_space(s, rake=0.0, back=0.045)
        lattice(bm, T @ Matrix.Translation((0.0135, zc - LAMP_Z, 0.0)), 0.521, high)
    new_object("TailMesh", bm, [M["MeshWire"]], smooth=False, keep=True)


def tail_lamps(M):
    """The two lamp units, each built from the inside out in its own space:
    a housing 6 cm deep with dark walls and back, a bezel chamfered on both
    its edges, the light guide (the tail lamp) a ledge under the lens, a
    chrome rim, a red bowl and back plate that take the blocks' glow, the brake lamp's five blocks standing 3 cm off it with
    chrome fins between, an amber block, and a domed lens with a chamfered
    rim over the opening."""
    bm, lens = bmesh.new(), bmesh.new()
    bm.loops.layers.uv.verify()
    HOUSE, WALL, CHROME, BRAKE, GUIDE, AMBER, BOWL = range(7)
    BACK = -0.058
    for s in (1, -1):
        T, h = lamp_space(s)
        P = [(-0.205, -0.060), (h, -0.060), (h, 0.060), (-0.164, 0.060), (-h, 0.0)]     # the arrowed outline, as before
        sag = lambda u: 0.012 * (1 - min(1.0, (u / h) ** 2))      # the face follows a clean arc through the tail's curve
        counts = (8, 2, 8, 2, 2)

        def loop(t, w, arc=True, P=P, sag=sag, counts=counts):
            return [(u, v, w + (sag(u) if arc else 0.0)) for u, v in dense(inset(P, t), counts)]

        def ring(A, B, mat, kr, kw, to=bm, T=T):
            n = len(A)
            for k in range(n):
                q = [A[k], A[(k + 1) % n], B[(k + 1) % n], B[k]]
                cu, cv = sum(p[0] for p in q) / 4 - 0.02, sum(p[1] for p in q) / 4
                L = math.hypot(cu, cv) or 1.0
                emit(to, T, q, mat(cu, cv) if callable(mat) else mat, (kr * cu / L, kr * cv / L, kw))

        def cell(u0, u1, v0, v1, w0, w1, mat, lit=False, T=T):
            c = [(u, v, w) for w in (w0, w1) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
            mid = Vector(((u0 + u1) / 2, (v0 + v1) / 2, (w0 + w1) / 2))
            for q in ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
                pts = [c[i] for i in q]
                uv = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)] if q[0] == 4 else [(0.02, 0.02)] * 4
                emit(bm, T, pts, mat, sum((Vector(p) for p in pts), Vector()) / 4 - mid, uv if lit else None)

        a, b, c, d = loop(-0.004, 0.002), loop(0.0, 0.006), loop(0.006, 0.006), loop(0.010, 0.002)
        ring(loop(-0.004, -0.062), a, HOUSE, 1, 0)        # the unit's outside, standing in the band
        ring(a, b, HOUSE, 1, 1)                           # the bezel: a chamfer, a land, a chamfer down to the lens's seat
        ring(b, c, HOUSE, 0, 1)
        ring(c, d, HOUSE, -1, 1)
        g0, g1 = loop(0.012, -0.016, arc=False), loop(0.020, -0.016, arc=False)
        ring(d, g0, WALL, -1, 0.15)                       # a short dark wall under the lens
        ring(g0, g1, GUIDE, 0, 1)                         # the light guide (the tail lamp): a ledge running round the unit
        ring(g1, loop(0.020, -0.019, arc=False), GUIDE, -1, 0)
        e = loop(0.040, BACK, arc=False)
        r0, r1 = loop(0.020, -0.019, arc=False), loop(0.024, -0.019, arc=False)
        ring(r0, r1, BOWL, 0, 1)                          # a chrome rim, then the bowl: red, taking the blocks' glow,
        for k in range(len(e)):                           # brightest by the back plate and falling off toward the rim
            q = [r1[k], r1[(k + 1) % len(e)], e[(k + 1) % len(e)], e[k]]
            cu, cv = sum(p[0] for p in q) / 4 - 0.02, sum(p[1] for p in q) / 4
            L = math.hypot(cu, cv) or 1.0
            emit(bm, T, q, BRAKE, (-cu / L, -cv / L, 0.5), [(0.985, 0.5), (0.985, 0.5), (0.90, 0.5), (0.90, 0.5)])
        dim = [(0.925, 0.5)] * 3                          # the back plate takes the blocks' glow: the dim skirt of their picture
        for k in range(len(e)):
            emit(bm, T, [(0.02, 0.0, BACK), e[k], e[(k + 1) % len(e)]], BRAKE, (0, 0, 1), dim)
        for k in range(5):                                # the brake lamp's blocks, and the fins between them
            u = -0.101 + 0.0675 * k
            cell(u - 0.022, u + 0.022, -0.016, 0.016, BACK, -0.028, BRAKE, lit=True)
            if k:
                cell(u - 0.0358, u - 0.0318, -0.019, 0.019, BACK, -0.033, CHROME)
        cell(-0.163, -0.139, -0.012, 0.012, BACK, -0.036, AMBER)

        # The lens: a dome whose crest is a third of the way up, so that most of
        # it leans back and mirrors the sky; its rim a chamfer of its own.
        Lp = inset(P, 0.014)
        vmin, vmax = Lp[0][1] + 1e-5, Lp[2][1] - 1e-5
        NU, NV, crest = 10, 8, 0.33
        grid = []
        for j in range(NV + 1):
            t = j / NV
            v = lerp(vmin, vmax, t)
            us = span(Lp, v)
            tt = (t - crest) / (1 - crest) if t > crest else (crest - t) / crest
            row = []
            for i in range(NU + 1):
                u = lerp(us[0], us[1], i / NU)
                bulge = 0.016 * (1 - tt * tt) * (1 - (2 * i / NU - 1) ** 2)
                row.append(lens.verts.new(T @ Vector((u, v, 0.005 + sag(u) + bulge))))
            grid.append(row)
        made = [lens.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
                for j in range(NV) for i in range(NU)]
        for f in made:
            f.normal_update()
        if made[len(made) // 2].normal.dot(T.to_3x3() @ Vector((0, 0, 1))) < 0:
            bmesh.ops.reverse_faces(lens, faces=made)
        ring(loop(0.010, 0.002), loop(0.014, 0.005), 0, 1, 1, to=lens)
    new_object("RearLamps", bm, [M["Lamp"], M["LampWall"], M["Reflector"], M["Brakelight"], M["Taillens"], M["Indicator"],
                                 M["ReflectorLit"]],
               smooth=False, keep=True)
    new_object("RearLampLens", lens, [M["LampLens"]], keep=True)


def tail_bay(M):
    """What stands in the bay behind the mesh, and what comes out through
    it: two pipes with length (heat-stained outside, sooted and dark
    inside, a chamfered lip) from a silencer lying across the car, through
    two round cut-outs in a heat shield set in the mesh's plane; a
    cross-member and two braces. Returns the cross-member's y."""
    Y = Y_TAIL
    # The pipes: straight, turned about their own axis.
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    yt, n = Y - 0.016, 24
    strips = [((-0.34, 0.050), (-0.004, 0.050), 0, (0, 1), (1.0, 0.012)),
              ((-0.004, 0.050), (0.0, 0.0465), 0, (1, 1), (0.012, 0.0)),
              ((0.0, 0.0465), (0.0, 0.0445), 0, (1, 0), (0.0, 0.0)),
              ((0.0, 0.0445), (-0.003, 0.043), 1, (1, -1), (0.0, 0.012)),
              ((-0.003, 0.043), (-0.26, 0.043), 1, (0, -1), (0.012, 1.0)),
              ((-0.26, 0.043), (-0.26, 0.0), 1, (1, 0), (1.0, 1.0))]
    for x in (-0.12, 0.12):
        at = lambda dy, r, k: (x + r * cos(2 * pi * k / n), yt + dy, PIPE_Z + r * sin(2 * pi * k / n))
        for p0, p1, mat, (ny, nr), (v0, v1) in strips:
            A = [bm.verts.new(at(*p0, k)) for k in range(n)]
            B = [bm.verts.new(at(*p1, k)) for k in range(n)] if p1[1] > 0 else [bm.verts.new(at(*p1, 0))] * n
            for k in range(n):
                vs = (A[k], A[(k + 1) % n], B[(k + 1) % n], B[k]) if p1[1] > 0 else (A[k], A[(k + 1) % n], B[0])
                f = bm.faces.new(vs)
                f.material_index = mat
                f.normal_update()
                am = 2 * pi * (k + 0.5) / n
                if f.normal.dot(Vector((nr * cos(am), ny, nr * sin(am)))) < 0:
                    f.normal_flip()
                for l in f.loops:
                    l[uv].uv = (0.5, v0 if l.vert in A else v1)
    sharp(new_object("Exhausts", bm, [M["ExhaustPipe"], M["ExhaustBore"]], keep=True), 30)

    # The heat shield, in the mesh's plane: each half laid out round its own
    # hole, so the cut-outs are true circles with a rolled edge and a sleeve.
    sh = bmesh.new()
    yp = Y - MESH_IN + 0.004
    (HW, HH), HR, RH = SHIELD, 0.04, 0.064

    def inside(x, z):
        if x < 0 or x > HW or abs(z) > HH:
            return False
        cx, cz = x - (HW - HR), abs(z) - (HH - HR)
        return not (cx > 0 and cz > 0 and math.hypot(cx, cz) > HR)

    angs = sorted(set(np.linspace(0, 2 * pi, 33)[:-1].tolist() + [math.atan2(sz * HH, -0.12) % (2 * pi) for sz in (1, -1)]))
    edge = []
    for a in angs:
        lo, hi = 0.0, 0.6
        for _ in range(40):
            mid = (lo + hi) / 2
            if inside(0.12 + cos(a) * mid, sin(a) * mid):
                lo = mid
            else:
                hi = mid
        edge.append((0.12 + cos(a) * lo, sin(a) * lo))
    m = len(angs)
    norm = []
    for k in range(m):
        if edge[k][0] < 1e-4:
            norm.append((0.0, 1.0 if edge[k][1] > 0 else -1.0))
            continue
        tx, tz = edge[(k + 1) % m][0] - edge[k - 1][0], edge[(k + 1) % m][1] - edge[k - 1][1]
        L = math.hypot(tx, tz)
        nx, nz = tz / L, -tx / L
        if nx * (edge[k][0] - 0.12) + nz * edge[k][1] < 0:
            nx, nz = -nx, -nz
        norm.append((nx, nz))
    for s in (1, -1):
        T = Matrix(((s, 0, 0, 0), (0, 0, 1, yp), (0, 1, 0, PIPE_Z), (0, 0, 0, 1)))
        hole = lambda k, r, w: (0.12 + cos(angs[k]) * r, sin(angs[k]) * r, w)
        out = lambda k, t, w: (edge[k][0] + norm[k][0] * t, edge[k][1] + norm[k][1] * t, w)
        for k in range(m):
            j = (k + 1) % m
            am = (angs[k] + (angs[j] if j else 2 * pi)) / 2
            rad_in = (-cos(am), -sin(am))
            emit(sh, T, [hole(k, RH + 0.004, 0), hole(j, RH + 0.004, 0), out(j, 0, 0), out(k, 0, 0)], 0, (0, 0, 1))
            emit(sh, T, [hole(k, RH + 0.004, 0), hole(j, RH + 0.004, 0), hole(j, RH, -0.004), hole(k, RH, -0.004)], 0, (*rad_in, 1))
            emit(sh, T, [hole(k, RH, -0.004), hole(j, RH, -0.004), hole(j, RH, -0.032), hole(k, RH, -0.032)], 0, (*rad_in, 0))
            if edge[k][0] > 1e-4 or edge[j][0] > 1e-4:          # not along the middle, where the halves meet
                nm = (norm[k][0] + norm[j][0], norm[k][1] + norm[j][1])
                emit(sh, T, [out(k, 0, 0), out(j, 0, 0), out(j, 0.004, -0.004), out(k, 0.004, -0.004)], 0, (*nm, 2))
                emit(sh, T, [out(k, 0.004, -0.004), out(j, 0.004, -0.004), out(j, 0.004, -0.018), out(k, 0.004, -0.018)], 0, (*nm, 0))
    for x, z in ((-0.235, 0.05), (0.235, 0.05), (-0.235, -0.05), (0.235, -0.05), (0.0, 0.062), (0.0, -0.062)):
        stud(sh, (x, yp, PIPE_Z + z), (0, 1, 0), r=0.008, mat=1)
    new_object("ExhaustShield", sh, [M["HeatShield"], M["Fastener"]], smooth=False, keep=True)

    # Behind: the silencer across the car with two straps, the cross-member, two braces.
    sm = bmesh.new()
    lathe(sm, [(0.385, 0.0), (0.385, 0.05), (0.36, 0.078), (-0.36, 0.078), (-0.385, 0.05), (-0.385, 0.0)], n=20, mat=0,
          uv=([0.5] * 6, 1))
    for x in (-0.25, 0.25):
        lathe(sm, [(x + 0.0125, 0.070), (x + 0.0125, 0.082), (x - 0.0125, 0.082), (x - 0.0125, 0.070)], n=20, mat=1)
    bmesh.ops.translate(sm, verts=sm.verts[:], vec=(0, Y - 0.335, PIPE_Z))
    sharp(new_object("Silencer", sm, [M["Silencer"], M["Subframe"]], keep=True), 30)
    fm = bmesh.new()
    yc = Y - 0.21
    tube(fm, [(-0.44, yc, 0.752), (0.44, yc, 0.752)], 0.018, n=10)
    for s in (-1, 1):
        tube(fm, [(s * 0.41, yc, 0.745), (s * 0.20, yc - 0.03, 0.548)], 0.013, n=8)
    new_object("TailSubframe", fm, [M["Subframe"]])
    return yc


def build_tail(M, S0):
    """The tail as the chase view sees it, each part made as the games make
    it (docs/MAKING_ASSETS.md, "A race car, from behind"): a band cut across
    the body with a carbon frame round its edge and a wire mesh standing in
    it; lamp units built from the inside out (a housing, chrome walls, a
    light-guide blade that is the tail lamp, a row of blocks that is the
    brake lamp, an amber block, a lens over all); the pipes in a heat
    shield; the maker's plate; a rain lamp of dots; fasteners along the
    panels' edges. `S0` is the body before the band was cut."""
    def on(x, z, proud=0.0):
        y = S0.back(x, z)
        return Vector((x, (y if y is not None and y > 1.6 else tail_y(x, z)) + proud, z))

    # The frame: a lip standing 5 mm proud round the opening, turned in.
    X, r = BAND_X - BAND_R, BAND_R
    loop = [(x, BAND_Z[0], 0.0, -1.0) for x in np.linspace(-X, X, 25)[:-1]]
    for cx, cz, a0 in ((X, BAND_Z[0] + r, -90), (X, BAND_Z[1] - r, 0), (-X, BAND_Z[1] - r, 90), (-X, BAND_Z[0] + r, 180)):
        loop += [(cx + r * cos(rad(a0 + a)), cz + r * sin(rad(a0 + a)), cos(rad(a0 + a)), sin(rad(a0 + a))) for a in (0, 18, 36, 54, 72)]
        if a0 == -90:
            loop += [(X + r, z, 1.0, 0.0) for z in np.linspace(BAND_Z[0] + r, BAND_Z[1] - r, 4)[:-1]]
        elif a0 == 0:
            loop += [(x, BAND_Z[1], 0.0, 1.0) for x in np.linspace(X, -X, 25)[:-1]]
        elif a0 == 90:
            loop += [(-X - r, z, -1.0, 0.0) for z in np.linspace(BAND_Z[1] - r, BAND_Z[0] + r, 4)[:-1]]
    bm = bmesh.new()
    rows = []
    for x, z, nx, nz in loop:
        rows.append([bm.verts.new(on(x + nx * t, z + nz * t, p)) for t, p in ((0.014, -0.0005), (0.008, 0.0055), (-0.002, 0.0055),
                                                                              (-0.0065, 0.001), (-0.0065, -0.04))])
    n = len(rows)
    for k in range(n):
        A, B = rows[k], rows[(k + 1) % n]
        for j in range(4):
            bm.faces.new((A[j], B[j], B[j + 1], A[j + 1]))
    bm.normal_update()
    flat = [f for f in bm.faces if abs(f.normal.y) > 0.9]
    if sum(f.normal.y for f in flat) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    sharp(new_object("TailFrame", bm, [M["Carbon"]], keep=True), 30)

    # The mesh, the lamp units, the pipes and what stands behind them: each
    # made with depth in its own space (above).
    tail_mesh(M)
    tail_lamps(M)
    yc = tail_bay(M)

    # The maker's plate over the pipes, on two stays from the cross-member.
    bm = bmesh.new()
    px, pz = PLATE
    yp = tail_y(0, pz) - 0.022
    box(bm, (px - 0.115, yp - 0.006, pz - 0.034), (px + 0.115, yp, pz + 0.034), 0)
    plate_o = new_object("TailPlate", bm, [M["Paint"]], smooth=False)
    bm = bmesh.new()
    for x in (-0.08, 0.08):
        tube(bm, [(px + x, yc, pz), (px + x, yp - 0.006, pz)], 0.006, n=6)
    new_object("TailPlateStays", bm, [M["Subframe"]])

    # The rain lamp: a housing with two columns of dots.
    bm = bmesh.new()
    yr = tail_y(0, 0.40)
    box(bm, (-0.030, yr - 0.02, 0.352), (0.030, yr + 0.006, 0.452), 1)
    for x in (-0.012, 0.012):
        for z in np.linspace(0.368, 0.436, 5):
            box(bm, (x - 0.008, yr + 0.006, z - 0.006), (x + 0.008, yr + 0.010, z + 0.006), 0)
    slope = (tail_y(0, 0.452) - tail_y(0, 0.352)) / 0.10          # it leans with the bumper, which tucks under here
    bmesh.ops.rotate(bm, verts=bm.verts[:], cent=(0, yr, 0.402), matrix=Matrix.Rotation(-math.atan(slope), 3, "X"))
    new_object("RainLight", bm, [M["Rainlight"], M["Lamp"]], smooth=False)

    # Fasteners: along the band's upper and lower edge, and down the tail's corners.
    bm = bmesh.new()
    for z in (BAND_Z[1] + 0.03, BAND_Z[0] - 0.014):
        for x in np.linspace(-0.84, 0.84, 9):
            if abs(x) < 0.05 and z < BAND_Z[0]:
                continue
            hit = S0.ray((x, 3.0, z), (0, -1, 0))
            if hit:
                stud(bm, hit[0], hit[1])
    new_object("TailFasteners", bm, [M["Fastener"]], smooth=False, keep=True)
    return plate_o


# ---------------------------------------------------------------------------
# Three shapes of car from one body (the tenth builder's helper B; V12's
# critic: "eight cars are one body recoloured"). What differs between them
# hangs from three nodes, ShapeA, ShapeB, ShapeC; the page gives each car
# one of them and removes the other two (`app/src/game.rs`, `shapes`).
#   A  the high wing on swan necks, a roof scoop, lamp units of five blocks
#   B  no wing: a ducktail right across the tail and a fin down the engine
#      cover from the roof; one lit bar the tail's whole width
#   C  a low wing far back, carried on plates from the body's corners; a
#      clean roof; two round lamps a side
# The body, cabin, wheels, mesh, pipes and diffuser are the same for all.
SHAPE_OF = {"A": ("Wing", "WingMounts", "WingBrackets", "WingFasteners", "RoofScoop", "RearLamps", "RearLampLens")}
WING_C = (1.985, 1.035, 0.95)             # the low wing: its leading edge along the car, its height, half its span


def outward(bm, toward):
    """Faces made consistent, then turned so that most look along `toward`
    where they can (an open shell's guess can go either way)."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    t = Vector(toward)
    if sum(f.normal.dot(t) * f.calc_area() for f in bm.faces if f.normal.dot(t) > 0.5) < \
            sum(-f.normal.dot(t) * f.calc_area() for f in bm.faces if f.normal.dot(t) < -0.5):
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])


def blank_panels(M, name):
    """Carbon panels standing in the band where shape A's lamp units are."""
    bm = bmesh.new()
    for s in (1, -1):
        T, h = lamp_space(s)
        emit(bm, T, [(-h + 0.01, -0.072, -0.028), (h + 0.02, -0.072, -0.028), (h + 0.02, 0.066, -0.028), (-h + 0.01, 0.066, -0.028)],
             0, (0, 0, 1))
    return new_object(name, bm, [M["Carbon"]], smooth=False, keep=True)


# The road's sheet lies this far over the car's own ground: at 3.5 cm the
# part of it nearest the car was under the page's road (the car stands a
# little low and nose down on its springs) and only its far end showed.
ROAD_SPILL_Z = 0.10
SPILL_RINGS = ((0.0, 1.0), (0.03, 0.55), (0.075, 0.24), (0.14, 0.07), (0.24, 0.0))   # how far from a lamp's edge, how bright


def lamp_spill(M, S0, letter, outlines):
    """What a shape's rear lamps throw on the tail round them and on the
    road behind (V12's critic: "no bloom, no spill on body or road"), as two
    sheets the page lights with the brake and adds to what is behind them
    (`effects.rs`, `lamps`): no light, no pass. `outlines`: each lit
    figure's edge as points (x, z) on the tail. The first sheet is rings
    round each figure, laid 6 mm proud of the body as it was before the
    band was cut and, inside the band, just before the mesh; the second
    lies on the ground behind the car, lit as a lamp at that height
    looking back would light it. A corner's first coordinate is how bright."""
    planes = [lamp_space(sd, rake=0.0, back=0.045)[0] for sd in (1, -1)]

    def place(x, z):
        ax = abs(x)
        z0, z1 = band_edges(min(ax, BAND_X))
        if ax < BAND_X - 0.012 and z0 + 0.012 < z < z1 - 0.012:
            if ax <= 0.45:
                return Vector((x, Y_TAIL - MESH_IN + 0.006, z))
            T = planes[0 if x > 0 else 1]
            o, w = T.translation, T.col[2]
            return Vector((x, o.y - (x - o.x) * w.x / w.y + 0.006, z))
        y = S0.back(x, z)
        return Vector((x, y + 0.006, z)) if y is not None and y > TAIL_FROM else None

    def quad(bm, uv, q, toward):
        vs = [bm.verts.new(p) for p, g in q]
        f = bm.faces.new(vs)
        f.normal_update()
        if f.normal.dot(Vector(toward)) < 0:
            f.normal_flip()
        by = dict(zip(vs, (g for p, g in q)))
        for l in f.loops:
            l[uv].uv = (0.02 + 0.96 * by[l.vert], 0.5)

    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    lamps = []
    for pts in outlines:
        n = len(pts)
        cx, cz = sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n
        around = sum(math.hypot(pts[k][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1]) for k in range(n))
        lamps += [(x, tail_y(x, z), z, around / n) for x, z in pts]
        rows = []
        for k in range(n):
            (x0, z0), (x1, z1) = pts[k - 1], pts[(k + 1) % n]
            L = math.hypot(x1 - x0, z1 - z0)
            nx, nz = (z1 - z0) / L, -(x1 - x0) / L
            if nx * (pts[k][0] - cx) + nz * (pts[k][1] - cz) < 0:
                nx, nz = -nx, -nz
            rows.append([(place(pts[k][0] + nx * d, pts[k][1] + nz * d), g) for d, g in SPILL_RINGS])
        for k in range(n):
            A, B = rows[k], rows[(k + 1) % n]
            for j in range(len(SPILL_RINGS) - 1):
                q = [A[j], B[j], B[j + 1], A[j + 1]]
                if all(p is not None for p, g in q):
                    quad(bm, uv, q, (0, 1, 0))
    on_tail = new_object("LampSpill" + letter, bm, [M["LampSpill"]], smooth=False, keep=True)

    def lit(x, y):
        g = 0.0
        for sx, sy, sz, w in lamps:
            dy = y - sy
            if dy > 0:
                g += w * dy * sz / ((x - sx) ** 2 + dy * dy + sz * sz) ** 2
        return g * (1 - sstep((abs(x) - 1.2) / 0.7)) * (1 - sstep((y - 3.4) / 1.3))

    xs, ys = np.linspace(-1.9, 1.9, 12), np.linspace(1.75, 4.7, 10)
    G = [[lit(x, y) for y in ys] for x in xs]
    most = max(max(r) for r in G)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            q = [(Vector((xs[a], ys[b], ROAD_SPILL_Z)), G[a][b] / most) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
            if any(g > 0.004 for p, g in q):
                quad(bm, uv, q, (0, 0, 1))
    on_road = new_object("RoadSpill" + letter, bm, [M["RoadSpill"]], smooth=False, keep=True)
    return [on_tail, on_road]


def spill_outlines(letter):
    """The edge of each lit figure of a shape's rear lamps, on the tail."""
    out = []
    if letter == "B":
        return [[(x, 0.742) for x in np.linspace(-0.91, 0.91, 27)] + [(x, 0.794) for x in np.linspace(0.91, -0.91, 27)]]
    for sd in (1, -1):
        T, h = lamp_space(sd)
        if letter == "A":
            P = dense([(-0.205, -0.060), (h, -0.060), (h, 0.060), (-0.164, 0.060), (-h, 0.0)], (7, 2, 7, 2, 2))
            out.append([((T @ Vector((u, v, 0.0))).x, (T @ Vector((u, v, 0.0))).z) for u, v in P])
        else:
            for c in (-0.105, 0.105):
                ring = [T @ Vector((c + 0.058 * cos(2 * pi * k / 14), 0.058 * sin(2 * pi * k / 14), 0.0)) for k in range(14)]
                out.append([(p.x, p.z) for p in ring])
    return out


def kit_b(M, S0, surf):
    """Shape B: a ducktail, a fin, a lit bar."""
    made = []
    # The ducktail: the deck swept up to a lip 12 cm above it and 7 cm
    # behind the tail's face, right across the car.
    bm = bmesh.new()
    rows = []
    for x in np.linspace(-0.955, 0.955, 25):
        e = (abs(x) / 0.955) ** 2
        y1 = tail_y(x, 0.93) + 0.075 - 0.02 * e
        y0 = y1 - 0.44
        lip = 1.052 - 0.022 * e
        row = []
        for t in (0.0, 0.3, 0.55, 0.78, 0.93, 1.0):
            y = lerp(y0, y1, t)
            z0 = (surf.top(x, y0) or 0.93)
            z = lerp(z0 - 0.004, lip, t ** 2.3)
            under = surf.top(x, y)
            row.append((x, y, max(z, under + 0.002) if under is not None and t < 0.9 else z))
        row.append((x, y1 + 0.004, lip - 0.014))
        row.append((x, (surf.back(x, 0.86) or tail_y(x, 0.86)) - 0.006, 0.86))
        rows.append([bm.verts.new(p) for p in row])
    for a, b in zip(rows, rows[1:]):
        for j in range(len(a) - 1):
            bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    bm.faces.new(rows[0])
    bm.faces.new(rows[-1][::-1])
    outward(bm, (0, 0, 1))
    duck = new_object("Ducktail", bm, [M["Paint"]], keep=True)
    sharp(duck, 40)
    made.append(duck)
    # The fin: a thin sail from the roof's end to the tail, its top near level.
    bm = bmesh.new()
    top = [(0.38, ZCR(0.38) - 0.012), (0.60, 1.196), (0.95, 1.212), (1.55, 1.196), (1.93, 1.150), (2.05, 1.085), (2.075, 0.99)]
    foot = [(y, ZCR(min(y, 2.0)) - 0.035) for y in (1.95, 1.6, 1.2, 0.8, 0.5)]
    plate(bm, top + foot, -0.007, 0.007)
    outward(bm, (1, 0, 0))
    fin = new_object("Fin", bm, [M["Paint"]], keep=True)
    sharp(fin, 40)
    made.append(fin)
    # The lamp: one strip the band's whole width (the tail lamp) over a row
    # of long blocks (the brake lamp, each with its hot middle), in a dark
    # channel; the maker's plate stands before its middle.
    bm = bmesh.new()
    bm.loops.layers.uv.verify()
    I = Matrix.Identity(4)
    at = lambda x, z, d: (x, tail_y(x, z) - d, z)
    xs = np.linspace(-0.90, 0.90, 37)
    for a, b in zip(xs, xs[1:]):
        emit(bm, I, [at(a, 0.744, 0.046), at(b, 0.744, 0.046), at(b, 0.792, 0.046), at(a, 0.792, 0.046)], 0, (0, 1, 0), [(0.02, 0.02)] * 4)
        emit(bm, I, [at(a, 0.774, 0.030), at(b, 0.774, 0.030), at(b, 0.787, 0.034), at(a, 0.787, 0.034)], 2, (0, 1, 0), [(0.02, 0.02)] * 4)
        emit(bm, I, [at(a, 0.774, 0.030), at(b, 0.774, 0.030), at(b, 0.772, 0.046), at(a, 0.772, 0.046)], 0, (0, 0, -1), [(0.02, 0.02)] * 4)
    for s in (-1, 1):
        for k in range(5):
            a, b = s * (0.135 + 0.155 * k), s * (0.135 + 0.155 * k + 0.143)
            m = (a + b) / 2
            for (p, q), (u0, u1) in (((a, m), (0.0, 0.5)), ((m, b), (0.5, 1.0))):
                emit(bm, I, [at(p, 0.750, 0.036), at(q, 0.750, 0.036), at(q, 0.769, 0.036), at(p, 0.769, 0.036)], 1, (0, 1, 0),
                     [(u0, 0.25), (u1, 0.25), (u1, 0.75), (u0, 0.75)])
    made.append(new_object("BarLamp", bm, [M["Lamp"], M["Brakelight"], M["Taillens"]], smooth=False, keep=True))
    made.append(blank_panels(M, "LampBlanksB"))
    return made


def kit_c(M, S0, surf):
    """Shape C: a low wing on plates from the body's corners, round lamps."""
    made = []
    wy, wz, span = WING_C
    bm = bmesh.new()
    bm.loops.layers.uv.verify()
    sec = aerofoil(0.355, 0.11, 0.15, 0.06)
    prism(bm, [(-span, wy + y, wz + z) for y, z in sec], [(span, wy + y, wz + z) for y, z in sec], 0)
    wing = new_object("WingLow", bm, [M["Paint"]])
    sharp(wing, 40)
    made.append(wing)
    bm = bmesh.new()
    box(bm, (-span, wy + 0.349, wz + 0.052), (span, wy + 0.355, wz + 0.078))            # gurney
    for s in (-1, 1):
        zf = min(surf.top(s * 0.955, y) or 0.9 for y in (1.60, 1.74, 1.86)) - 0.03
        plate(bm, [(1.56, zf), (1.90, zf), (2.30, 0.955), (2.385, 0.99), (2.40, 1.155), (1.97, 1.135), (1.72, 1.04)],
              s * span, s * (span + 0.007))
        x = s * 0.27
        zd = (surf.top(x, 1.95) or 0.93) - 0.02
        plate(bm, [(1.90, zd), (2.03, zd), (2.21, wz + 0.012), (2.05, wz - 0.004)], x - 0.008, x + 0.008)
    o = new_object("WingLowPlates", bm, [M["Carbon"]])
    sharp(o, 40)
    made.append(o)
    # Two round lamps a side: a bezel, a lit ring (the tail lamp), a chrome
    # cone, and a disc at its foot with a hot middle (the brake lamp).
    bm, lens = bmesh.new(), bmesh.new()
    bm.loops.layers.uv.verify()
    N = 20
    circle = lambda r, w, c: [(c + r * cos(2 * pi * k / N), r * sin(2 * pi * k / N), w) for k in range(N)]
    for s in (1, -1):
        T, h = lamp_space(s)
        for c in (-0.105, 0.105):
            rings = [(0.060, -0.04, 0), (0.058, 0.012, 0), (0.050, 0.012, 2), (0.036, 0.004, 3), (0.026, -0.024, None)]
            for (r0, w0, mat), (r1, w1, _) in zip(rings, rings[1:]):
                A, B = circle(r0, w0, c), circle(r1, w1, c)
                for k in range(N):
                    q = [A[k], A[(k + 1) % N], B[(k + 1) % N], B[k]]
                    cu, cv = sum(p[0] for p in q) / 4 - c, sum(p[1] for p in q) / 4
                    L = math.hypot(cu, cv) or 1.0
                    out = (cu / L, cv / L, 0.2) if r0 > r1 and abs(w0 - w1) > 0.03 else (-cu / L * 0.5, -cv / L * 0.5, 1.0)
                    emit(bm, T, q, mat, out, [(0.02, 0.02)] * 4)
            emit(bm, T, circle(0.026, -0.024, c), 1, (0, 0, 1),
                 [(0.5 + 0.5 * cos(2 * pi * k / N), 0.5 + 0.5 * sin(2 * pi * k / N)) for k in range(N)])
            rim = circle(0.050, 0.012, c)
            for k in range(N):
                emit(lens, T, [rim[k], rim[(k + 1) % N], (c, 0.004, 0.024)], 0, (0, 0, 1))
    made.append(new_object("RoundLamps", bm, [M["Lamp"], M["Brakelight"], M["Taillens"], M["Reflector"]], smooth=False, keep=True))
    made.append(new_object("RoundLampLens", lens, [M["LampLens"]], keep=True))
    made.append(blank_panels(M, "LampBlanksC"))
    return made


def build_kits(M, S0, surf, which="ABC"):
    """What each shape has of its own, by its letter (and the low wing, for
    its place in the livery)."""
    kits = {"A": [bpy.data.objects[n] for n in SHAPE_OF["A"]]}
    if "B" in which:
        kits["B"] = kit_b(M, S0, surf)
    if "C" in which:
        kits["C"] = kit_c(M, S0, surf)
    for letter in kits:
        kits[letter] += lamp_spill(M, S0, letter, spill_outlines(letter))
    return kits


def build_faces(M, surf, before):
    plate_o = build_tail(M, before)
    # The mouth's grille, a wire mesh standing ahead of the dark behind it.
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    xs = np.linspace(-0.62, 0.62, 13)
    for a, b in zip(xs, xs[1:]):
        vs = [bm.verts.new(p) for p in ((a, nose_y(a) + 0.075, 0.125), (b, nose_y(b) + 0.075, 0.125),
                                        (b, nose_y(b) + 0.075, 0.48), (a, nose_y(a) + 0.075, 0.48))]
        f = bm.faces.new(vs)
        for loop in f.loops:
            loop[uv].uv = (loop.vert.co.x * MESH_UV, loop.vert.co.z * MESH_UV)
    for s in (-1, 1):                 # and in the brake ducts
        vs = [bm.verts.new(p) for p in ((s * 0.63, nose_y(0.63) + 0.09, 0.13), (s * 0.90, nose_y(0.90) + 0.06, 0.13),
                                        (s * 0.90, nose_y(0.90) + 0.06, 0.48), (s * 0.63, nose_y(0.63) + 0.09, 0.48))]
        f = bm.faces.new(vs)
        for loop in f.loops:
            loop[uv].uv = (loop.vert.co.x * MESH_UV, loop.vert.co.z * MESH_UV)
    new_object("Grille", bm, [M["Mesh"]], smooth=False)
    # Headlamps, from the inside out as the tail's were (the critic's 7: "white
    # claw-strokes on the wing: no housing, lens or depth"). The housing is
    # the recess cut in the wing (5.5 cm deep, dark walls and floor). On its
    # floor a fluted chrome bed that glows a little (a recess draws black in
    # the page); on the bed three projectors, each a dark ring, a chrome bowl
    # and a lit core, a thin light guide along the inner edge and an amber
    # block; over the opening a lens 7 mm under the paint, which the page
    # draws as a film that mirrors (`LampLens`: a blended material of any
    # other name is made a cut-out there, and the old lens was not drawn).
    # The lens first: the skin the housing was cut from. The parts are set by it.
    outer, inner = NOTES["lamp"]          # along the crest, along the valley
    face_n = ((outer[1] - inner[1]) + (outer[2] - inner[2])).cross(inner[3] - inner[0]).normalized()
    if face_n.z < 0:
        face_n = -face_n
    bm = bmesh.new()
    for s in (-1, 1):
        made = {}
        for quad in NOTES["lens"]:
            vs = []
            for c in quad:
                key = (round(c.x, 5), round(c.y, 5), round(c.z, 5))
                if key not in made:
                    made[key] = bm.verts.new((s * c.x, c.y, c.z))
                vs.append(made[key])
            bm.faces.new(vs if s > 0 else vs[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("lens cage")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("lens cage", me)
    bpy.context.scene.collection.objects.link(o)
    mod = o.modifiers.new("sub", "SUBSURF")
    mod.levels = mod.render_levels = 2
    fine = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    lens = bmesh.new()
    lens.from_mesh(fine)
    lens.normal_update()
    skin = BVHTree.FromBMesh(lens)          # the wing's skin over the housing, before the lens is set down
    for f in lens.faces:                    # looking out, whichever way the patch came
        c = f.calc_center_median()
        if f.normal.dot(Vector((face_n.x if c.x > 0 else -face_n.x, face_n.y, face_n.z))) < 0:
            f.normal_flip()
    lens.normal_update()
    for v in lens.verts:
        v.co -= v.normal * 0.007
    new_object("HeadlampLens", lens, [M["LampLens"]], keep=True)
    bm = bmesh.new()
    bm.loops.layers.uv.verify()
    I4 = Matrix.Identity(4)
    HOUSE, CHROME, LIT, AMBER = range(4)
    stood = 0
    for s in (-1, 1):
        flip = lambda v, s=s: Vector((s * v.x, v.y, v.z))
        N = flip(face_n)
        along = flip((inner[3] - inner[0]).normalized())

        def floor(t, u, lift=0.0, N=N, flip=flip):
            """A place on the housing's floor: t from the nose up the lamp, u from
            its inner edge to the crest; None where the rim or the paint is."""
            k = min(int(t * 3), 2)
            f = t * 3 - k
            p = flip(lerp(lerp(inner[k], inner[k + 1], f), lerp(outer[k], outer[k + 1], f), u))
            a = skin.ray_cast(p + N * 0.2, -N)
            b = surf.ray(p + N * 0.2, -N)
            if a[0] is None or b is None or (a[0] - b[0]).dot(N) < 0.034:
                return None
            return b[0] + N * lift

        # The bed: facets that look down the car's nose, stepped like a reflector's flutes.
        ts, us = np.linspace(0.05, 0.95, 13), np.linspace(0.13, 0.90, 7)
        for t0, t1 in zip(ts, ts[1:]):
            lo = [floor(t0, u, 0.003) for u in us]
            hi = [floor(t1 - 0.004, u, 0.011) for u in us]
            nx = [floor(t1, u, 0.003) for u in us]
            for k in range(len(us) - 1):
                q = [lo[k], lo[k + 1], hi[k + 1], hi[k]]
                if all(c is not None for c in q):
                    emit(bm, I4, q, CHROME, N)
                    r = [hi[k], hi[k + 1], nx[k + 1], nx[k]]
                    if all(c is not None for c in r):
                        emit(bm, I4, r, CHROME, along + N * 0.3)
        # The light guide (the running lamp): a thin blade along the inner edge.
        row = [(floor(t, 0.19, 0.022), floor(t, 0.255, 0.022)) for t in np.linspace(0.06, 0.94, 12)]
        row = [r for r in row if r[0] is not None and r[1] is not None]
        solid = set(bm.faces)             # the closed parts' faces, turned outward below (the rest are set as made)
        if len(row) > 1:
            sheet(bm, [[r[0] for r in row], [r[1] for r in row]], 0.012, LIT, off=-N * 0.012)
            bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f not in solid])
        # Three projectors, larger up the lamp where the housing is wider.
        axis = (N + Vector((0.0, -0.25, 0.0))).normalized()
        for t, u, R in ((0.27, 0.63, 0.027), (0.52, 0.63, 0.033), (0.77, 0.63, 0.039)):
            c = floor(t, u, 0.003)
            if c is None:
                continue
            stood += 1
            H = 0.65 * R
            turned(bm, c, axis, [(R, -0.016), (R, H), (R - 0.005, H), (0.46 * R, 0.30 * H), (0.40 * R, 0.38 * H)],
                   [HOUSE, HOUSE, CHROME, LIT], cap=LIT)
        c = floor(0.10, 0.60, 0.003)
        if c is not None:                 # the indicator, at the lamp's foot
            X = flip((outer[1] - inner[1]).normalized())
            X = (X - N * X.dot(N)).normalized()
            Y = N.cross(X)
            T = Matrix(((X.x, Y.x, N.x, c.x), (X.y, Y.y, N.y, c.y), (X.z, Y.z, N.z, c.z), (0, 0, 0, 1)))
            solid = set(bm.faces)
            box(bm, (-0.017, -0.010, 0.0), (0.017, 0.010, 0.014), AMBER, T)
            bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f not in solid])
    log("headlamps:", stood, "projectors stand on the housings' floors (of 6)")
    new_object("Headlamps", bm, [M["Lamp"], M["ReflectorLit"], M["Headlamp"], M["Indicator"]], smooth=False, keep=True)
    return plate_o


def turned(bm, c, axis, prof, mats, n=18, cap=None):
    """A part turned about an axis at c: `prof` is (radius, height along the
    axis) from the outside up, in and down, so that each strip looks out of
    the part; one material a strip; `cap` closes the last ring."""
    axis = axis.normalized()
    a = axis.orthogonal().normalized()
    b = axis.cross(a)
    I4 = Matrix.Identity(4)
    spoke = [a * cos(2 * pi * k / n) + b * sin(2 * pi * k / n) for k in range(n)]
    rings = [[c + axis * h + d * r for d in spoke] for r, h in prof]
    for i, mat in enumerate(mats):
        (r0, h0), (r1, h1) = prof[i], prof[i + 1]
        for k in range(n):
            j = (k + 1) % n
            d = (spoke[k] + spoke[j]).normalized()
            emit(bm, I4, [rings[i][k], rings[i][j], rings[i + 1][j], rings[i + 1][k]], mat, d * (h1 - h0) + axis * (r0 - r1))
    if cap is not None:
        emit(bm, I4, rings[-1], cap, axis)


def build_cabin(M, body, surf):
    inter = [M["Interior"], M["Cage"], M["Seat"], M["Harness"], M["Display"], M["Extinguisher"], M["Dark"],
             M["Rainlight"], M["Carbon"], M["Suede"], M["Indicator"]]
    # A lining: the cabin's painted panels again, facing in.
    me = body.data
    bm = bmesh.new()
    bm.from_mesh(me)
    keep = [f for f in bm.faces if f.material_index == PAINT and -0.97 < f.calc_center_median().y < 0.5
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
    box(bm, (-0.70, -1.34, 0.1), (0.70, -1.30, 0.66), 0)
    for s in (-1, 1):
        box(bm, (min(s * 0.86, s * 0.90), -1.34, 0.082), (max(s * 0.86, s * 0.90), 0.45, 0.36), 0)
    box(bm, (-0.80, 0.40, 0.1), (0.80, 0.44, 0.9), 0)
    # Above the wall the cabin is open to the bay under the rear screen, so
    # that the cage and the seat's back are seen through the glass from behind.
    for s in (-1, 1):
        box(bm, (min(s * 0.46, s * 0.52), 0.40, 0.9), (max(s * 0.46, s * 0.52), 0.44, 1.12), 0)
    box(bm, (-0.46, 0.40, 0.9), (0.46, 0.44, 0.94), 0)
    scuttle = [[(x, -1.28 + 0.3 * (abs(x) / 0.8) ** 2, 0.795 + 0.01) for x in np.linspace(-0.78, 0.78, 9)],
               [(x, -0.80, 0.80) for x in np.linspace(-0.78, 0.78, 9)]]
    sheet(bm, scuttle, 0.02, 0)
    box(bm, (-0.78, -0.82, 0.50), (0.78, -0.78, 0.80), 0)          # the dash's face
    box(bm, (-0.16, -0.775, 0.62), (0.16, -0.70, 0.78), 0)          # a binnacle
    box(bm, (-0.085, -0.698, 0.665), (0.085, -0.694, 0.755), 4)     # its display
    for k in range(9):                                              # shift lights along its top
        x = -0.10 + k * 0.025
        box(bm, (x - 0.008, -0.705, 0.782), (x + 0.008, -0.697, 0.796), 4 if k < 6 else 7)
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
    tube(bm, rim, 0.016, 6, 9)            # pale suede, to be seen in the cabin's dark with the gloves on it
    box(bm, (-0.014, -0.019, 0.139), (0.014, 0.019, 0.173), 10, Matrix.Translation(c) @ tilt)      # the mark at its top
    box(bm, (-0.105, -0.012, -0.05), (0.105, 0.012, 0.045), 8, Matrix.Translation(c) @ tilt)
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
    T = 0.027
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
    # The bay behind the cabin, under the rear screen: a tub (so the road is
    # not seen through the glass), the cage's stays running back to the
    # suspension's towers with a cross between them, the engine's airbox, two
    # red canisters.
    zf = 0.80
    box(bm, (-0.575, 0.44, zf - 0.02), (0.575, 1.22, zf), 0)
    for s in (-1, 1):
        top = [(y, (surf.top(s * 0.565, y) or 1.0) - 0.014) for y in np.linspace(0.44, 1.22, 7)]
        plate(bm, [(0.44, zf), (1.22, zf)] + top[::-1], s * 0.555, s * 0.575, 0)
    back = [surf.top(x, 1.21) for x in np.linspace(-0.55, 0.55, 5)]
    box(bm, (-0.575, 1.20, zf), (0.575, 1.22, min(z for z in back if z is not None) - 0.014), 0)
    box(bm, (-0.21, 0.52, zf), (0.21, 1.08, zf + 0.085), 8)
    box(bm, (-0.075, 0.50, zf + 0.085), (0.075, 1.10, zf + 0.125), 8)
    stay = {s: (Vector((s * 0.50, 0.26, 1.07)), Vector((s * 0.40, 1.16, zf + 0.03))) for s in (-1, 1)}
    for s in (-1, 1):
        tube(bm, list(stay[s]), T * 0.9, 8, 1)
        tube(bm, [lerp(*stay[s], 0.22), lerp(*stay[-s], 0.92)], T * 0.8, 8, 1)
        tube(bm, [(s * 0.34, 0.98, zf + 0.045), (s * 0.34, 1.14, zf + 0.045)], 0.032, 10, 5)
    # Fire bottle on the floor to the right, a drink bottle's worth of detail.
    tube(bm, [(-0.50, -0.42, 0.20), (-0.50, -0.02, 0.20)], 0.065, 10, 5)
    tube(bm, [(-0.50, -0.50, 0.20), (-0.50, -0.42, 0.20)], 0.022, 6, 6)
    box(bm, (-0.58, -0.30, 0.115), (-0.42, -0.26, 0.275), 6)
    box(bm, (-0.58, -0.14, 0.115), (-0.42, -0.10, 0.275), 6)
    cabin = new_object("Cabin", bm, inter)
    sharp(cabin, 40)
    # A net in the left window (the critic's 12: "a crude thick black net"):
    # modelled webbing as the tail's mesh is modelled bars, fine diamonds in
    # a taped frame over the driver's part of the opening, red so that it
    # reads against the cabin; a sliding vent's frame in the right window.
    bm = bmesh.new()
    y0, y1, z0, z1 = -0.36, 0.14, 0.895, 1.062
    ym = (y0 + y1) / 2
    xa = (surf.side(ym, z0, 1) or 0.80) - 0.032
    xb = (surf.side(ym, z1, 1) or 0.75) - 0.032
    v = Vector((xb - xa, 0, z1 - z0))
    high = v.length
    v.normalize()
    w = Vector((v.z, 0, -v.x))
    T = Matrix(((0, v.x, w.x, (xa + xb) / 2), (1, v.y, w.y, ym), (0, v.z, w.z, (z0 + z1) / 2), (0, 0, 0, 1)))
    lattice(bm, T, y1 - y0, high, pitch=0.032, bar=0.005, proud=0.002, slope=45.0)
    hw, hh = (y1 - y0) / 2, high / 2
    tube(bm, [T @ Vector(p) for p in ((-hw, -hh, 0), (hw, -hh, 0), (hw, hh, 0), (-hw, hh, 0), (-hw, -hh, 0))], 0.007, 4)
    new_object("WindowNet", bm, [M["NetWeb"]], smooth=False)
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

# The wheel, as the references' games draw one (docs/MAKING_ASSETS.md, "A
# race car, from behind", "The turning wheel"): what is the same all the
# way round is made once and never turned (the barrel, its bright lip, the
# hub's boss); what is not (the spokes, the wall's lettering) has stand-ins
# for speed, each the part as a camera's open shutter leaves it at that
# speed, cross-faded by the game; the caliper is held and the disc is
# behind, seen through the streaks.
SPOKES = 5                       # pairs of spokes: the wheel is the same every 72 degrees
SPLAY = math.radians(14.0)       # each spoke of a pair stands this far from the pair's middle
SPOKE_R = (0.058, 0.234)         # a spoke's root under the hub's boss, and its end in the barrel
SPOKE_ARC = (22.0, 50.0, 360.0)  # degrees a spoke is drawn out over in each stand-in (about 60, 120 and 250 km/h)
TYRE_SEG = 48


def spoke_half(r):
    """Half a spoke's width at radius r, metres."""
    t = (r - SPOKE_R[0]) / (SPOKE_R[1] - SPOKE_R[0])
    return 0.0175 + (0.0125 - 0.0175) * t


def tyre_section(kind):
    """The slick's section from the outer bead over the tread to the inner
    bead as (along the axle, radius, v in the blurred picture, part): the
    wall bulges a little past the tread, the shoulder is a squared quarter
    round, the tread is crowned by 2.5 mm. Part 0 is the outer wall (the
    lettering: it has a stand-in), 1 the rest."""
    h = TYRE_W[kind] / 2
    R = TYRE_R
    ht, wide, rw = h - 0.052, h + 0.006, 0.300

    def shoulder(t):
        e = 2 / 2.7
        return (ht + (wide - ht) * cos(t) ** e, rw + (R - 0.0025 - rw) * sin(t) ** e)

    wall = [(h - 0.030, 0.2445), (h - 0.009, 0.2505), (h + 0.001, 0.2640), (wide, rw),
            shoulder(rad(18)), shoulder(rad(35))]
    rest = [shoulder(rad(t)) for t in (48, 62, 76, 90)] + [(ht * 0.5, R - 0.0025 * 0.25), (0.0, R)]
    inner = [(-ht * 0.5, R - 0.0025 * 0.25)] + [(-x, r) for x, r in (shoulder(rad(t)) for t in (90, 60, 30, 0))] \
        + [(-(h + 0.001), 0.2640), (-(h - 0.030), 0.2445)]

    def lengths(pts):
        d = [0.0]
        for a, b in zip(pts, pts[1:]):
            d.append(d[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        return [x / d[-1] for x in d]

    out = [(x, r, WALL_V * t, 0) for (x, r), t in zip(wall, lengths(wall))]
    sh = [wall[-1]] + rest[:4]
    out += [(x, r, lerp(WALL_V, TREAD_V, t), 1) for (x, r), t in list(zip(sh, lengths(sh)))[1:]]
    tr = rest[3:]
    out += [(x, r, lerp(TREAD_V, 1.0, t), 1) for (x, r), t in list(zip(tr, lengths(tr)))[1:]]
    # The inner half: the tread and shoulder mirrored, the wall plain (no lettering).
    out += [(inner[0][0], inner[0][1], lerp(TREAD_V, 1.0, 0.5), 1), (inner[1][0], inner[1][1], TREAD_V, 1),
            (inner[2][0], inner[2][1], lerp(WALL_V, TREAD_V, 0.6), 1), (inner[3][0], inner[3][1], WALL_V, 1),
            (inner[4][0], inner[4][1], 0.03, 1), (inner[5][0], inner[5][1], 0.02, 1), (inner[6][0], inner[6][1], 0.01, 1)]
    return out


WALL_V, TREAD_V = 0.50, 0.64     # the blurred tyre picture's rows: the wall below WALL_V, the tread's half above TREAD_V


def section_normals(sec):
    """The normal at each point of a section turned about the axle, as
    (along the axle, outward): from its neighbours either side."""
    out = {}
    for i, p in enumerate(sec):
        a, b = sec[max(i - 1, 0)], sec[min(i + 1, len(sec) - 1)]
        tx, tr = b[0] - a[0], b[1] - a[1]
        n = math.hypot(tx, tr)
        out[(round(p[0], 5), round(p[1], 5))] = (tr / n, -tx / n)
    return out


def set_turned_normals(me, normals, flip=False):
    """Gives a turned mesh its section's own normals, so that two meshes
    that meet along a ring (the tyre's wall and its tread) shade as one."""
    ns = []
    for v in me.vertices:
        x = -v.co.x if flip else v.co.x
        r = math.hypot(v.co.y, v.co.z)
        nx, nr = normals[min(normals, key=lambda k: abs(k[0] - x) + abs(k[1] - r))]
        ns.append(((-nx if flip else nx), nr * v.co.y / r, nr * v.co.z / r))
    me.normals_split_custom_set_from_vertices(ns)


def wheel_meshes(kind):
    """The parts of a front ("F") or rear ("R") wheel, built about the
    tyre's middle, the outer face toward +x."""
    w = TYRE_W[kind]
    h = w / 2
    out = {}
    sec = tyre_section(kind)
    out["normals"] = section_normals([(x, r) for x, r, v, part in sec])
    n_wall = sum(1 for p in sec if p[3] == 0)
    wall, rest = sec[:n_wall], sec[n_wall - 1:]
    # The wall in the sharp picture (its rows are the wall alone) and in the blurred one.
    for name, vs, mat in (("Tyre", [p[2] / WALL_V for p in wall], "Tyrewall"), ("TyreBlur", [p[2] for p in wall], "TyrewallBlur")):
        bm = bmesh.new()
        lathe(bm, [(x, r) for x, r, v, part in wall], TYRE_SEG, uv=(vs, 3))
        out[name] = (bm, (mat,))
    bm = bmesh.new()
    lathe(bm, [(x, r) for x, r, v, part in rest], TYRE_SEG, uv=([p[2] for p in rest], 3))
    out["Tread"] = (bm, ("TyrewallBlur",))
    # The barrel seen from outside, its lip (a flat machined face and a
    # rolled edge), the ring the spokes end in, and the hub's boss: all the
    # same all the way round, so never turned and never stood in for.
    hr = h - 0.028
    a_rim, a_hub = hr - 0.020, hr - (0.092 if kind == "F" else 0.112)
    r0, r1 = SPOKE_R
    bm = bmesh.new()
    # The barrel's inside is dark and matt (brake dust), and closed behind:
    # as bright metal it mirrored the sky and the kerb, and the wheel at
    # speed read as "an empty bright bowl" (the piece's judge).
    lathe(bm, [(-hr + 0.03, 0.0), (-hr + 0.03, 0.228), (hr - 0.034, 0.228), (hr - 0.012, 0.2335)], 40, mat=2)
    lathe(bm, [(hr - 0.012, 0.2335), (hr + 0.0025, 0.2375), (hr + 0.0045, 0.2545), (hr + 0.001, 0.2600),
               (hr - 0.006, 0.2615), (hr - 0.022, 0.2615)], 40, mat=1)
    lathe(bm, [(a_hub - 0.045, 0.086), (a_hub - 0.004, 0.082), (a_hub + 0.012, 0.070), (a_hub + 0.014, 0.046),
               (a_hub + 0.008, 0.040), (a_hub + 0.008, 0.0)][::-1], 30)
    out["Barrel"] = (bm, ("Wheel", "RimLip", "Well"))

    def a_of(r):
        return a_hub + (a_rim - a_hub) * ((r - r0) / (r1 - r0)) ** 1.6

    def ring(r, phi):
        er = Vector((0, cos(phi), sin(phi)))
        et = Vector((0, -sin(phi), cos(phi)))
        t = (r - r0) / (r1 - r0)
        # The casting flares into the hub and into the barrel (the stand-ins'
        # pictures keep `spoke_half`: drawn out round, the flare is not seen).
        half = spoke_half(r) * (1 + 0.35 * max(0.0, (0.14 - t) / 0.14) ** 2 + 0.5 * max(0.0, (t - 0.84) / 0.16) ** 2)
        c = Vector((a_of(r), 0, 0)) + er * r
        deep = Vector((0.046, 0, 0))
        face = [c + et * half * f + Vector((0.005 * (1 - f * f), 0, 0)) for f in (1.0, 0.5, 0.0, -0.5, -1.0)]
        return face + [c - et * half * 0.72 - deep, c + et * half * 0.72 - deep]

    # Spokes: five pairs, each spoke a bar 46 mm deep, so that its flank
    # shows as thickness from any side. One skin from hub to barrel with a
    # crowned face (the wheels' judge: "built of straight flat pieces with
    # steps and kinks ... folded card, not cast metal": each spoke was four
    # prisms with corners of their own, shaded flat piece by piece, and a
    # ridge down its face): the stations share their corners, so the face
    # shades as one curve along the spoke and across its crown, and only
    # the edge between face and flank stays hard (build_wheels, 32 degrees).
    bm = bmesh.new()
    for k in range(SPOKES):
        mid = 2 * pi * (k + 0.5) / SPOKES
        for sgn in (-1, 1):
            segs = [[bm.verts.new(p) for p in ring(lerp(r0, r1, t), mid + sgn * SPLAY)] for t in np.linspace(0.0, 1.0, 7)]
            for A, B in zip(segs, segs[1:]):
                for q in range(len(A)):
                    bm.faces.new((A[q], A[(q + 1) % len(A)], B[(q + 1) % len(A)], B[q]))
    out["Rim"] = (bm, ("Wheel",))
    # The spokes at speed: a dish where their faces pass, three times, each
    # with the picture of one pair drawn out over an arc.
    rr = [lerp(0.078, r1 - 0.003, t) for t in (0.0, 0.3, 0.65, 1.0)]
    for stage in (1, 2, 3):
        bm = bmesh.new()
        lathe(bm, [(a_of(r) + 0.001 * stage, r) for r in rr], 36, uv=([(r - r0) / (r1 - r0) for r in rr], SPOKES))
        out[f"Streak{stage}"] = (bm, (f"Streak{stage}",))
    # The centre-lock nut: a low hexagon on a washer, with a cap.
    bm = bmesh.new()
    lathe(bm, [(a_hub + 0.034, 0.0), (a_hub + 0.034, 0.021), (a_hub + 0.014, 0.024)], 6)
    lathe(bm, [(a_hub + 0.040, 0.0), (a_hub + 0.039, 0.011), (a_hub + 0.034, 0.014)], 12)
    lathe(bm, [(a_hub + 0.018, 0.0), (a_hub + 0.018, 0.033), (a_hub + 0.014, 0.036)], 18)
    out["Nut"] = (bm, ("Nut",))
    # Disc with a bell.
    ad = a_hub - 0.060
    bm = bmesh.new()
    lathe(bm, [(ad + 0.016, 0.118), (ad + 0.016, 0.198), (ad - 0.016, 0.198), (ad - 0.016, 0.118)], 36,
          uv=([0.0, 1.0, 1.0, 0.0], 12))
    lathe(bm, [(a_hub - 0.03, 0.0), (a_hub - 0.03, 0.074), (ad + 0.03, 0.088), (ad + 0.03, 0.122), (ad + 0.016, 0.122)], 20, mat=1)
    out["Disc"] = (bm, ("Disc", "Bell"))
    # The caliper, for a wheel with it behind the axle and one with it ahead.
    for name, mid in (("PadBehind", rad(15)), ("PadAhead", rad(165))):
        bm = bmesh.new()
        lathe(bm, [(ad + 0.05, 0.13), (ad + 0.05, 0.205), (ad + 0.035, 0.214), (ad - 0.035, 0.214), (ad - 0.05, 0.205),
                   (ad - 0.05, 0.13), (ad + 0.05, 0.13)], 8, start=mid - rad(33), sweep=rad(66), cap=True)
        out[name] = (bm, ("Caliper",))
    return out


def build_wheels(M):
    made = {}
    turned = ("Tyre", "TyreBlur", "Tread")
    normals = {}
    for kind in ("F", "R"):
        parts = wheel_meshes(kind)
        normals[kind] = parts.pop("normals")
        made[kind] = {}
        for part, v in parts.items():
            bm, names = v
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
            me = bpy.data.meshes.new(f"Wheel{kind}{part}")
            bm.to_mesh(me)
            bm.free()
            for nm in names:
                me.materials.append(M[nm])
            me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
            made[kind][part] = me
    for kind in made:
        for part in ("Barrel", "Rim", "Nut", "Disc", "PadBehind", "PadAhead"):
            me = made[kind][part]
            bm = bmesh.new()
            bm.from_mesh(me)
            for e in bm.edges:
                if len(e.link_faces) == 2 and e.calc_face_angle(0) > rad(32):
                    e.smooth = False
            bm.to_mesh(me)
            bm.free()
        # The right wheels are the left ones turned half round, as meshes of
        # their own: the game sets a spinning part's rotation itself, so a
        # part cannot carry one.
        for part in list(made[kind]):
            right = made[kind][part].copy()
            right.name = made[kind][part].name + "R"
            right.transform(Matrix.Rotation(pi, 4, "Z"))
            made[kind][part + "/R"] = right
            if part in turned:
                set_turned_normals(made[kind][part], normals[kind])
                set_turned_normals(right, normals[kind], flip=True)
    for name, (x, y) in WHEELS.items():
        kind = "F" if "Front" in name else "R"
        left = x > 0
        node = bpy.data.objects.new(name, None)
        node.empty_display_size = 0.2
        node.location = (x, y, WZ)
        bpy.context.scene.collection.objects.link(node)
        OBJECTS.append(node)
        sfx = "" if left else "/R"
        off = (-TYRE_IN[kind] if left else TYRE_IN[kind], 0, 0)
        # What the game does with each by its name (app/src/game.rs, `rig`):
        # ...Barrel is left as it is; ...Tyre and ...Rim turn and are seen
        # while the wheel is slow; ...TyreBlur and ...Streak1 to 3 stand in
        # for them when it is fast; ...Tread, ...Nut and ...Disc turn always.
        for part in ("Tyre", "TyreBlur", "Tread", "Barrel", "Rim", "Streak1", "Streak2", "Streak3", "Nut", "Disc"):
            link_copy(f"{name}{part}", made[kind][part + sfx], node, off)
        # Front calipers behind the axle, rear ones ahead of it.
        behind = (kind == "F")
        pad = "PadBehind" if behind == left else "PadAhead"
        link_copy(f"{name}BrakePad", made[kind][pad + sfx], node, off)


# ---------------------------------------------------------------------------
# The livery: where each painted face lies in the picture, then the picture.
#
# The picture is one square of rectangles, each a flat view of the car in
# metres (row 0 at the top):
#   SIDE_L  the left side seen from the left, nose to the left
#   SIDE_R  the right side seen from the right, nose to the right
#   TOP     from above, nose to the left, the car's left at the bottom
#   FRONT   the nose turned a quarter (up is to the right)
#   REAR    the tail turned a quarter (up is to the right)
#   WING    the wing's upper face as seen from behind; END_L, END_R its endplates
#   BANNER  the screen's sun strip; SOLID a patch of plain colour (mirrors)

SIZE = int(opt("--size", 4096))       # 4096: a small decal's letters are then 20 px and more; 2048 for a lighter picture
K = SIZE // 2048
S = 340.0 * K        # pixels to a metre, sides and top
SF = 325.0 * K       # nose and tail
SW = 526.0 * K       # wing
Y0, Y1, ZTOP, XH = -2.45, 2.35, 1.27, 1.12
PANEL = {
    "SIDE_L": (0, 0, 1632, 432), "SIDE_R": (0, 432, 1632, 432), "TOP": (0, 864, 1632, 762),
    "FRONT": (1632, 0, 416, 748), "REAR": (1632, 748, 416, 748),
    "WING": (0, 1640, 1000, 200), "END_L": (1010, 1640, 280, 180), "END_R": (1300, 1640, 280, 180),
    "FLAP": (0, 1950, 1000, 92),
    "BANNER": (0, 1850, 620, 90), "SOLID": (1660, 1520, 60, 60), "UNDER": (1740, 1520, 60, 60),
}
PANEL = {name: tuple(v * K for v in rect) for name, rect in PANEL.items()}


def to_px(panel, a, b):
    """A place on a panel, in its own metres, as pixels (x right, y down).
    Sides take (y, z); TOP (x, y); FRONT and REAR (x, z); WING (x, y behind
    its leading edge); END_* (y behind the wing's leading edge, z above it)."""
    x0, y0, w, h = PANEL[panel]
    if panel == "SIDE_L":
        return x0 + (a - Y0) * S, y0 + (ZTOP - b) * S
    if panel == "SIDE_R":
        return x0 + (Y1 - a) * S, y0 + (ZTOP - b) * S
    if panel == "TOP":
        return x0 + (b - Y0) * S, y0 + (a + XH) * S
    if panel == "FRONT":
        return x0 + b * SF, y0 + (a + 1.15) * SF
    if panel == "REAR":
        return x0 + b * SF, y0 + (1.15 - a) * SF
    if panel == "WING":
        return x0 + (0.95 - a) * SW, y0 + 10 * K + b * SW
    if panel == "FLAP":
        return x0 + (0.95 - a) * SW, y0 + 5 * K + (0.43 - b) * SW
    if panel == "END_L":
        return x0 + (a + 0.07) * SW, y0 + (0.20 - b) * SW
    if panel == "END_R":
        return x0 + (0.46 - a) * SW, y0 + (0.20 - b) * SW
    raise KeyError(panel)


TURN = {"SIDE_L": 0, "SIDE_R": 0, "TOP": 1, "FRONT": 3, "REAR": 3, "WING": 0, "FLAP": 0, "END_L": 0, "END_R": 0, "BANNER": 0}
SCALE = {"SIDE_L": S, "SIDE_R": S, "TOP": S, "FRONT": SF, "REAR": SF, "WING": SW, "FLAP": SW, "END_L": SW, "END_R": SW, "BANNER": 540.0 * K}


def lay_uv(o, how):
    """Gives every face of a painted mesh its place: `how` is "body" (by
    which way each face looks), a panel's name, or "wing"."""
    me = o.data
    n = len(me.polygons)
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    co = co @ np.array(o.matrix_world.to_3x3()).T.astype(np.float32) + np.array(o.matrix_world.translation, np.float32)
    lv = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", lv)
    tot = np.empty(n, np.int32)
    me.polygons.foreach_get("loop_total", tot)
    nor = np.empty(n * 3, np.float32)
    me.polygons.foreach_get("normal", nor)
    nor = nor.reshape(-1, 3)
    cen = np.empty(n * 3, np.float32)
    me.polygons.foreach_get("center", cen)
    cen = cen.reshape(-1, 3)
    mat = np.empty(n, np.int32)
    me.polygons.foreach_get("material_index", mat)
    paint = np.array([me.materials[k].name == "Paint" for k in range(len(me.materials))])[mat]
    kind = np.full(n, 0, np.int32)        # 0 SIDE_L 1 SIDE_R 2 TOP 3 FRONT 4 REAR 5 UNDER 6 box (not paint)
    if how == "body":
        side = (np.abs(nor[:, 0]) >= np.maximum(nor[:, 2], 0.0)) & (np.sign(nor[:, 0]) == np.sign(cen[:, 0]))
        kind[:] = 2
        kind[side & (cen[:, 0] > 0)] = 0
        kind[side & (cen[:, 0] < 0)] = 1
        kind[(cen[:, 1] < -1.85) & (nor[:, 1] < -0.62)] = 3
        kind[(cen[:, 1] > 1.8) & (nor[:, 1] > 0.62)] = 4
        kind[nor[:, 2] < -0.6] = 5
    elif how == "wing":
        end = (np.abs(nor[:, 0]) > 0.9) & (np.abs(cen[:, 0]) > NOTES["wing"][2] - 0.02)
        kind[:] = 7
        kind[end & (cen[:, 0] > 0)] = 8
        kind[end & (cen[:, 0] < 0)] = 9
        kind[end & (np.sign(nor[:, 0]) != np.sign(cen[:, 0]))] = 5
        kind[~end & (nor[:, 2] < -0.2)] = 5
        # The flap stands steep: from behind it is its under face that is
        # seen, so that is the face that carries the name.
        flap = ~end & (cen[:, 2] > NOTES["wing"][1] + 0.07)
        kind[flap] = 5
        kind[flap & (nor[:, 1] > 0.15)] = 11
    else:
        kind[:] = {"TOP": 2, "REAR": 4, "SOLID": 10, "FRONT": 3}[how]
    kind[~paint] = 6
    kl = np.repeat(kind, tot)
    nl = np.repeat(nor, tot, axis=0)
    p = co[lv]
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    u = np.zeros(len(lv), np.float32)
    v = np.zeros(len(lv), np.float32)
    wy, wz, _ = NOTES.get("wing", (0, 0, 0))
    for k, name, a, b in ((0, "SIDE_L", y, z), (1, "SIDE_R", y, z), (2, "TOP", x, y), (3, "FRONT", x, z),
                          (4, "REAR", x, z), (7, "WING", x, y - wy), (11, "FLAP", x, y - wy), (8, "END_L", y - wy, z - wz),
                          (9, "END_R", y - wy, z - wz)):
        m = kl == k
        if m.any():
            px, py = to_px(name, a[m], b[m])
            u[m], v[m] = px / SIZE, 1 - py / SIZE
    for k, name in ((5, "UNDER"), (10, "SOLID")):
        m = kl == k
        x0, y0, w, h = PANEL[name]
        u[m], v[m] = (x0 + w / 2) / SIZE, 1 - (y0 + h / 2) / SIZE
    m = kl == 6                           # the rest: a weave's worth of coordinates, by the way the face looks
    ax = np.argmax(np.abs(nl), axis=1)
    a = np.where(ax == 0, y, x)
    b = np.where(ax == 2, y, z)
    u[m], v[m] = a[m] * WEAVE_UV, b[m] * WEAVE_UV
    layer = me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name="UVMap")
    layer.data.foreach_set("uv", np.stack([u, v], axis=1).ravel())
    return kind


def box_uv(o, scale=WEAVE_UV):
    """Coordinates for a tiled picture (the weave), by the way each face looks."""
    me = o.data
    if me.uv_layers:
        return
    bm = bmesh.new()
    bm.from_mesh(me)
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda k: abs(n[k]))
        for loop in f.loops:
            c = loop.vert.co
            loop[uv].uv = ((c.y if ax == 0 else c.x) * scale, (c.y if ax == 2 else c.z) * scale)
    bm.to_mesh(me)
    bm.free()


def body_positions(body):
    """For every texel of the body's panels, the place on the car it paints
    (x, y, z), found by drawing the body's painted triangles into the
    picture; elsewhere the flat view's own guess."""
    P = np.zeros((SIZE, SIZE, 3), np.float32)
    yy, xx = np.mgrid[0:SIZE, 0:SIZE].astype(np.float32) + 0.5
    for name in ("SIDE_L", "SIDE_R", "TOP", "FRONT", "REAR"):
        x0, y0, w, h = PANEL[name]
        sl = (slice(y0, y0 + h), slice(x0, x0 + w))
        px, py = xx[sl] - x0, yy[sl] - y0
        if name == "SIDE_L":
            P[sl] = np.stack([np.full_like(px, 1.0), Y0 + px / S, ZTOP - py / S], axis=-1)
        elif name == "SIDE_R":
            P[sl] = np.stack([np.full_like(px, -1.0), Y1 - px / S, ZTOP - py / S], axis=-1)
        elif name == "TOP":
            P[sl] = np.stack([py / S - XH, Y0 + px / S, np.full_like(px, 0.95)], axis=-1)
        elif name == "FRONT":
            P[sl] = np.stack([py / SF - 1.15, np.full_like(px, -2.3), px / SF], axis=-1)
        else:
            P[sl] = np.stack([1.15 - py / SF, np.full_like(px, Y_TAIL), px / SF], axis=-1)
    me = body.data
    me.calc_loop_triangles()
    nt = len(me.loop_triangles)
    tl = np.empty(nt * 3, np.int32)
    me.loop_triangles.foreach_get("loops", tl)
    tp = np.empty(nt, np.int32)
    me.loop_triangles.foreach_get("polygon_index", tp)
    mat = np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get("material_index", mat)
    lv = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", lv)
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    uv = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers[0].data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    keep = mat[tp] == PAINT
    tl = tl.reshape(-1, 3)[keep]
    T = np.stack([uv[tl][:, :, 0] * SIZE, (1 - uv[tl][:, :, 1]) * SIZE], axis=-1)     # (t, 3, 2) pixels
    Q = co[lv[tl]]                                                                    # (t, 3, 3) places
    done = np.zeros((SIZE, SIZE), bool)
    for t in range(len(T)):
        (ax, ay), (bx, by), (cx, cy) = T[t]
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-9:
            continue
        x0, x1 = max(int(min(ax, bx, cx) - 0.5), 0), min(int(max(ax, bx, cx) + 1.5), SIZE)
        y0, y1 = max(int(min(ay, by, cy) - 0.5), 0), min(int(max(ay, by, cy) + 1.5), SIZE)
        if x1 <= x0 or y1 <= y0:
            continue
        gx = np.arange(x0, x1) + 0.5
        gy = (np.arange(y0, y1) + 0.5)[:, None]
        w0 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / den
        w1 = ((cy - ay) * (gx - cx) + (ax - cx) * (gy - cy)) / den
        w2 = 1 - w0 - w1
        inside = (w0 >= -0.02) & (w1 >= -0.02) & (w2 >= -0.02)
        if not inside.any():
            continue
        val = w0[..., None] * Q[t, 0] + w1[..., None] * Q[t, 1] + w2[..., None] * Q[t, 2]
        P[y0:y1, x0:x1][inside] = val[inside]
        done[y0:y1, x0:x1][inside] = True
    for _ in range(8 * K):                # a margin past each island's edge
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            src = np.roll(done, (dy, dx), axis=(0, 1))
            rows, cols = np.nonzero(src & ~done)
            P[rows, cols] = P[(rows - dy) % SIZE, (cols - dx) % SIZE]
            done[rows, cols] = True
    return P


# Lettering: each label drawn once, white on clear, with Blender's own font.

def render_masks(labels):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "FLAT"
    scene.display.shading.color_type = "SINGLE"
    scene.display.shading.single_color = (1, 1, 1)
    scene.display.render_aa = "16"
    scene.render.film_transparent = True
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.type = "ORTHO"
    scene.collection.objects.link(cam)
    scene.camera = cam
    work = tempfile.mkdtemp(prefix="gtcar-")
    masks = {}
    for name, spec in labels.items():
        bpy.ops.object.text_add(location=(0, 0, 0))
        o = bpy.context.object
        o.data.body = spec["text"]
        o.data.size = 1.0
        o.data.offset = spec.get("bold", 0.0)
        o.data.shear = spec.get("italic", 0.0)
        o.data.space_character = spec.get("spacing", 1.0)
        o.data.resolution_u = 8
        o.data.align_x = "CENTER"
        o.data.align_y = "CENTER"
        bpy.ops.object.convert(target="MESH")
        vs = [o.matrix_world @ v.co for v in o.data.vertices]
        x0, x1 = min(v.x for v in vs), max(v.x for v in vs)
        y0, y1 = min(v.y for v in vs), max(v.y for v in vs)
        w, h = x1 - x0, y1 - y0
        px = 240 / h
        scene.render.resolution_x = max(4, int(round(w * px)))
        scene.render.resolution_y = max(4, int(round(h * px)))
        cam.data.ortho_scale = max(w, h)
        cam.location = ((x0 + x1) / 2, (y0 + y1) / 2, 5)
        scene.render.filepath = os.path.join(work, "m.png")
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(scene.render.filepath)
        rx, ry = img.size
        a = np.empty(rx * ry * 4, np.float32)
        img.pixels.foreach_get(a)
        masks[name] = a.reshape(ry, rx, 4)[::-1, :, 3].copy()        # row 0 at the top
        bpy.data.images.remove(img)
        os.remove(scene.render.filepath)
        bpy.data.objects.remove(o)
    os.rmdir(work)
    return masks


WORDS = {
    # name: (text, bold, italic, spacing)
    "TESSARO": ("TESSARO", 0.03, 0.22, 1.05), "BREVIK": ("BREVIK", 0.02, 0.0, 1.25), "ONDRAX": ("ONDRAX", 0.035, 0.12, 1.0),
    "VOLTERN": ("VOLTERN", 0.012, 0.0, 1.1), "HALSTEAD": ("HALSTEAD", 0.0, 0.0, 1.3), "ZORVANE": ("ZORVANE", 0.03, 0.3, 1.0),
    "PELLORIN": ("Pellorin", 0.015, 0.2, 1.0), "DRUMMEL": ("DRUMMEL", 0.04, 0.0, 0.95), "FENNHOLT": ("fennholt", 0.02, 0.0, 1.1),
    "VELQUIST": ("VELQUIST", 0.005, 0.18, 1.35), "CINDREL": ("Cindrel", 0.025, 0.0, 1.0), "TAVRIN": ("TAVRIN", 0.03, 0.25, 1.15),
    "QUELTA": ("quelta", 0.03, 0.0, 1.0), "MYRKWELL": ("MYRKWELL", 0.0, 0.0, 1.2), "JORVEX": ("JORVEX", 0.04, 0.28, 1.0),
    "23": ("23", 0.04, 0.12, 0.95), "DRIVER23": ("J. HOLBECK", 0.01, 0.0, 1.1),
    "31": ("31", 0.04, 0.12, 0.95), "DRIVER31": ("R. DESMARET", 0.01, 0.0, 1.1),
    "4": ("4", 0.04, 0.12, 1.0), "DRIVER4": ("T. QUILLON", 0.01, 0.0, 1.1),
    "55": ("55", 0.04, 0.12, 0.95), "DRIVER55": ("S. ASHGROVE", 0.01, 0.0, 1.1),
    "90": ("90", 0.04, 0.12, 0.95), "DRIVER90": ("E. LINDQVAR", 0.01, 0.0, 1.1),
    "61": ("61", 0.04, 0.12, 0.95), "DRIVER61": ("A. MOROZE", 0.01, 0.0, 1.1),
    "7": ("7", 0.04, 0.12, 1.0), "12": ("12", 0.04, 0.12, 0.95), "RACING": ("RACING", 0.0, 0.2, 1.5),
    "GT": ("GT PRO", 0.03, 0.2, 1.1), "OILS": ("OILS", 0.0, 0.0, 1.6), "BRAKES": ("BRAKES", 0.0, 0.0, 1.5),
    "MIXAR": ("MIXAR", 0.03, 0.22, 1.05), "DRIVER12": ("K. OSTRAVEL", 0.01, 0.0, 1.1), "TOW": ("TOW", 0.03, 0.0, 1.0),
    "TYRE": ("ONDRAX", 0.04, 0.0, 1.1), "TYRE2": ("RACE SLICK  GT", 0.01, 0.0, 1.3),
}


def shrink(a, h, w):
    """A picture resized (halved by averaging while far too big, then by
    the four nearest)."""
    while a.shape[0] >= 2 * h and a.shape[1] >= 2 * w and a.shape[0] > 3 and a.shape[1] > 3:
        a = a[: a.shape[0] // 2 * 2, : a.shape[1] // 2 * 2]
        a = (a[0::2, 0::2] + a[1::2, 0::2] + a[0::2, 1::2] + a[1::2, 1::2]) / 4
    H, Wd = a.shape
    fy = np.clip((np.arange(h) + 0.5) * H / h - 0.5, 0, H - 1)
    fx = np.clip((np.arange(w) + 0.5) * Wd / w - 0.5, 0, Wd - 1)
    y0, x0 = np.floor(fy).astype(int), np.floor(fx).astype(int)
    y1, x1 = np.minimum(y0 + 1, H - 1), np.minimum(x0 + 1, Wd - 1)
    ty, tx = (fy - y0)[:, None], (fx - x0)[None, :]
    return (a[y0][:, x0] * (1 - tx) + a[y0][:, x1] * tx) * (1 - ty) + (a[y1][:, x0] * (1 - tx) + a[y1][:, x1] * tx) * ty


def srgb(c):
    return np.array(c, np.float32) / 255.0


class Canvas:
    def __init__(self, masks, picture=None):
        self.c = picture if picture is not None else np.zeros((SIZE, SIZE, 3), np.float32)
        self.masks = masks

    def blend(self, x0, y0, a, colour):
        """Lays a coverage patch `a` with its top-left at (x0, y0)."""
        h, w = a.shape
        xa, ya = max(x0, 0), max(y0, 0)
        xb, yb = min(x0 + w, SIZE), min(y0 + h, SIZE)
        if xb <= xa or yb <= ya:
            return
        a = a[ya - y0:yb - y0, xa - x0:xb - x0, None]
        self.c[ya:yb, xa:xb] = self.c[ya:yb, xa:xb] * (1 - a) + srgb(colour) * a

    def shape(self, cx, cy, hw, hh, colour, r=0.0, slant=0.0, turn=0, kind="box", alpha=1.0):
        """A rounded box (or ellipse, or a triangle pointing right) centred
        on a pixel, half sizes in pixels, `slant` leaning it."""
        if turn % 2:
            pad_w, pad_h = int(hh + abs(slant) * hw) + 3, int(hw) + 3
        else:
            pad_w, pad_h = int(hw + abs(slant) * hh) + 3, int(hh) + 3
        ys, xs = np.mgrid[-pad_h:pad_h + 1, -pad_w:pad_w + 1].astype(np.float32)
        for _ in range(turn % 4):          # into the label's own axes
            xs, ys = -ys, xs
        xs = xs + slant * ys
        if kind == "box":
            qx, qy = np.abs(xs) - (hw - r), np.abs(ys) - (hh - r)
            d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
        elif kind == "oval":
            d = (np.hypot(xs / hw, ys / hh) - 1) * min(hw, hh)
        else:                               # triangle pointing along +x
            d = np.maximum(np.abs(ys) - hh * (1 - (xs + hw) / (2 * hw)), -(xs + hw))
        a = np.clip(0.5 - d, 0, 1) * alpha
        self.blend(int(round(cx)) - pad_w, int(round(cy)) - pad_h, a, colour)

    def word(self, name, cx, cy, h, colour, turn=0, fit=None, alpha=1.0):
        """A label `h` pixels tall centred on a pixel; `fit` a greatest width."""
        m = self.masks[name]
        w = h * m.shape[1] / m.shape[0]
        if fit and w > fit:
            h, w = h * fit / w, fit
        a = shrink(m, max(2, int(round(h))), max(2, int(round(w)))) * alpha
        a = np.rot90(a, turn)
        self.blend(int(round(cx - a.shape[1] / 2)), int(round(cy - a.shape[0] / 2)), a, colour)
        return w, h

    def line(self, pts, width, colour, alpha=1.0):
        """A line through pixel points."""
        pts = np.array(pts, np.float32)
        x0, y0 = np.floor(pts.min(axis=0) - width - 2).astype(int)
        x1, y1 = np.ceil(pts.max(axis=0) + width + 2).astype(int)
        ys, xs = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        d = np.full(xs.shape, 1e9, np.float32)
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            vx, vy = bx - ax, by - ay
            t = np.clip(((xs - ax) * vx + (ys - ay) * vy) / max(vx * vx + vy * vy, 1e-9), 0, 1)
            d = np.minimum(d, np.hypot(xs - ax - t * vx, ys - ay - t * vy))
        self.blend(x0, y0, np.clip(width / 2 + 0.5 - d, 0, 1) * alpha, colour)


# The field's eight cars (the game's line O9): the one a person drives in
# red, and seven that drive themselves. `style` is which of the two ways
# of laying the colours a car has; `half` halves its picture each way
# (2048: a quarter of the memory, for the six cars added with the field).
# The names are invented (X1), in the manner of the sponsors'.
# Each car's scheme: its colours, its number and driver, which of the three
# shapes it is (the page's `SHAPES` in `game.rs` says the same, in FIELD's
# order), its title sponsor (the name on its wing, sill, bonnet, screen and
# tail: no one name on every car; a `tail` of None leaves the tail's band
# plain between roundels set wider apart, and a `driver` of None leaves
# the roof rail's line out: car 7's, whose driver's name the page draws),
# the layout of its colour blocks
# (`style`: 0 a wedge rising to the tail, 1 a pale lower body on a falling
# line, 2 the rear half another colour behind a raked line with a hoop over
# the roof, 3 a belt along the flank and one broad stripe over the top) and
# what its wing is painted.
CARBON_INK = (20, 20, 23)
SCHEMES = {
    "red": dict(base=(196, 14, 20), dark=(16, 16, 19), light=(240, 240, 236), accent=(255, 198, 0), number="7",
                driver=None, style=0, shape="A", title="MIXAR", tail=None),
    "blue": dict(base=(14, 58, 168), dark=(232, 234, 236), light=(244, 244, 240), accent=(255, 110, 0), number="12",
                 driver="DRIVER12", style=1, shape="B", title="ZORVANE"),
    "yellow": dict(base=(238, 186, 0), dark=(18, 18, 22), light=(244, 244, 240), accent=(200, 20, 28), number="23",
                   driver="DRIVER23", style=2, half=True, shape="C", title="DRUMMEL", wing=(18, 18, 22)),
    "green": dict(base=(8, 104, 52), dark=(236, 236, 230), light=(244, 244, 240), accent=(250, 210, 0), number="31",
                  driver="DRIVER31", style=3, half=True, shape="A", title="VELQUIST", wing=(236, 236, 230)),
    "white": dict(base=(236, 236, 232), dark=(20, 34, 86), light=(250, 250, 248), accent=(214, 24, 30), number="4",
                  driver="DRIVER4", style=2, half=True, shape="C", title="HALSTEAD", wing=(20, 34, 86)),
    "black": dict(base=(22, 22, 26), dark=(196, 150, 40), light=(240, 240, 236), accent=(196, 150, 40), number="55",
                  driver="DRIVER55", style=0, half=True, shape="B", title="MYRKWELL"),
    "pink": dict(base=(222, 40, 132), dark=(24, 20, 44), light=(244, 244, 240), accent=(0, 190, 220), number="90",
                 driver="DRIVER90", style=1, half=True, shape="B", title="JORVEX"),
    "teal": dict(base=(0, 138, 136), dark=(238, 238, 232), light=(244, 244, 240), accent=(255, 90, 20), number="61",
                 driver="DRIVER61", style=3, half=True, shape="C", title="QUELTA", wing=(238, 238, 232)),
}


def paint_livery(P, masks, scheme):
    """One livery: the scheme's colour blocks from each texel's place on
    the car, then seams, number panels and decals in each panel's metres."""
    k = SCHEMES[scheme]
    base, dark, light, accent = k["base"], k["dark"], k["light"], k["accent"]
    ink = (14, 14, 16)
    title, shape, wing_ink = k.get("title", "TESSARO"), k.get("shape", "A"), k.get("wing", CARBON_INK)
    x, y, z = P[:, :, 0], P[:, :, 1], P[:, :, 2]
    ax = np.abs(x)
    col = np.empty((SIZE, SIZE, 3), np.float32)
    cv = Canvas(masks, col)
    col[:] = srgb(base)

    E = 0.0035                           # the softness of an edge, in metres (a texel is 2.9 mm)

    def ge(v, t):
        return np.clip((v - t) / E + 0.5, 0, 1)

    def lt(v, t):
        return 1 - ge(v, t)

    def band(v, lo, hi):
        return ge(v, lo) * lt(v, hi)

    def fill(a, colour):
        c = srgb(colour)
        for i in range(3):                # a channel at a time: the picture is large
            col[:, :, i] += (c[i] - col[:, :, i]) * a

    black = (16, 16, 19)
    top = np.maximum(ge(z, 0.60), np.maximum(lt(y, -2.0), ge(y, 1.92)))
    if k["style"] == 0:
        # Red: a dark wedge rising along the doors to the tail, pinstriped;
        # twin stripes over the top; a slash behind the front wheels; the
        # tail itself red again.
        d = z - (0.30 + 0.20 * (y + 0.95) + 0.10 * np.maximum(y - 0.6, 0))
        wedge = ge(y, -0.99)
        fill(wedge * lt(d, 0), dark)
        fill(wedge * band(d, 0.0, 0.035), light)
        fill(wedge * band(d, 0.055, 0.075), accent)
        fill(top * band(ax, 0.045, 0.175) * ge(d, 0.075), light)
        fill(top * band(ax, 0.20, 0.225) * ge(d, 0.075), accent)
        fill(ge(y, 1.84) * ge(z, 0.2), base)
        s2 = y - 1.2 * z
        slash = band(z, 0.25, 0.86) * lt(y, -0.9) * ge(ax, 0.9)
        fill(band(s2, -2.02, -1.90) * slash, light)
        fill(band(s2, -1.88, -1.84) * slash, accent)
    elif k["style"] == 2:
        # The rear of the car another colour behind a line raked back from
        # the sill, edged twice; a hoop over the roof; the nose's middle.
        d = (0.15 + 0.9 * (z - 0.25)) - y
        fill(lt(d, 0.0), dark)
        fill(band(d, 0.0, 0.05), accent)
        fill(band(d, 0.08, 0.11), light)
        fill(top * band(y, -0.30, -0.12) * ge(d, 0.11), accent)
        fill(lt(y, -1.95) * lt(ax, 0.42) * ge(z, 0.3), dark)
    elif k["style"] == 3:
        # A belt along the flank, edged above and below; one broad stripe
        # over the top from nose to tail; the tail's lip.
        d = z - 0.52
        flank = ge(ax, 0.62) * band(y, -2.2, 1.95)
        fill(band(d, -0.10, 0.10) * flank, dark)
        fill(band(d, 0.10, 0.125) * flank, accent)
        fill(band(d, -0.125, -0.10) * flank, accent)
        fill(top * lt(ax, 0.20) * ge(z, 0.70), dark)
        fill(top * band(ax, 0.20, 0.235) * ge(z, 0.70), accent)
        fill(ge(y, 1.84) * ge(z, 0.82), accent)
    else:
        # Blue: a pale lower body cut on a falling line from the front wing
        # to the tail, an orange flash, one broad stripe off the centre.
        d = z - (0.74 - 0.20 * (y + 2.0) + 0.06 * np.sin((y + 0.4) * 1.6))
        fill(lt(d, 0), dark)
        fill(band(d, 0.0, 0.03), accent)
        fill(band(d, 0.05, 0.065), light)
        topb = top * lt(y, 1.90)                     # the stripe stops at the deck's end; the tail stays blue
        fill(topb * band(x, 0.16, 0.50) * ge(d, 0.065), light)
        fill(topb * band(x, 0.54, 0.575) * ge(d, 0.065), accent)
        fill(topb * band(x, -0.575, -0.54) * ge(d, 0.065), accent)
        s2 = y + 1.3 * z
        fill(band(s2, 2.55, 2.70) * ge(z, 0.3) * band(y, 0.75, 1.93) * ge(ax, 0.5) * ge(d, 0.065), light)
        fill(ge(y, 1.84) * band(z, 0.845, 0.86), accent)
    hatch = (((y * 22 + z * 22) % 1.0) < 0.42).astype(np.float32)
    if k["style"] == 0:
        fill(wedge * band(d, 0.095, 0.20) * hatch * np.clip((0.20 - d) / 0.105, 0, 1) * lt(y, 1.80) * lt(z, 0.86) * 0.85, light)
    elif k["style"] == 1:
        fill(band(d, 0.085, 0.19) * hatch * np.clip((0.19 - d) / 0.105, 0, 1) * lt(z, 0.86) * ge(ax, 0.7) * 0.85, accent)
    fill(lt(z, 0.215) * lt(y, -1.0), black)                                    # the bumper's lower lip
    fill(lt(y, -2.05) * lt(z, 0.455) * lt(ax, 0.94) * ge(ax, 0.585 - 0.3 * (z - 0.15)), black)   # round the ducts
    fill(lt(z, 0.245) * band(y, -1.02, 0.9), black)                            # the sills
    fill(band(z, 0.245, 0.257) * band(y, -0.97, 0.66), accent)
    del d, top, hatch
    # Panels that are not the body: wing (bare weave with a wordmark), endplates, sun strip, mirrors.
    for name, colour in (("WING", wing_ink), ("FLAP", wing_ink), ("END_L", base), ("END_R", base), ("BANNER", light),
                         ("SOLID", accent), ("UNDER", (14, 14, 16))):
        x0, y0, w, h = PANEL[name]
        cv.c[y0:y0 + h, x0:x0 + w] = srgb(colour)
    x0, y0, w, h = PANEL["WING"]
    yy, xx = np.mgrid[0:h, 0:w]
    weave = (((xx + yy) % 2) * 0.008 + ((xx - yy) % 4 == 0) * 0.006).astype(np.float32)
    cv.c[y0:y0 + h, x0:x0 + w] += weave[..., None]

    def at(panel, a, b):
        return to_px(panel, a, b)

    def word(panel, name, a, b, h, colour, fit=None, turn=None, plate=None, pad=0.35, slant=0.0, r=0.25):
        """A wordmark `h` metres tall centred on (a, b) of a panel; `plate`
        a colour for a box behind it."""
        px, py = at(panel, a, b)
        sc = SCALE[panel]
        t = TURN[panel] if turn is None else turn
        if colour is None:                # whichever of light and ink reads on what is there
            here = srgb(plate) if plate is not None else cv.c[int(np.clip(py, 0, SIZE - 1)), int(np.clip(px, 0, SIZE - 1))]
            colour = light if float(here @ np.array([0.3, 0.6, 0.1], np.float32)) < 0.5 else ink
        m = masks[name]
        wpx = h * sc * m.shape[1] / m.shape[0]
        if fit and wpx > fit * sc:
            h *= fit * sc / wpx
            wpx = fit * sc
        if plate is not None:
            cv.shape(px, py, wpx / 2 + h * sc * (pad + 0.25), h * sc * (0.5 + pad), plate, r=h * sc * r, slant=slant, turn=t)
        cv.word(name, px, py, h * sc, colour, turn=t)

    def box(panel, a, b, w, h, colour, r=0.02, turn=None, slant=0.0, kind="box", alpha=1.0):
        px, py = at(panel, a, b)
        sc = SCALE[panel]
        cv.shape(px, py, w * sc / 2, h * sc / 2, colour, r=r * sc, slant=slant, turn=TURN[panel] if turn is None else turn,
                 kind=kind, alpha=alpha)

    def seam(panel, pts, width=2.4):
        """A panel line: a dark groove with a light edge beside it."""
        q = [at(panel, a, b) for a, b in pts]
        cv.line([(px + 1.2 * K, py + 1.2 * K) for px, py in q], width * 0.8 * K, (255, 255, 255), alpha=0.16)
        cv.line(q, width * K, (6, 6, 8), alpha=0.9)

    def block(panel, name, a, b, h, fg, bg, edge, fit=None, slant=0.0, turn=None):
        """A wordmark in a box with a border."""
        px, py = at(panel, a, b)
        sc = SCALE[panel]
        t = TURN[panel] if turn is None else turn
        m = masks[name]
        wpx = h * sc * m.shape[1] / m.shape[0]
        if fit and wpx > fit * sc:
            h *= fit * sc / wpx
            wpx = fit * sc
        hw, hh = wpx / 2 + h * sc * 0.55, h * sc * 0.85
        cv.shape(px, py, hw + 0.007 * sc, hh + 0.007 * sc, edge, r=h * sc * 0.3, slant=slant, turn=t)
        cv.shape(px, py, hw, hh, bg, r=h * sc * 0.24, slant=slant, turn=t)
        cv.word(name, px, py, h * sc, fg, turn=t)

    def roundel(panel, a, b, d, ring, core, turn=None):
        box(panel, a, b, d, d, light, kind="oval", turn=turn)
        box(panel, a, b, d * 0.86, d * 0.86, ring, kind="oval", turn=turn)
        box(panel, a, b, d * 0.56, d * 0.56, light, kind="oval", turn=turn)
        box(panel, a, b, d * 0.30, d * 0.30, core, kind="oval", turn=turn)

    def pin(panel, a, b):
        box(panel, a, b, 0.036, 0.036, (20, 20, 22), kind="oval")
        box(panel, a, b, 0.022, 0.022, (190, 192, 196), kind="oval")

    def number(panel, a, b, size, turn=None, plate=light, colour=ink):
        px, py = at(panel, a, b)
        here = cv.c[int(np.clip(py, 0, SIZE - 1)), int(np.clip(px, 0, SIZE - 1))]
        if float(here @ np.array([0.3, 0.6, 0.1], np.float32)) > 0.6:      # on a pale ground, a dark panel
            plate, colour = ink, light
        box(panel, a, b, size * 1.25, size * 1.25, plate, r=size * 0.16, turn=turn)
        word(panel, k["number"], a, b, size * 0.82, colour, fit=size * 0.95, turn=turn)

    # Seams, fillers and pins.
    for side in ("SIDE_L", "SIDE_R"):
        seam(side, [(-0.80, 0.25), (-0.80, 0.85)])
        seam(side, [(0.27, 0.25), (0.27, 0.86), (0.24, 1.10)])
        seam(side, [(-2.03, 0.23), (-2.06, 0.50), (-2.02, 0.66)])
        seam(side, [(1.83, 0.30), (1.83, 0.93)])
        seam(side, [(-1.04, 0.84), (-1.06, 0.50)], 1.2)
        box(side, -0.70, 0.19, 0.05, 0.05, (200, 30, 20), kind="oval")           # air-jack point
        box(side, -0.70, 0.19, 0.03, 0.03, (30, 30, 32), kind="oval")
        pin(side, -1.80, 0.70)
        pin(side, 1.90, 0.80)
        pin(side, 0.80, 0.80)
    # the fuel filler, on the left only, with its ring
    box("SIDE_L", FILLER[0], FILLER[1], 0.13, 0.13, (8, 8, 10), kind="oval")       # the filler's surround
    seam("TOP", [(xx, nose_y(xx) + 0.17) for xx in np.linspace(-0.62, 0.62, 13)])
    for s in (-1, 1):
        seam("TOP", [(s * XV(yy), yy) for yy in np.linspace(-2.2, -1.05, 10)], 1.3)
        seam("TOP", [(s * 0.80, 0.37), (s * 0.60, 0.37), (s * 0.57, 0.20)], 1.3)
        seam("TOP", [(s * 0.58, -0.36), (s * 0.60, 0.20)], 1.3)
        seam("TOP", [(s * (XV(yy) + 0.05), yy) for yy in np.linspace(0.45, 1.86, 8)], 1.3)
        for a, b in ((0.60, -2.05), (0.66, -1.15), (0.80, 0.50), (0.74, 1.80)):
            pin("TOP", s * a, b)
    seam("TOP", [(-0.80, 1.68), (0.80, 1.68)])
    seam("TOP", [(-0.56, 0.37), (0.56, 0.37)])
    seam("TOP", [(-0.25, -0.25), (0.25, -0.25), (0.25, 0.18), (-0.25, 0.18), (-0.25, -0.25)], 1.2)   # roof hatch
    # Numbers.
    for side in ("SIDE_L", "SIDE_R"):
        number(side, -0.22, 0.585, 0.33)
    if shape == "B":                                     # on the fin, both sides
        for side in ("SIDE_L", "SIDE_R"):
            number(side, 1.22, 1.128, 0.125)
    number("TOP", 0.50, -1.80, 0.23, turn=3)             # bonnet, read from ahead
    number("TOP", -0.36, 0.02, 0.30, turn=1)             # roof, read from behind
    # Title sponsor.
    for side in ("SIDE_L", "SIDE_R"):
        word(side, title, -0.30, 0.172, 0.075, light, fit=0.9)
        word(side, "RACING", 0.38, 0.172, 0.036, accent)
        word(side, "ONDRAX", 0.72, 0.172, 0.04, light, fit=0.2)
        word(side, "BREVIK", -0.84, 0.172, 0.034, light, fit=0.18)
    word("TOP", title, 0.0, -1.385, 0.13, None, turn=3, fit=0.62,
         plate=base if k["style"] == 0 else light, pad=0.22)
    word("TOP", "BREVIK", 0.36, 0.02, 0.085, ink, turn=1, fit=0.34, plate=light, pad=0.3)
    word("TOP", "VOLTERN", 0.0, -2.27, 0.06, ink, turn=3, fit=0.5, plate=light, pad=0.28)
    for sx in (-1, 1):
        box("TOP", sx * 0.44, -2.185, 0.13, 0.11, light, r=0.02, turn=3)
        word("TOP", k["number"], sx * 0.44, -2.185, 0.085, ink, turn=3, fit=0.105)
        word("TOP", "BREVIK" if sx > 0 else "ZORVANE", sx * 0.64, -1.36, 0.042, None, turn=3, fit=0.22)
        word("TOP", "QUELTA" if sx > 0 else "DRUMMEL", sx * 0.92, -1.08, 0.04, None, turn=3, fit=0.2)
        word("FRONT", "TAVRIN" if sx > 0 else "CINDREL", sx * 0.78, 0.165, 0.035, light, fit=0.22)
    word("WING", title, 0.0, 0.17, 0.20, None, fit=1.35)
    word("FLAP", title, 0.0, 0.352, 0.105, None, fit=0.75)
    word("FLAP", k["number"], 0.80, 0.352, 0.10, accent, fit=0.14)
    word("FLAP", k["number"], -0.80, 0.352, 0.10, accent, fit=0.14)
    word("WING", "ONDRAX", 0.80, 0.16, 0.055, accent, fit=0.2)
    word("WING", "BREVIK", -0.80, 0.16, 0.045, accent, fit=0.2)
    for end in ("END_L", "END_R"):
        box(end, 0.33, 0.06, 0.19, 0.17, light, r=0.02)
        word(end, k["number"], 0.33, 0.06, 0.12, ink, fit=0.15)
        word(end, "BREVIK", 0.10, 0.07, 0.05, light, fit=0.22)
        word(end, "ZORVANE", 0.14, -0.03, 0.035, accent, fit=0.3)
    # The sun strip (the banner's own rectangle: 1.1 m by 0.16 m).
    bx, by, bw, bh = PANEL["BANNER"]
    cv.word(title, bx + bw * 0.42, by + bh * 0.5, bh * 0.62, ink)
    cv.shape(bx + bw * 0.88, by + bh * 0.5, bh * 0.55, bh * 0.38, base if scheme != "white" else dark, r=6 * K)
    cv.word(k["number"], bx + bw * 0.88, by + bh * 0.5, bh * 0.52, light)
    cv.word("RACING", bx + bw * 0.09, by + bh * 0.5, bh * 0.26, accent if k["style"] == 1 else (196, 14, 20) if scheme == "red" else dark)
    # Small decals: stacks ahead of the front wheel, on the door's front, behind the rear wheel, the sill.
    for side in ("SIDE_L", "SIDE_R"):
        word(side, "ONDRAX", -2.17, 0.52, 0.045, ink, fit=0.2, plate=accent, pad=0.3)
        word(side, "BREVIK", -2.17, 0.42, 0.036, None, fit=0.2)
        word(side, "TAVRIN", -2.17, 0.345, 0.034, None, fit=0.2)
        word(side, "CINDREL", -1.36, 0.862, 0.03, None, fit=0.3)
        # door, forward of the number
        word(side, "VOLTERN", -0.64, 0.74, 0.055, light, fit=0.34, plate=(20, 20, 24), pad=0.3, slant=0.2)
        word(side, "HALSTEAD", -0.64, 0.645, 0.036, None, fit=0.32)
        word(side, "PELLORIN", -0.63, 0.565, 0.05, None, fit=0.3)
        word(side, "FENNHOLT", -0.62, 0.485, 0.036, None, fit=0.28)
        # door, behind the number
        word(side, "ZORVANE", 0.10, 0.705, 0.04, None, fit=0.3)
        word(side, "JORVEX", 0.10, 0.50, 0.06, ink, fit=0.26, plate=accent, pad=0.28, slant=0.25)
        word(side, "QUELTA", 0.09, 0.40, 0.05, None, fit=0.24)
        word(side, "GT", -0.22, 0.80, 0.04, ink, fit=0.3, plate=accent, pad=0.3)
        if k["driver"]:
            word(side, k["driver"], -0.10, 1.135, 0.03, light, fit=0.42)
        box(side, -0.37, 1.135, 0.06, 0.036, (240, 240, 236), r=0.003)
        box(side, -0.39, 1.135, 0.02, 0.036, (20, 120, 70), r=0.0)
        box(side, -0.35, 1.135, 0.02, 0.036, (240, 170, 0), r=0.0)
        # rear quarter and behind the rear wheel
        word(side, "DRUMMEL", 1.87, 0.74, 0.04, light, fit=0.13, plate=(180, 20, 24) if k["style"] == 1 else (20, 20, 24), pad=0.3)
        word(side, "VELQUIST", 1.87, 0.65, 0.03, None, fit=0.16)
        word(side, "MYRKWELL", 1.87, 0.59, 0.03, None, fit=0.16)
        word(side, "ONDRAX", 1.87, 0.50, 0.04, accent, fit=0.16)
        # an emblem or two: a ring and a chevron
        box(side, 0.45, 0.60, 0.12, 0.12, light, kind="oval")
        box(side, 0.45, 0.60, 0.085, 0.085, (20, 90, 160) if k["style"] == 0 else (200, 20, 30), kind="oval")
        box(side, 0.45, 0.60, 0.035, 0.035, light, kind="oval")
        word(side, "BRAKES", 0.45, 0.515, 0.022, None, fit=0.16)
    teal, plum = (0, 132, 124), (120, 28, 96)
    for side in ("SIDE_L", "SIDE_R"):
        # a row along the door's foot, and more round the wheels
        block(side, "CINDREL", -0.60, 0.315, 0.042, ink, light, accent, fit=0.2)
        roundel(side, -0.40, 0.315, 0.085, teal, accent)
        block(side, "TAVRIN", -0.18, 0.315, 0.042, light, teal, light, fit=0.2, slant=0.2)
        block(side, "DRUMMEL", 0.10, 0.315, 0.042, light, plum, accent, fit=0.2)
        block(side, "MYRKWELL", 0.37, 0.33, 0.036, ink, accent, ink, fit=0.2)
        block(side, "QUELTA", -2.17, 0.265, 0.036, light, teal, light, fit=0.17)
        roundel(side, 0.76, 0.52, 0.07, accent, ink)
    block("TOP", "JORVEX", 0.0, -2.115, 0.04, ink, accent, ink, turn=3, fit=0.3, slant=0.2)
    for sx in (-1, 1):
        roundel("TOP", sx * 0.90, 1.02, 0.09, teal if sx > 0 else plum, accent, turn=1)
        block("TOP", "FENNHOLT" if sx > 0 else "MYRKWELL", sx * 0.36, 0.26, 0.036, ink, light, accent, turn=1, fit=0.3)
        block("TOP", "CINDREL" if sx > 0 else "TAVRIN", sx * 0.36, -1.20, 0.04, light, teal if sx > 0 else plum, light, turn=3, fit=0.26)
    block("REAR", "ZORVANE", PLATE[0], PLATE[1], 0.036, ink, light, accent, fit=0.3)   # on the plate in the tail's band
    rx = 0.29 if "tail" in k else 0.20                   # clear of a driver's name, which is set larger
    roundel("REAR", rx, 0.862, 0.06, teal, accent)
    roundel("REAR", -rx, 0.862, 0.06, plum, accent)
    # Bonnet and top: small marks either side.
    word("TOP", "ONDRAX", -0.50, -1.72, 0.05, ink, turn=3, fit=0.26, plate=accent, pad=0.3)
    word("TOP", "PELLORIN", -0.50, -1.86, 0.04, None, turn=3, fit=0.26)
    word("TOP", "HALSTEAD", 0.86, 1.30, 0.045, None, turn=1, fit=0.3)
    word("TOP", "VOLTERN", -0.86, 1.30, 0.045, None, turn=1, fit=0.3)
    # Nose: marks on the bumper's corners, a tow arrow.
    tx = 0.52
    box("FRONT", tx, 0.33, 0.09, 0.05, (220, 30, 20), kind="tri", turn=1)
    # Tail: the beam carries two marks, the number and a tow arrow.
    if "tail" not in k:                                  # car 7's band is the page's: the player's name (0.072 m tall, `name.rs`)
        word("REAR", title, 0.0, 0.862, 0.06, light, fit=0.6)
    word("REAR", "VOLTERN", 0.46, 0.432, 0.05, light, fit=0.34)
    word("REAR", "HALSTEAD", -0.42, 0.432, 0.04, light, fit=0.34)
    box("REAR", 0.16, 0.432, 0.11, 0.08, light, r=0.015)
    word("REAR", k["number"], 0.16, 0.432, 0.062, ink, fit=0.085)
    word("REAR", "GT", -0.16, 0.432, 0.034, ink, fit=0.13, plate=accent, pad=0.3)
    word("REAR", "BREVIK", 0.76, 0.862, 0.034, light, fit=0.18)      # on the lip's corners, clear of the band
    word("REAR", "ONDRAX", -0.76, 0.862, 0.034, accent, fit=0.18)
    return np.clip(cv.c, 0, 1, out=cv.c)


def write_picture(col, path, quality=90):
    size = col.shape[0]
    img = bpy.data.images.new(os.path.basename(path), size, size, alpha=False)
    px = np.ones((size, size, 4), np.float32)
    px[:, :, :3] = col[::-1]
    img.pixels.foreach_set(px.reshape(-1))
    del px
    img.filepath_raw = path
    img.file_format = "JPEG"
    img.save(filepath=path, quality=quality)
    bpy.data.images.remove(img)
    log("wrote", path, f"{os.path.getsize(path) / 1024:.0f} KB")


def tyre_picture(masks, path):
    """Two pictures of the slick. `path`: the outer wall alone as a strip, a
    third of the way round (the maker's name, a small line, a thin stripe
    under the shoulder), rows from the bead up. `_blur`: the whole section
    as it looks turning, rows from the bead over the shoulder to the
    tread's middle (WALL_V, TREAD_V): the wall's lettering drawn out into
    rings, the shoulder left as moulded (the darkest), the tread a matt
    scrubbed band a little paler with a dark edge of picked-up rubber and
    long scuffs round it, which drift as the game turns it slowly."""
    w, h = 512, 128
    a = np.zeros((h, w, 3), np.float32)
    a[:] = srgb((17, 17, 18))
    rows = np.arange(h)[:, None]
    a *= (1.0 + 0.10 * np.sin(rows / h * pi * 9.0))[:, :, None] ** 2     # moulding rings, faint
    a[int(h * 0.10):int(h * 0.10) + 2] = srgb((46, 46, 48))               # under the shoulder (row 0 is the wall's top)
    a[int(h * 0.13):int(h * 0.13) + 4] = srgb((176, 140, 12))             # a thin stripe
    a[int(h * 0.86):int(h * 0.86) + 3] = srgb((44, 44, 46))               # the rim protector's edge
    cv = Canvas(masks, a)
    stretch = 0.66                                           # a texel is longer round the wall than up it
    for name, cx, hh, colour in (("TYRE", 150, 40, (138, 138, 134)), ("TYRE2", 390, 17, (96, 96, 94))):
        m = masks[name]
        ww = int(hh * m.shape[1] / m.shape[0] * stretch)
        cv.blend(cx - ww // 2, 62 - hh // 2, shrink(m, hh, ww), colour)
    out = cv.c[:h, :w]

    def save(name, px, to, quality):
        img = bpy.data.images.new(name, px.shape[1], px.shape[0], alpha=False)
        full = np.ones((px.shape[0], px.shape[1], 4), np.float32)
        full[:, :, :3] = px
        img.pixels.foreach_set(full.ravel())
        img.filepath_raw = to
        img.file_format = "JPEG"
        img.save(filepath=to, quality=quality)
        bpy.data.images.remove(img)

    save("tyrewall", out[::-1], path, 88)
    # The section turning. Rows upward: v from 0 at the bead.
    bw, bh = 64, 256
    v = (np.arange(bh) + 0.5) / bh
    ring = out[::-1].mean(axis=1)                             # the wall's rings, bead first
    px = np.zeros((bh, bw, 3), np.float32)
    wall_rows = v < WALL_V
    for k in range(3):
        px[wall_rows, :, k] = np.interp(v[wall_rows] / WALL_V, (np.arange(h) + 0.5) / h, ring[:, k])[:, None]
    black = np.array(srgb((14, 14, 15)), np.float32)
    worn = np.array(srgb((26, 26, 28)), np.float32)           # the scrubbed band: matt, a little grey-blue
    edge = np.array(srgb((9, 9, 10)), np.float32)           # pick-up at the band's edge
    rng = np.random.default_rng(7)
    t = np.clip((v - TREAD_V) / (1.0 - TREAD_V), 0, 1)        # 0 at the tread's edge, 1 at its middle
    band = np.clip((t - 0.04) / 0.10, 0, 1)
    tone = black[None, :] * (1 - band[:, None]) + worn[None, :] * band[:, None]
    lip = np.exp(-((t - 0.07) / 0.035) ** 2)
    tone = tone * (1 - 0.8 * lip[:, None]) + edge[None, :] * 0.8 * lip[:, None]
    # Rings of wear: each row its own shade, smoothed a little up the section.
    rings = rng.normal(0, 1, bh)
    rings = np.convolve(np.pad(rings, 6, mode="edge"), np.hanning(13) / np.hanning(13).sum(), mode="valid") * 2.2
    # Long scuffs: noise drawn out a quarter of the way round (the picture wraps).
    scuff = rng.normal(0, 1, (bh, bw))
    kernel = np.ones(20) / 20
    scuff = np.stack([np.convolve(np.concatenate([row[-10:], row, row[:10]]), kernel, mode="same")[10:-10] for row in scuff])
    up = np.hanning(9) / np.hanning(9).sum()
    scuff = np.stack([np.convolve(np.pad(col, 4, mode="edge"), up, mode="valid") for col in scuff.T]).T * 2.4
    shade = 1.0 + band[:, None] * (0.10 * rings[:, None] + 0.55 * scuff)
    above = v >= WALL_V
    px[above] = (tone[:, None, :] * np.clip(shade, 0.55, 1.6)[:, :, None])[above]
    save("tyrewall_blur", px, path.replace(".jpg", "_blur.jpg"), 92)


def small_picture(kind):
    """Small pictures for the wheels. `streak1` to `streak3`: one pair of
    spokes in polar coordinates (across: the 72 degrees to the next pair;
    up: from a spoke's root to its end), drawn out round the wheel over the
    arc a shutter leaves at about 60, 120 and 250 km/h; the alpha is how
    much of the time a spoke covers that place, so the disc and the
    caliper show through where the eye sees them through a turning wheel.
    `disc`: a brake disc's face, ground rings and a few curved slots."""
    if kind.startswith("streak"):
        arc = rad(SPOKE_ARC[int(kind[-1]) - 1])
        w, h, over = 64, 64, 8
        pitch = 2 * pi / SPOKES
        r = lerp(SPOKE_R[0], SPOKE_R[1], (np.arange(h) + 0.5) / h)[:, None]
        ang = ((np.arange(w * over) + 0.5) / (w * over) - 0.5) * pitch
        cover = np.zeros((h, w * over), np.float32)
        ridge = np.zeros((h, w * over), np.float32)
        for mid in (-SPLAY, SPLAY, -SPLAY - pitch, SPLAY + pitch, -SPLAY + pitch, SPLAY - pitch):
            d = np.abs(ang[None, :] - mid) * r
            half = spoke_half(r) * 1.12                    # a flank shows beside the face from most sides
            cover = np.maximum(cover, (d < half).astype(np.float32))
            ridge = np.maximum(ridge, np.clip(1 - d / half, 0, 1))
        n = int(round(min(arc, pitch) / pitch * w * over))
        if n >= w * over:
            cover[:] = cover.mean(axis=1, keepdims=True)
            ridge[:] = ridge.mean(axis=1, keepdims=True)
        elif n > 1:
            kernel = np.ones(n, np.float32) / n
            wrap = lambda row: np.convolve(np.concatenate([row[-n:], row, row[:n]]), kernel, mode="same")[n:-n]
            cover = np.stack([wrap(row) for row in cover])
            ridge = np.stack([wrap(row) for row in ridge])
        cover = cover.reshape(h, w, over).mean(axis=2)
        ridge = ridge.reshape(h, w, over).mean(axis=2)
        lit = ridge / np.maximum(cover, 1e-3)              # of what covers here, how much is a spoke's face near its ridge
        t = ((np.arange(h) + 0.5) / h)[:, None]
        g = (0.26 + 0.16 * t) * (0.60 + 0.80 * np.clip(lit, 0, 1))
        px = np.ones((h, w, 4), np.float32)
        px[:, :, 0], px[:, :, 1], px[:, :, 2] = g, g, g * 1.03
        px[:, :, 3] = np.clip(cover * 1.04, 0, 1)
    else:
        w, h = 64, 32
        v, u = np.mgrid[0:h, 0:w]
        u, v = (u + 0.5) / w, (v + 0.5) / h
        slot = (np.abs(((u - v * 0.5) % 1.0) - 0.5) < 0.035) & (v > 0.12) & (v < 0.88)
        g = np.where(slot, 0.07, 0.30 + 0.025 * np.sin(v * 53) + 0.05 * (v - 0.5))
        px = np.ones((h, w, 4), np.float32)
        px[:, :, 0], px[:, :, 1], px[:, :, 2] = g * 1.02, g, g * 0.97
    img = bpy.data.images.new(kind, w, h, alpha=True)
    img.pixels.foreach_set(px.ravel())
    img.pack()
    return img


def weave_picture(path, size=128):
    """A twill weave, dark, for the bare carbon."""
    v, u = np.mgrid[0:size, 0:size]
    cells = 16
    cu, cv_ = u * cells // size, v * cells // size
    fu, fv = (u * cells / size) % 1, (v * cells / size) % 1
    warp = ((cu + cv_ // 2) % 2 == 0)
    shade = 0.5 + 0.5 * np.sin(np.where(warp, fv, fu) * pi)
    g = np.where(warp, 0.19 + 0.10 * shade, 0.17 + 0.06 * shade).astype(np.float32)
    img = bpy.data.images.new("weave", size, size, alpha=False)
    px = np.ones((size, size, 4), np.float32)
    px[:, :, 0], px[:, :, 1], px[:, :, 2] = g, g, g * 1.04
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = path
    img.file_format = "JPEG"
    img.save(filepath=path, quality=85)
    bpy.data.images.remove(img)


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


def ramp_picture(name, stops, n=64, across=False):
    """A strip of colour running up the picture (or across it) through
    `stops` (v, colour)."""
    px = np.ones((n, 2, 4), np.float32)
    vs = (np.arange(n) + 0.5) / n
    for k in range(3):
        px[:, :, k] = np.interp(vs, [t for t, c in stops], [c[k] for t, c in stops])[:, None]
    if across:
        px = np.ascontiguousarray(px.transpose(1, 0, 2))
    img = bpy.data.images.new(name, *((n, 2) if across else (2, n)), alpha=False)
    img.pixels.foreach_set(px.ravel())
    img.pack()
    return img


def core_picture(n=32):
    """Where a lamp's block glows: a hot core falling off to its edge. The
    page multiplies its brake glow (30 times white) by this, so the edge is
    a deep red and only the core burns out."""
    v, u = (np.mgrid[0:n, 0:n] + 0.5) / n
    d = np.maximum(np.abs(u - 0.5), np.abs(v - 0.5)) * 2
    g = (0.02 + 0.6 * (1 - d) ** 2.2) ** (1 / 2.2)        # the file is sRGB; the page reads it back to this
    px = np.ones((n, n, 4), np.float32)
    for k in range(3):
        px[:, :, k] = g
    img = bpy.data.images.new("lampcore", n, n, alpha=False)
    img.pixels.foreach_set(px.ravel())
    img.pack()
    return img


def make_materials(tex):
    M = {}
    M["Paint"] = material("Paint", (0.45, 0.02, 0.02), 0.28, 0.0, coat=1.0)
    M["Glass"] = material("Glass", (0.008, 0.01, 0.013), 0.03, 0.0, alpha=0.6)
    M["Dark"] = material("Underbody", (0.012, 0.012, 0.013), 0.85)
    M["Carbon"] = material("Carbon", (1, 1, 1), 0.34, 0.1, image=tex.get("weave"), coat=0.3)
    M["Mesh"] = material("Mesh", (0.02, 0.02, 0.02), 0.5, 0.4, image=wire_picture("mesh"), cutout=True, two_sided=True)
    M["NetWeb"] = material("NetWeb", (0.45, 0.03, 0.03), 0.8, emit=(0.045, 0.003, 0.003), two_sided=True)
    # Taillens was the smoked cover; the page makes whatever has this name glow
    # all over, which drew the lamp as a flat lit rectangle. It is now the
    # light guide inside the unit (the tail lamp), and the cover is Glass.
    M["Taillens"] = material("Taillens", (0.5, 0.012, 0.01), 0.25, emit=(1.0, 0.02, 0.01), strength=0.3)
    M["Indicator"] = material("Indicator", (0.85, 0.36, 0.02), 0.22)
    M["Fastener"] = material("Fastener", (0.74, 0.74, 0.76), 0.3, 1.0)
    M["Brakelight"] = material("Brakelight", (0.55, 0.01, 0.01), 0.3, emit=(1.0, 0.02, 0.01), strength=1.0,
                               emit_image=core_picture())
    # What the rear lamps throw on the tail and on the road (`lamp_spill`): two
    # sheets that are nothing until the page lights them (`effects.rs`, `lamps`).
    # Their picture is a ramp from black to white, written so that the page
    # reads it back straight: a corner's first coordinate is its brightness.
    ramp = ramp_picture("spill", [(t, (max((t - 0.02) / 0.96, 0.0) ** (1 / 2.2),) * 3) for t in np.linspace(0.02, 1.0, 50)],
                        across=True)
    for name in ("LampSpill", "RoadSpill"):
        M[name] = material(name, (1.0, 1.0, 1.0), 1.0, alpha=0.0, image=ramp)
    # The cover over a lamp unit: the page makes this name clear glass that keeps
    # its whole reflection (effects.rs, `lamps`) and does not light it.
    M["LampLens"] = material("LampLens", (0.35, 0.03, 0.03), 0.12, alpha=0.14)
    M["LampWall"] = material("LampWall", (0.018, 0.018, 0.02), 0.55)
    M["MeshWire"] = material("MeshWire", (0.16, 0.16, 0.17), 0.42, 1.0)
    M["HeatShield"] = material("HeatShield", (0.10, 0.10, 0.11), 0.42, 1.0)
    # What stands in the bay glows faintly of itself: the light that would
    # reach it through the mesh, which the page's ambient occlusion and the
    # car's shadow hull take away whole. Round the silencer it is brightest
    # where the barrel looks out and up at the opening.
    warm = lambda c: (c, c * 0.96, c * 0.90)
    M["Silencer"] = material("Silencer", (0.46, 0.44, 0.41), 0.45, 1.0, emit=(1, 1, 1), emit_image=ramp_picture("bounce", [
        (0.0, warm(0.21)), (0.10, warm(0.09)), (0.167, warm(0.0)), (0.667, warm(0.0)), (0.80, warm(0.11)),
        (0.917, warm(0.25)), (1.0, warm(0.21))], across=True))
    M["Subframe"] = material("Subframe", (0.60, 0.61, 0.63), 0.42, 1.0, emit=(0.05, 0.05, 0.055))
    M["ReflectorLit"] = material("ReflectorLit", (0.42, 0.42, 0.44), 0.15, 1.0, emit=(0.07, 0.07, 0.075))
    # A pipe from its mouth inward: straw, gold, bronze, blue, then steel.
    M["ExhaustPipe"] = material("ExhaustPipe", (1, 1, 1), 0.3, 1.0, image=ramp_picture("heat", [
        (0.0, (0.80, 0.72, 0.52)), (0.04, (0.78, 0.60, 0.30)), (0.09, (0.58, 0.36, 0.42)), (0.15, (0.30, 0.38, 0.66)),
        (0.25, (0.56, 0.58, 0.62)), (1.0, (0.50, 0.50, 0.51))]))
    M["ExhaustBore"] = material("ExhaustBore", (1, 1, 1), 0.9, 0.0, image=ramp_picture("soot", [
        (0.0, (0.30, 0.26, 0.22)), (0.12, (0.13, 0.12, 0.11)), (0.45, (0.02, 0.02, 0.02)), (1.0, (0.0, 0.0, 0.0))]))
    M["Reflector"] = material("Reflector", (0.42, 0.42, 0.44), 0.15, 1.0)
    M["ExhaustTip"] = material("ExhaustTip", (0.72, 0.70, 0.66), 0.18, 1.0)
    M["Rainlight"] = material("Rainlight", (0.4, 0.02, 0.01), 0.3, emit=(1.0, 0.04, 0.02), strength=0.6)
    M["Exhaust"] = material("Exhaust", (0.33, 0.24, 0.17), 0.42, 1.0)
    M["Headlamp"] = material("Headlamp", (0.9, 0.9, 0.9), 0.2, emit=(1.0, 0.97, 0.9), strength=3.0)
    # The cabin glows a little of itself (the critic's 12 and (c): "no cabin
    # behind it"; "a cabin lit enough to show seat and helmet"): it is a
    # recess, and the page's occlusion and the car's shadow hull leave it
    # black whatever its colours. The light that would come in at the windows.
    M["Interior"] = material("Interior", (0.035, 0.035, 0.038), 0.75, emit=(0.012, 0.012, 0.013))
    # The cage is mid grey: pale and glowing, its door bars were a white cross
    # brighter than the helmet in every window.
    M["Cage"] = material("Cage", (0.30, 0.305, 0.32), 0.4, 0.2, emit=(0.022, 0.022, 0.024))
    M["Seat"] = material("Seat", (0.03, 0.03, 0.033), 0.6, emit=(0.016, 0.016, 0.018))
    M["Harness"] = material("Harness", (0.55, 0.03, 0.03), 0.8, emit=(0.05, 0.004, 0.004))
    M["Suede"] = material("Suede", (0.10, 0.10, 0.105), 0.85, emit=(0.03, 0.03, 0.032))
    M["Display"] = material("Display", (0.05, 0.1, 0.12), 0.3, emit=(0.25, 0.8, 0.9), strength=1.5)
    M["Extinguisher"] = material("Extinguisher", (0.6, 0.03, 0.02), 0.4)
    M["Louvre"] = material("Louvre", (0.02, 0.02, 0.022), 0.45)
    M["Rubber"] = material("Rubber", (0.022, 0.022, 0.024), 0.82)
    # The page takes three quarters of these two names' shine away and
    # draws their pictures at 0.7 (main.rs): the pictures are painted for that.
    M["Tyrewall"] = material("Tyrewall", (1, 1, 1), 0.8, image=tex.get("tyre"))
    M["TyrewallBlur"] = material("TyrewallBlur", (1, 1, 1), 0.93, image=tex.get("tyreblur"))
    for stage in (1, 2, 3):
        M[f"Streak{stage}"] = material(f"Streak{stage}", (1, 1, 1), 0.42, 0.55, image=small_picture(f"streak{stage}"),
                                       soft=True, two_sided=True)
    M["Well"] = material("WheelWell", (0.022, 0.022, 0.024), 0.8, two_sided=True)
    M["RimLip"] = material("RimLip", (0.86, 0.87, 0.89), 0.18, 0.9)
    M["Wheel"] = material("Wheel", (0.25, 0.255, 0.27), 0.40, 0.6)
    M["Nut"] = material("WheelNut", (0.62, 0.62, 0.64), 0.28, 0.9)
    M["Disc"] = material("Disc", (1, 1, 1), 0.4, 0.5, image=small_picture("disc"))
    M["Bell"] = material("DiscBell", (0.05, 0.05, 0.055), 0.5, 0.7)
    M["Caliper"] = material("Caliper", (0.85, 0.55, 0.03), 0.4, 0.2)
    M["MirrorGlass"] = material("MirrorGlass", (0.25, 0.28, 0.3), 0.05, 1.0)
    M["Tow"] = material("TowHook", (0.8, 0.03, 0.02), 0.45)
    M["Lamp"] = material("LampHousing", (0.045, 0.045, 0.05), 0.22, 0.9)
    return M


# ---------------------------------------------------------------------------
# Pictures to look at.

EYE = (0.0, -0.20, 0.93)      # the driver's eyes, in Blender's frame; the game's is (0, 0.93, 0.20)
VIEW = {
    "side": ((16.0, -0.05, 0.9), (0, -0.05, 0.58), 85),
    "front34": ((2.7, -5.4, 0.6), (0.0, -0.5, 0.5), 45),
    "rear34": ((3.4, 5.2, 1.25), (0.0, 0.6, 0.5), 45),
    "chase": ((0.0, 6.6, 2.0), (0.0, -2.0, 0.6), "fov48"),          # the game's far and near chase cameras
    "chasenear": ((0.0, 5.0, 1.4), (0.0, -2.0, 0.6), "fov48"),
    "eye": (EYE, (0.0, -6.0, 0.72), "fov58"),                       # the driver's eye, as the game's inside view
    "chaseoff": ((1.6, 5.4, 1.5), (0.0, -1.0, 0.6), "fov48"),        # as in a turn, the car seen a little from its side
    "rearclose": ((1.1, 4.7, 0.8), (0.1, 2.0, 0.55), 50),
    "wheel": ((2.9, -2.25, 0.55), (1.0, -1.485, 0.40), 55),
    "cabin": ((-2.3, -1.9, 1.35), (0.0, -0.35, 0.85), 55),
    "cabinl": ((2.3, -1.6, 1.3), (0.0, -0.3, 0.85), 55),
    "screen": ((0.35, -2.9, 1.5), (0.0, -0.5, 0.85), 60),
    "door": ((5.5, -2.2, 1.1), (0.9, -0.2, 0.6), 60),
    "sider": ((-16.0, -0.05, 0.9), (0, -0.05, 0.58), 85),
    "doorr": ((-4.6, 2.6, 1.0), (-0.9, 0.2, 0.6), 60),
    "nose": ((1.7, -3.7, 0.95), (0.45, -2.0, 0.45), 60),
    "haunch": ((3.0, -0.3, 1.45), (0.9, 1.0, 0.7), 60),
    "low": ((3.2, 3.6, 0.35), (0.3, 1.2, 0.45), 50),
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


STAGE = {}


def sun_from(x, y):
    """Turns the sky so that its sun stands toward (x, y) from the car."""
    if not STAGE:
        return
    want = math.atan2(y, x)
    STAGE["mp"].inputs["Rotation"].default_value = (0, 0, STAGE["have"] - want)
    el = STAGE["el"]
    d = Vector((cos(want) * cos(el), sin(want) * cos(el), sin(el)))
    STAGE["sun"].rotation_euler = d.to_track_quat("Z", "Y").to_euler()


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
        # Blender's equirect: the picture's middle column looks along -x, and
        # columns to its right turn toward +y.
        az = (ix / w - 0.5) * 2 * pi
        el = (iy / h - 0.5) * pi
        have = math.atan2(sin(az), -cos(az))
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = img
        mp = nt.nodes.new("ShaderNodeMapping")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp.vector_type = "POINT"
        mp.inputs["Rotation"].default_value = (0, 0, -(want - have))
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
        nt.links.new(env.outputs["Color"], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = 0.8
        log(f"sky {sky}: sun at azimuth {math.degrees(have):.0f}, elevation {math.degrees(el):.0f} degrees")
        sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
        sun.data.energy = 7.0
        sun.data.color = (1.0, 0.86, 0.68)
        sun.data.angle = rad(3)
        d = Vector((cos(want) * cos(el), sin(want) * cos(el), sin(el)))
        sun.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        scene.collection.objects.link(sun)
        STAGE.update(mp=mp, sun=sun, have=have, el=el)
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
    scene.view_settings.look = "AgX - Punchy"
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 90
    return cam


def shoot(cam, where, names, suffix=""):
    scene = bpy.context.scene
    os.makedirs(where, exist_ok=True)
    for name in names:
        eye, at, lens = VIEW[name]
        # The low sun on the side the picture is taken from: ahead for the
        # views of the nose, behind for those of the tail.
        sun_from(0.8 if eye[0] >= 0 else -0.8, -0.6 if eye[1] < -0.5 else 0.6)
        cam.location = eye
        d = Vector(at) - Vector(eye)
        cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler() if name != "top" else (0, 0, rad(90))
        if isinstance(lens, str):
            cam.data.sensor_fit = "VERTICAL"
            cam.data.angle_y = rad(float(lens[3:]))
        else:
            cam.data.sensor_fit = "AUTO"
            cam.data.lens = lens
        glass = MATS["Glass"].node_tree.nodes["Principled BSDF"].inputs["Alpha"]
        was = glass.default_value
        if name == "eye":                   # the game does not draw the player's own glass from inside,
            glass.default_value = 0.0       # and the eye is inside the helmet and head, whose inside faces a
            cam.data.clip_start = 0.04      # game does not draw (back faces culled): the same here
            for o in bpy.data.objects:
                if o.type == "MESH" and o.name.startswith("driver"):
                    for m in o.data.materials:
                        m.use_backface_culling = True
        scene.render.filepath = os.path.join(where, f"{name}{suffix}.jpg")
        bpy.ops.render.render(write_still=True)
        glass.default_value = was
        cam.data.clip_start = 0.1
        log("picture", scene.render.filepath)


# ---------------------------------------------------------------------------

def count_triangles():
    n = 0
    for o in OBJECTS:
        if o.type == "MESH":
            o.data.calc_loop_triangles()
            n += len(o.data.loop_triangles)
    return n


def set_picture(m, path):
    """The paint's picture: its base colour, the material's own left white."""
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    t = nt.nodes.get("livery") or nt.nodes.new("ShaderNodeTexImage")
    t.name = "livery"
    t.image = bpy.data.images.load(path)
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Base Color"].default_value = (1, 1, 1, 1)


def export(path, objects, root=None):
    """Writes a glb. With `root`, everything hangs from that one node, whose
    own frame is z-up with the nose toward -y, as the Car Concept's is: the
    game moves a wheel node along its parent's z and steers it about z."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
    if root is not None:
        root.select_set(True)
        root.rotation_euler = (-pi / 2, 0, 0)
        bpy.context.view_layer.update()
    # No clear coat in the file: the game leaves it off (Bevy draws it in the
    # page as a grey film) and sets the paint's gloss itself. It is kept
    # for the pictures made here.
    coats = {}
    for m in MATS.values():
        b = m.node_tree.nodes.get("Principled BSDF")
        if b and b.inputs["Coat Weight"].default_value > 0:
            coats[m.name] = b.inputs["Coat Weight"].default_value
            b.inputs["Coat Weight"].default_value = 0.0
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=root is None,
                              export_image_format="AUTO", export_cameras=False, export_lights=False,
                              export_apply=False, export_tangents=False)
    for m in MATS.values():
        if m.name in coats:
            m.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = coats[m.name]
    if root is not None:
        root.rotation_euler = (0, 0, 0)
        bpy.context.view_layer.update()
    log("wrote", path, f"{os.path.getsize(path) / 1e6:.2f} MB")


def shadow_hull(body, path):
    """A light copy for casting shadows: the body's hull and four discs."""
    me = body.data.copy()
    o = bpy.data.objects.new("ShadowHull", me)
    bpy.context.scene.collection.objects.link(o)
    mod = o.modifiers.new("d", "DECIMATE")
    mod.ratio = 0.07
    dg = bpy.context.evaluated_depsgraph_get()
    low = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.clear()
    o.data = low
    low.materials.clear()
    low.materials.append(material("Shadow", (0.1, 0.1, 0.1), 0.8))
    for layer in list(low.uv_layers):
        low.uv_layers.remove(layer)
    bm = bmesh.new()
    for name, (x, y) in WHEELS.items():
        kind = "F" if "Front" in name else "R"
        h = TYRE_W[kind] / 2
        cx = x - math.copysign(TYRE_IN[kind], x)
        ring = lambda a: [(a, y + TYRE_R * cos(t), WZ + TYRE_R * sin(t)) for t in np.linspace(0, 2 * pi, 15)[:-1]]
        prism(bm, ring(cx - h), ring(cx + h))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    wm = bpy.data.meshes.new("ShadowWheels")
    bm.to_mesh(wm)
    bm.free()
    wm.materials.append(MATS["Shadow"])
    w = bpy.data.objects.new("ShadowWheels", wm)
    bpy.context.scene.collection.objects.link(w)
    low.calc_loop_triangles()
    wm.calc_loop_triangles()
    log("shadow hull", len(low.loop_triangles) + len(wm.loop_triangles), "triangles")
    export(path, [o, w])
    bpy.data.objects.remove(o)
    bpy.data.objects.remove(w)


def main():
    masks = None
    if not GREY:
        masks = render_masks({k: dict(text=v[0], bold=v[1], italic=v[2], spacing=v[3]) for k, v in WORDS.items()})
        log("lettering drawn:", len(masks), "labels")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    out = OUT or tempfile.mkdtemp(prefix="gtcar-out-")
    os.makedirs(out, exist_ok=True)
    tex = {}
    if masks:
        work = tempfile.mkdtemp(prefix="gtcar-tex-")
        tyre_picture(masks, os.path.join(work, "tyrewall.jpg"))
        weave_picture(os.path.join(work, "weave.jpg"))
        for key, name in (("tyre", "tyrewall.jpg"), ("tyreblur", "tyrewall_blur.jpg"), ("weave", "weave.jpg")):
            tex[key] = bpy.data.images.load(os.path.join(work, name))
            tex[key].pack()
    M = make_materials(tex)
    body = build_body([M["Paint"], M["Glass"], M["Dark"], M["Carbon"], M["Mesh"], M["Louvre"], M["Lamp"]])
    before = Surface(body)                 # the body before the tail's cuts, to set the tail's parts by
    carve(body, tail_cutters(M, before))
    surf = Surface(body)
    wing, mirrors, scoop = build_aero(M, surf)
    beam = build_faces(M, surf, before)
    build_cabin(M, body, surf)
    build_wheels(M)
    lay_uv(body, "body")
    lay_uv(wing, "wing")
    lay_uv(mirrors, "SOLID")
    lay_uv(beam, "REAR")                  # the tail's plate takes its place in the livery
    kits = build_kits(M, before, surf, opt("--shapes", "ABC"))
    for o in kits.get("B", [])[:2]:       # the ducktail and the fin: painted as the body is, by the way each face looks
        lay_uv(o, "body")
    if "C" in kits:                       # the low wing takes the wing's place in the livery
        high, NOTES["wing"] = NOTES["wing"], WING_C
        lay_uv(kits["C"][0], "wing")
        NOTES["wing"] = high
    for letter, parts in kits.items():
        node = bpy.data.objects.new("Shape" + letter, None)
        bpy.context.scene.collection.objects.link(node)
        OBJECTS.append(node)
        for o in parts:
            o.parent = node
        if CHECK and letter != opt("--shape", "A"):
            for o in parts:
                o.hide_render = True
    for o in OBJECTS:
        if o.type == "MESH":
            box_uv(o)
    log("triangles", count_triangles())
    if masks:
        P = body_positions(body)
        log("places found for the paint's texels")
        for scheme in SCHEMES:
            if ONLY and scheme not in ONLY:
                continue
            col = paint_livery(P, masks, scheme)
            if SCHEMES[scheme].get("half"):          # each texel the mean of four
                col = col.reshape(SIZE // 2, 2, SIZE // 2, 2, 3).mean(axis=(1, 3))
            write_picture(col, os.path.join(out, f"livery_{scheme}.jpg"))
            del col
        # The car's file carries no livery: the page gives each car its own
        # (`game.rs`, `repaint`), and the one inside was 1.1 MB never drawn.
        # Its paint is white in the file, to be multiplied by that picture.
        M["Paint"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (1, 1, 1, 1)
        root = bpy.data.objects.new("GTCar", None)
        bpy.context.scene.collection.objects.link(root)
        for o in OBJECTS:
            if o.parent is None:
                o.parent = root
        export(os.path.join(out, "gtcar.glb"), OBJECTS, root)
        shadow_hull(body, os.path.join(out, "gtcar_shadow.glb"))
        first = opt("--paint", (ONLY or ["red"])[0])
        if CHECK and os.path.exists(os.path.join(out, f"livery_{first}.jpg")):
            set_picture(M["Paint"], os.path.join(out, f"livery_{first}.jpg"))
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
        if opt("--steer") or opt("--bump"):        # the wheels turned and pushed up, to look at the arches
            for name in WHEELS:
                node = bpy.data.objects[name]
                node.location.z += float(opt("--bump", 0))
                if "Front" in name:
                    node.rotation_euler = (0, 0, rad(float(opt("--steer", 0))))
        # The wheels standing, or with `--blur` their stand-ins for speed
        # (`--stage 1|2|3`: which of the spokes' three).
        streak = "Streak" + opt("--stage", "1")
        for o in OBJECTS:
            if o.parent and o.parent.name in WHEELS:
                fast = o.name.endswith("Blur") or o.name.endswith(streak)
                slow = o.name.endswith(("Tyre", "Rim"))
                if "Streak" in o.name and not fast or (fast or slow) and fast != ("--blur" in ARGS):
                    o.hide_render = True
        cam = stage()
        names = VIEWS.split(",") if VIEWS else ["chase", "chasenear", "chaseoff", "rear34", "rearclose", "front34", "side",
                                                "wheel", "cabin", "eye", "top"]
        shoot(cam, CHECK, names)
        if masks and "--no-blue" not in ARGS:
            set_picture(M["Paint"], os.path.join(out, "livery_blue.jpg"))
            shoot(cam, CHECK, names if "--blue-all" in ARGS else [n for n in ("front34", "chase", "chasenear", "rear34") if n in names], "_blue")


main()
