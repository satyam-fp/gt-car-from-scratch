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
