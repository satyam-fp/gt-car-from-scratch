p='tools/gtcar.py'
s=open(p).read()
def rep(a,b_,n=1):
    global s
    assert s.count(a)==n, (s.count(a), a[:80])
    s=s.replace(a,b_)
def cut(a_start, a_end, new):
    global s
    i=s.index(a_start); j=s.index(a_end, i)
    s=s[:i]+new+s[j:]
# --- the cage behind the rear wheels: corners cut away
rep('''    if abs(y - Y_NOSE) < 1e-6:
        low[1] = (0.50, y, zf)''','''    if not arch and y > RA["y"] + RA["R"] - 1e-6:
        # Behind the rear wheels the bumper's corners are cut away, as a GT
        # car's are: the tyres show from behind, the arch is open at its back.
        low[1] = (0.70, y, zf)
        low[2] = (0.74, y, CUT_Z - 0.015)
        low[3] = (w - 0.04, y, CUT_Z - 0.005)
        low[4] = (w, y, CUT_Z + 0.035)
    if abs(y - Y_NOSE) < 1e-6:
        low[1] = (0.50, y, zf)''')
rep('''GROOVES = (-0.80, 0.27, 1.83)''','''CUT_Z = 0.47                      # how high the tail's corners are cut away behind the rear wheels
GROOVES = (-0.80, 0.27, 1.83)''')
rep('''    if y > 1.8:
        y -= 0.12 * (abs(x) / 1.0) ** 2.4 * sstep((y - 1.8) / 0.28)
    return (x, y, z)''','''    if y > 1.8:
        y -= (Y_TAIL - tail_y(x, z)) * sstep((y - 1.8) / 0.28)
    return (x, y, z)


def tail_y(x, z=0.62):
    """The tail's face: rounded in plan, tucked under at its foot and in at its top."""
    return Y_TAIL - 0.20 * (min(abs(x), 1.0) / 1.0) ** 2.2 - 0.07 * min(((z - 0.62) / 0.31) ** 2, 1.2)''')
rep('''def tail_y(x):
    return Y_TAIL - 0.12 * (min(abs(x), 1.0) / 1.0) ** 2.4


''','')
rep('''        for i in (a0, a1):
            for j in (1, 2, 3):
                edge(grid[i][j], grid[i][j + 1])[crease] = 1.0''','''        for i in (a0, a1):
            if i == i_ra1:
                continue                  # open at its back
            for j in (1, 2, 3):
                edge(grid[i][j], grid[i][j + 1])[crease] = 1.0''')
rep('''    for i in range(i_cowl, i_head):
        for j in (11, 12):
            cell[i, j].material_index = GLASS''','''    for i in range(i_ra1, n - 1):
        cell[i, 1].material_index = DARK
        cell[i, 2].material_index = DARK
        edge(grid[i][3], grid[i + 1][3])[crease] = 0.8
        edge(grid[i][4], grid[i + 1][4])[crease] = 0.6
    for i in range(i_cowl, i_head):
        for j in (11, 12):
            cell[i, j].material_index = GLASS''')
