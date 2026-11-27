# The body: curves along the car, then a section at each station.

W = curve([(-2.38, 0.90), (-2.2, 1.00), (-1.94, 1.075), (-1.485, 1.10), (-1.03, 1.085), (-0.9, 1.085),
           (0.7, 1.085), (0.86, 1.09), (1.314, 1.105), (1.77, 1.085), (2.0, 1.045), (2.22, 1.0)], 0.12)
ZS = curve([(-2.38, 0.50), (-2.2, 0.63), (-1.94, 0.80), (-1.7, 0.875), (-1.2, 0.878), (-0.92, 0.862),
            (-0.6, 0.85), (0.2, 0.86), (0.7, 0.93), (1.0, 0.98), (1.6, 0.99), (1.9, 0.975), (2.22, 0.96)], 0.2)
ZV = curve([(-2.38, 0.47), (-2.2, 0.55), (-1.9, 0.64), (-1.5, 0.735), (-0.92, 0.835), (-0.36, 0.86),
            (0.3, 0.87), (0.85, 0.885), (1.3, 0.895), (1.8, 0.905), (2.22, 0.915)], 0.2)
XV = curve([(-2.38, 0.60), (-1.9, 0.70), (-1.5, 0.73), (-0.92, 0.80), (-0.36, 0.85), (0.3, 0.84),
            (0.85, 0.76), (1.3, 0.72), (1.8, 0.70), (2.22, 0.69)], 0.25)
ZCF = curve([(-2.38, 0.49), (-2.2, 0.57), (-1.9, 0.66), (-1.5, 0.755), (-1.25, 0.82), (-1.0, 0.88)], 0.2)
ZCR = curve([(-0.60, 1.14), (-0.44, 1.178), (-0.1, 1.20), (0.3, 1.19), (0.9, 1.105), (1.5, 1.01),
             (1.95, 0.96), (2.22, 0.955)], 0.3)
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
    return low + top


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

def sheet(bm, rows, thick, mat=0):
    """A skin through a grid of points, given a thickness."""
    vs = [[bm.verts.new(p) for p in row] for row in rows]
    faces = []
    for a, b in zip(vs, vs[1:]):
        for j in range(len(a) - 1):
            f = bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
            f.material_index = mat
            faces.append(f)
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    bmesh.ops.solidify(bm, geom=faces, thickness=thick)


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
    for s in (-1, 1):
        sheet(bm, [[(s * 0.86, 1.80, 0.20), (s * 1.02, 1.80, 0.22)], [(s * 0.86, 2.26, 0.325), (s * 1.02, 2.20, 0.33)]], 0.01)
    new_object("Diffuser", bm, carbon)
    # Rear wing: two elements between endplates, hung from swan necks.
    wy, wz, span = 2.04, 1.235, 0.935
    main = [(0.0, 0.0), (0.03, 0.016), (0.12, 0.024), (0.24, 0.03), (0.335, 0.062), (0.332, 0.05), (0.24, 0.008),
            (0.12, -0.022), (0.04, -0.02)]
    flap = [(0.275, 0.075), (0.31, 0.094), (0.375, 0.125), (0.425, 0.168), (0.422, 0.155), (0.37, 0.108), (0.31, 0.078)]
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    A, B = prism(bm, [(-span, wy + y, wz + z) for y, z in main], [(span, wy + y, wz + z) for y, z in main], 0)
    NOTES["wing"] = (wy, wz, span)
    for s in (-1, 1):
        plate(bm, [(wy - 0.07, wz - 0.10), (wy - 0.03, wz + 0.075), (wy + 0.40, wz + 0.20), (wy + 0.455, wz + 0.19),
                   (wy + 0.44, wz - 0.03), (wy + 0.36, wz - 0.20), (wy + 0.06, wz - 0.20)],
              s * span, s * (span + 0.012), 0)
    wing = new_object("Wing", bm, [M["Paint"]])
    sharp(wing, 40)
    bm = bmesh.new()
    prism(bm, [(-span, wy + y, wz + z) for y, z in flap], [(span, wy + y, wz + z) for y, z in flap])
    box(bm, (-span, wy + 0.418, wz + 0.166), (span, wy + 0.424, wz + 0.19))          # gurney
    for s in (-1, 1):
        x = s * 0.40
        neck = [(1.74, 0.90), (1.80, 1.10), (1.90, wz + 0.075), (2.02, wz + 0.115), (wy + 0.14, wz + 0.10),
                (wy + 0.25, wz + 0.035), (wy + 0.10, wz + 0.026), (2.02, wz + 0.035), (1.95, wz - 0.03),
                (1.93, 1.10), (1.98, 0.90)]
        plate(bm, neck, x - 0.007, x + 0.007)
    o = new_object("WingMounts", bm, carbon)
    sharp(o, 40)
    # Mirrors on stalks.
    bm = bmesh.new()
    for s in (-1, 1):
        c = Vector((s * 1.02, -0.80, 0.955))
        mtx = Matrix.Translation(c) @ Matrix.Diagonal((0.105, 0.05, 0.062, 1.0))
        bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=1.0, matrix=mtx)
    for f in bm.faces:
        f.material_index = 1 if f.normal.y > 0.75 else 0
    mirrors = new_object("Mirrors", bm, [M["Paint"], M["MirrorGlass"]], keep=True)
    bm = bmesh.new()
    for s in (-1, 1):
        tube(bm, [(s * 0.86, -0.80, 0.86), (s * 0.96, -0.80, 0.94), (s * 1.0, -0.80, 0.95)], 0.012, 6)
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
    p0, p1 = Vector((0.05, -1.22, 0.845)), Vector((0.36, -0.86, 1.01))
    tube(bm, [p0, p1], 0.007, 5)
    tube(bm, [p1 + Vector((-0.02, -0.16, -0.068)), p1 + Vector((0.02, 0.14, 0.063))], 0.006, 5)
    new_object("Aerials", bm, [M["Dark"]])
    # Tow loops, front and rear.
    bm = bmesh.new()
    for c, n in ((Vector((0.52, nose_y(0.52) - 0.03, 0.20)), Vector((0, -1, 0))), (Vector((-0.55, 2.27, 0.42)), Vector((0, 1, 0)))):
        pts = [c + Vector((0.035 * cos(a), 0, 0.035 * sin(a))) + n * 0.03 for a in np.linspace(0, 2 * pi, 13)]
        tube(bm, pts, 0.008, 6)
        tube(bm, [c - n * 0.06, c + n * 0.03 - Vector((0, 0, 0.035))], 0.008, 6)
    new_object("TowHooks", bm, [M["Tow"]])
    return wing, mirrors, scoop


# ---------------------------------------------------------------------------