rep('''            edge(grid[i][j], grid[i][j + 1])[crease] = 0.75 if i else 0.6''','''            edge(grid[i][j], grid[i][j + 1])[crease] = (0.9 if j in (1, 2, 3) else 0.3) if i else 0.6''')
rep('''    recess(bm, crease, caps["tail"][0:5], 0.05, 0.08, DARK)
''','')
# --- carving the finished body
rep('''class Surface:''','''def rounded(x0, x1, z0, z1, r, n=4):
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


def tail_cutters(M):
    """The tail's lamp housings and the opening its pipes stand in."""
    cuts = []
    for s in (-1, 1):
        outline = rounded(min(s * LAMP_X[0], s * LAMP_X[1]), max(s * LAMP_X[0], s * LAMP_X[1]), LAMP_Z[0], LAMP_Z[1], 0.022)
        bm = bmesh.new()
        prism(bm, [(x, tail_y(x, z) - 0.075, z) for x, z in outline], [(x, Y_TAIL + 0.15, z) for x, z in outline])
        cuts.append((bm, M["Lamp"]))
    outline = rounded(-GRILLE_X, GRILLE_X, GRILLE_Z[0], GRILLE_Z[1], 0.03)
    bm = bmesh.new()
    prism(bm, [(x, tail_y(x, z) - 0.11, z) for x, z in outline], [(x, Y_TAIL + 0.15, z) for x, z in outline])
    cuts.append((bm, M["Dark"]))
    return cuts


LAMP_X, LAMP_Z = (0.42, 0.93), (0.705, 0.80)
GRILLE_X, GRILLE_Z = 0.40, (0.47, 0.645)


class Surface:''')
# --- tail furniture
cut('''    # The tail: a bumper beam across the foot of the recessed panel, lamps''', '''    # The mouth's grille, a wire mesh standing ahead of the dark behind it.''', '''    # The tail: lamp units in their housings (a reflector, a bar of LEDs, a
    # smoked lens over), a wire mesh in the middle opening with twin pipes
    # standing in a carbon surround, a rain light under it.
    def slab(bm, x0, x1, z0, z1, back, front, mat, n=5):
        """A block on the tail's curve: from `back` to `front` metres ahead of its face."""
        rows = [[(x, tail_y(x, z) + front, z) for x in [lerp(x0, x1, k / (n - 1)) for k in range(n)]] for z in (z0, z1)]
        sheet(bm, rows, 0, mat, off=(0, back - front, 0))

    bm = bmesh.new()
    zm = (LAMP_Z[0] + LAMP_Z[1]) / 2
    for s in (-1, 1):
        a, b = s * LAMP_X[0], s * LAMP_X[1]
        slab(bm, lerp(a, b, 0.03), lerp(a, b, 0.97), LAMP_Z[0] + 0.008, LAMP_Z[1] - 0.008, -0.075, -0.066, 2, n=7)   # reflector
        slab(bm, lerp(a, b, 0.07), lerp(a, b, 0.93), zm - 0.011, zm + 0.011, -0.07, -0.05, 1, n=7)                 # LEDs
        slab(bm, lerp(a, b, 0.01), lerp(a, b, 0.99), LAMP_Z[0] + 0.003, LAMP_Z[1] - 0.003, -0.012, -0.008, 0, n=7)  # lens
    new_object("RearLamps", bm, [M["Taillens"], M["Brakelight"], M["Reflector"]], smooth=False)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    xs = np.linspace(-GRILLE_X, GRILLE_X, 9)
    rows = [[bm.verts.new((x, tail_y(x, z) - 0.085, z)) for x in xs] for z in GRILLE_Z]
    for j in range(len(xs) - 1):
        f = bm.faces.new((rows[0][j], rows[0][j + 1], rows[1][j + 1], rows[1][j]))
        for loop in f.loops:
            loop[uv].uv = (loop.vert.co.x * MESH_UV, loop.vert.co.z * MESH_UV)
    new_object("TailMesh", bm, [M["Mesh"]], smooth=False)
    bm = bmesh.new()
    zp = (GRILLE_Z[0] + GRILLE_Z[1]) / 2
    yt = tail_y(0.12, zp)
    outline = rounded(-0.25, 0.25, zp - 0.075, zp + 0.075, 0.07)
    prism(bm, [(x, yt - 0.075, z) for x, z in outline], [(x, yt - 0.06, z) for x, z in outline], 2)      # the surround
    for x in (-0.12, 0.12):
        ring = lambda y, r: [(x + r * cos(a), y, zp + r * sin(a)) for a in np.linspace(0, 2 * pi, 21)[:-1]]
        prism(bm, ring(yt - 0.10, 0.050), ring(yt - 0.03, 0.050), 0, caps=False)       # the pipe, heat-stained
        prism(bm, ring(yt - 0.03, 0.050), ring(yt - 0.026, 0.057), 3, caps=False)      # a rolled tip
        prism(bm, ring(yt - 0.026, 0.057), ring(yt + 0.012, 0.057), 3, caps=False)
        prism(bm, ring(yt + 0.012, 0.057), ring(yt + 0.012, 0.049), 3, caps=False)
        prism(bm, ring(yt + 0.012, 0.049), ring(yt - 0.10, 0.045), 1, caps=False)      # the bore
        bm.faces.new([bm.verts.new(p) for p in ring(yt - 0.10, 0.045)]).material_index = 1
    new_object("Exhausts", bm, [M["Exhaust"], M["Dark"], M["Carbon"], M["ExhaustTip"]])
    bm = bmesh.new()
    yr = tail_y(0, 0.40)
    box(bm, (-0.022, yr - 0.02, 0.36), (0.022, yr + 0.006, 0.445), 1)
    box(bm, (-0.012, yr + 0.006, 0.368), (0.012, yr + 0.011, 0.437), 0)
    new_object("RainLight", bm, [M["Rainlight"], M["Lamp"]], smooth=False)
''')
rep('''    return beam


def build_cabin''','''    return None


def build_cabin''')
# diffuser: tunnels inside the body's width
cut('''    # Diffuser: strakes under the rising floor, a lip behind.''', '''    # Rear wing: two elements between endplates, hung from swan necks.''', '''    # Diffuser: the floor rises under the tail (the body's own); a few deep
    # strakes of different lengths divide it, the outer walls tied into the
    # bumper's cut corners.
    bm = bmesh.new()
    for x, y0, ztop in ((0.70, 1.50, CUT_Z - 0.02), (0.47, 1.66, 0.335), (0.235, 1.44, 0.335)):
        for s in (-1, 1):
            yr = tail_y(x, 0.33) + 0.015
            plate(bm, [(y0, 0.060), (yr, 0.060), (yr + 0.012, ztop), (yr - 0.14, ztop - 0.012), (y0 + 0.04, 0.086)],
                  s * x - 0.007, s * x + 0.007)
    new_object("Diffuser", bm, carbon)
''')
rep('(Vector((-0.30, Y_TAIL + 0.03, 0.345)), Vector((0, 1, 0)))','(Vector((-0.58, tail_y(0.58, 0.39) + 0.02, 0.39)), Vector((0, 1, 0)))')
# materials
rep('''    M["Rainlight"] = material(''','''    M["Reflector"] = material("Reflector", (0.75, 0.75, 0.78), 0.12, 1.0)
    M["ExhaustTip"] = material("ExhaustTip", (0.72, 0.70, 0.66), 0.18, 1.0)
    M["Rainlight"] = material(''')
rep('M["Taillens"] = material("Taillens", (0.035, 0.002, 0.002), 0.08, coat=0.5)','M["Taillens"] = material("Taillens", (0.30, 0.01, 0.01), 0.04, alpha=0.5)')
rep('M["Exhaust"] = material("Exhaust", (0.22, 0.2, 0.18), 0.35, 1.0)','M["Exhaust"] = material("Exhaust", (0.33, 0.24, 0.17), 0.42, 1.0)')
rep('M["Brakelight"] = material("Brakelight", (0.6, 0.01, 0.01), 0.3, emit=(1.0, 0.02, 0.01), strength=1.0)','M["Brakelight"] = material("Brakelight", (0.55, 0.01, 0.01), 0.3, emit=(1.0, 0.02, 0.01), strength=1.0)')
# mesh and weave at a real scale
rep('''PAINT, GLASS, DARK, CARBON, MESH, LOUVRE, LAMP = range(7)''','''PAINT, GLASS, DARK, CARBON, MESH, LOUVRE, LAMP = range(7)
MESH_UV = 50.0        # the wire mesh's cells about 1 cm
WEAVE_UV = 24.0       # the weave's tows about 2.5 mm''')
rep('loop[uv].uv = (loop.vert.co.x * 9.0, loop.vert.co.z * 9.0)','loop[uv].uv = (loop.vert.co.x * MESH_UV, loop.vert.co.z * MESH_UV)', 2)
rep('u[m], v[m] = a[m] * 7.0, b[m] * 7.0','u[m], v[m] = a[m] * WEAVE_UV, b[m] * WEAVE_UV')
rep('def box_uv(o, scale=7.0):','def box_uv(o, scale=WEAVE_UV):')
# main
rep('''    surf = Surface(body)
    wing, mirrors, scoop = build_aero(M, surf)''','''    carve(body, tail_cutters(M))
    surf = Surface(body)
    wing, mirrors, scoop = build_aero(M, surf)''')
rep('''    lay_uv(beam, "REAR")
''','')
rep('''    "chase": ((0.0, 7.0, 2.2), (0.0, -1.0, 0.75), "fov50"),
    "chasenear": ((0.0, 5.0, 1.4), (0.0, -1.0, 0.85), "fov50"),''','''    "chase": ((0.0, 6.6, 2.0), (0.0, -2.0, 0.6), "fov48"),          # the game's far and near chase cameras
    "chasenear": ((0.0, 5.0, 1.4), (0.0, -2.0, 0.6), "fov48"),
    "chaseoff": ((1.6, 5.4, 1.5), (0.0, -1.0, 0.6), "fov48"),        # as in a turn, the car seen a little from its side''')
rep('''        if lens == "fov50":''','''        if isinstance(lens, str):''')
rep('''            cam.data.angle_y = rad(50)''','''            cam.data.angle_y = rad(float(lens[3:]))''')
# livery: the tail
rep('''        fill(ge(y, 1.93) * ge(z, 0.2), base)
        fill(ge(y, 1.93) * band(z, 0.86, 0.885), light)''','''        fill(ge(y, 1.84) * ge(z, 0.2), base)''')
rep('''        fill(ge(y, 1.93) * band(z, 0.86, 0.885), accent)''','''        fill(ge(y, 1.84) * band(z, 0.845, 0.86), accent)''')
cut('''    word("REAR", "VOLTERN", 0.56, 0.462, 0.07, light, fit=0.5)''','''    return np.clip(cv.c, 0, 1)''','''    word("REAR", "TESSARO", 0.0, 0.862, 0.06, light, fit=0.6)
    word("REAR", "VOLTERN", 0.46, 0.405, 0.05, light, fit=0.34)
    word("REAR", "HALSTEAD", -0.42, 0.405, 0.04, light, fit=0.34)
    box("REAR", 0.16, 0.405, 0.11, 0.08, light, r=0.015)
    word("REAR", k["number"], 0.16, 0.405, 0.062, ink, fit=0.085)
    word("REAR", "GT", -0.16, 0.405, 0.034, ink, fit=0.13, plate=accent, pad=0.3)
    word("REAR", "BREVIK", 0.72, 0.60, 0.04, light, fit=0.2)
    word("REAR", "ONDRAX", -0.72, 0.60, 0.04, accent, fit=0.2)
''')
open(p,'w').write(s)
print("ok")
