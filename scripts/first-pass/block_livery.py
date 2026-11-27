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

SIZE = 2048
S = 340.0            # pixels to a metre, sides and top
SF = 325.0           # nose and tail
SW = 526.0           # wing
Y0, Y1, ZTOP, XH = -2.45, 2.35, 1.27, 1.12
PANEL = {
    "SIDE_L": (0, 0, 1632, 432), "SIDE_R": (0, 432, 1632, 432), "TOP": (0, 864, 1632, 762),
    "FRONT": (1632, 0, 416, 748), "REAR": (1632, 748, 416, 748),
    "WING": (0, 1640, 1000, 200), "END_L": (1010, 1640, 280, 180), "END_R": (1300, 1640, 280, 180),
    "BANNER": (0, 1850, 620, 90), "SOLID": (1660, 1520, 60, 60), "UNDER": (1740, 1520, 60, 60),
}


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
        return x0 + (0.95 - a) * SW, y0 + 10 + b * SW
    if panel == "END_L":
        return x0 + (a + 0.07) * SW, y0 + (0.20 - b) * SW
    if panel == "END_R":
        return x0 + (0.46 - a) * SW, y0 + (0.20 - b) * SW
    raise KeyError(panel)


TURN = {"SIDE_L": 0, "SIDE_R": 0, "FRONT": 3, "REAR": 3, "WING": 0, "END_L": 0, "END_R": 0, "BANNER": 0}
SCALE = {"SIDE_L": S, "SIDE_R": S, "TOP": S, "FRONT": SF, "REAR": SF, "WING": SW, "END_L": SW, "END_R": SW, "BANNER": 540.0}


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
        kind[(cen[:, 1] > 1.9) & (nor[:, 1] > 0.62)] = 4
        kind[nor[:, 2] < -0.6] = 5
    elif how == "wing":
        end = (np.abs(nor[:, 0]) > 0.9) & (np.abs(cen[:, 0]) > NOTES["wing"][2] - 0.02)
        kind[:] = 7
        kind[end & (cen[:, 0] > 0)] = 8
        kind[end & (cen[:, 0] < 0)] = 9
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
                          (4, "REAR", x, z), (7, "WING", x, y - wy), (8, "END_L", y - wy, z - wz),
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
    u[m], v[m] = a[m] * 7.0, b[m] * 7.0
    layer = me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name="UVMap")
    layer.data.foreach_set("uv", np.stack([u, v], axis=1).ravel())
    return kind


def box_uv(o, scale=7.0):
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
            P[sl] = np.stack([1.15 - py / SF, np.full_like(px, 2.2), px / SF], axis=-1)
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
    for _ in range(8):                    # a margin past each island's edge
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            src = np.roll(done, (dy, dx), axis=(0, 1))
            take = src & ~done
            P[take] = np.roll(P, (dy, dx), axis=(0, 1))[take]
            done |= take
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
        px = 150 / h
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
    "7": ("7", 0.04, 0.12, 1.0), "12": ("12", 0.04, 0.12, 0.95), "RACING": ("RACING", 0.0, 0.2, 1.5),
    "GT": ("GT PRO", 0.03, 0.2, 1.1), "OILS": ("OILS", 0.0, 0.0, 1.6), "BRAKES": ("BRAKES", 0.0, 0.0, 1.5),
    "DRIVER7": ("M. HARTELIUS", 0.01, 0.0, 1.1), "DRIVER12": ("K. OSTRAVEL", 0.01, 0.0, 1.1), "TOW": ("TOW", 0.03, 0.0, 1.0),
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
    def __init__(self, masks):
        self.c = np.zeros((SIZE, SIZE, 3), np.float32)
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


SCHEMES = {
    "red": dict(base=(196, 14, 20), dark=(16, 16, 19), light=(240, 240, 236), accent=(255, 198, 0), number="7",
                driver="DRIVER7", style=0),
    "blue": dict(base=(14, 58, 168), dark=(232, 234, 236), light=(244, 244, 240), accent=(255, 110, 0), number="12",
                 driver="DRIVER12", style=1),
}


def paint_livery(P, masks, scheme):
    """One livery: the scheme's colour blocks from each texel's place on
    the car, then seams, number panels and decals in each panel's metres."""
    k = SCHEMES[scheme]
    base, dark, light, accent = k["base"], k["dark"], k["light"], k["accent"]
    ink = (14, 14, 16)
    cv = Canvas(masks)
    x, y, z = P[:, :, 0], P[:, :, 1], P[:, :, 2]
    ax = np.abs(x)
    col = np.empty((SIZE, SIZE, 3), np.float32)
    col[:] = srgb(base)

    def fill(mask, colour, soft=None):
        col[mask] = srgb(colour)

    def band(d, lo, hi):
        return (d >= lo) & (d < hi)

    if k["style"] == 0:
        # Red: a dark wedge rising along the doors to the tail, pinstriped;
        # twin stripes over the top; a slash on the rear wings.
        d = z - (0.30 + 0.20 * (y + 0.95) + 0.10 * np.maximum(y - 0.6, 0))
        wedge = (y > -0.99)
        fill(wedge & (d < 0), dark)
        fill(wedge & band(d, 0.0, 0.035), light)
        fill(wedge & band(d, 0.055, 0.075), accent)
        fill((z < 0.215) & (y < -1.0), dark)                       # the bumper's lower lip
        top = (z > 0.60) | (np.abs(y) > 2.0)
        fill(top & band(ax, 0.045, 0.175) & (d > 0.075), light)
        fill(top & band(ax, 0.20, 0.225) & (d > 0.075), accent)
        s2 = y - 1.2 * z                                           # a slash leaning back, behind the front wheel
        fill(band(s2, -2.02, -1.90) & (z > 0.25) & (y < -0.9) & (ax > 0.5), light)
        fill(band(s2, -1.88, -1.84) & (z > 0.25) & (y < -0.9) & (ax > 0.5), accent)
    else:
        # Blue: a pale lower body cut on a falling line from the front wing
        # to the tail, an orange flash, one broad stripe off the centre.
        d = z - (0.74 - 0.20 * (y + 2.0) + 0.06 * np.sin((y + 0.4) * 1.6))
        fill(d < 0, dark)
        fill(band(d, 0.0, 0.03), accent)
        fill(band(d, 0.05, 0.065), light)
        fill((z < 0.215) & (y < -1.0), (16, 16, 19))
        top = (z > 0.60) | (np.abs(y) > 2.0)
        fill(top & band(x, 0.16, 0.50) & (d > 0.065), light)
        fill(top & band(x, 0.54, 0.575) & (d > 0.065), accent)
        fill(top & band(x, -0.575, -0.54) & (d > 0.065), accent)
        s2 = y + 1.3 * z                                           # a flash leaning forward on the rear wing
        fill(band(s2, 2.55, 2.70) & (z > 0.3) & (y > 0.75) & (ax > 0.5) & (d > 0.065), light)
    cv.c[:] = col
    lowink = ink if k["style"] == 1 else light         # the colour that reads on the lower body
    # Panels that are not the body: wing (bare weave with a wordmark), endplates, sun strip, mirrors.
    for name, colour in (("WING", (20, 20, 23)), ("END_L", base), ("END_R", base), ("BANNER", light),
                         ("SOLID", accent), ("UNDER", (14, 14, 16))):
        x0, y0, w, h = PANEL[name]
        cv.c[y0:y0 + h, x0:x0 + w] = srgb(colour)
    x0, y0, w, h = PANEL["WING"]
    yy, xx = np.mgrid[0:h, 0:w]
    weave = (((xx // 3 + yy // 3) % 2) * 0.022 + ((xx // 3 - yy // 3) % 4 == 0) * 0.012).astype(np.float32)
    cv.c[y0:y0 + h, x0:x0 + w] += weave[..., None]

    def at(panel, a, b):
        return to_px(panel, a, b)

    def word(panel, name, a, b, h, colour, fit=None, turn=None, plate=None, pad=0.35, slant=0.0, r=0.25):
        """A wordmark `h` metres tall centred on (a, b) of a panel; `plate`
        a colour for a box behind it."""
        px, py = at(panel, a, b)
        sc = SCALE[panel]
        t = TURN[panel] if turn is None else turn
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

    def seam(panel, pts, width=1.7):
        """A panel line: a dark groove with a light edge beside it."""
        q = [at(panel, a, b) for a, b in pts]
        cv.line([(px + 1.2, py + 1.2) for px, py in q], width * 0.8, (255, 255, 255), alpha=0.16)
        cv.line(q, width, (6, 6, 8), alpha=0.9)

    def pin(panel, a, b):
        box(panel, a, b, 0.036, 0.036, (20, 20, 22), kind="oval")
        box(panel, a, b, 0.022, 0.022, (190, 192, 196), kind="oval")

    def number(panel, a, b, size, turn=None, plate=light, colour=ink):
        box(panel, a, b, size * 1.25, size * 1.25, plate, r=size * 0.16, turn=turn)
        word(panel, k["number"], a, b, size * 0.82, colour, fit=size * 0.95, turn=turn)

    # Seams, fillers and pins.
    for side in ("SIDE_L", "SIDE_R"):
        seam(side, [(-0.80, 0.24), (-0.83, 0.55), (-0.89, 0.84)])
        seam(side, [(0.27, 0.24), (0.28, 0.80), (0.24, 1.10)])
        seam(side, [(-2.03, 0.23), (-2.06, 0.50), (-2.02, 0.66)])
        seam(side, [(1.80, 0.36), (1.90, 0.55), (1.93, 0.93)])
        seam(side, [(-0.80, 0.86), (0.25, 0.87)], 1.2)
        seam(side, [(-1.04, 0.84), (-1.06, 0.50)], 1.2)
        box(side, -0.70, 0.19, 0.05, 0.05, (200, 30, 20), kind="oval")           # air-jack point
        box(side, -0.70, 0.19, 0.03, 0.03, (30, 30, 32), kind="oval")
        pin(side, -1.75, 0.80)
        pin(side, 1.95, 0.80)
        pin(side, 1.70, 0.90)
    # the fuel filler, on the left only, with its ring
    box("SIDE_L", 0.52, 0.80, 0.14, 0.14, (8, 8, 10), kind="oval")
    box("SIDE_L", 0.52, 0.80, 0.125, 0.125, (200, 200, 204), kind="oval")
    box("SIDE_L", 0.52, 0.80, 0.105, 0.105, (26, 26, 30), kind="oval")
    seam("TOP", [(xx, nose_y(xx) + 0.17) for xx in np.linspace(-0.62, 0.62, 13)])
    for s in (-1, 1):
        seam("TOP", [(s * XV(yy), yy) for yy in np.linspace(-2.2, -1.05, 10)], 1.3)
        seam("TOP", [(s * 0.80, 0.37), (s * 0.60, 0.37), (s * 0.57, 0.20)], 1.3)
        seam("TOP", [(s * 0.58, -0.36), (s * 0.60, 0.20)], 1.3)
        seam("TOP", [(s * (XV(yy) + 0.05), yy) for yy in np.linspace(0.45, 1.95, 8)], 1.3)
        for a, b in ((0.60, -2.05), (0.66, -1.15), (0.80, 0.50), (0.74, 1.90), (0.25, 1.99)):
            pin("TOP", s * a, b)
    seam("TOP", [(-0.80, 1.96), (0.80, 1.96)])
    seam("TOP", [(-0.56, 0.37), (0.56, 0.37)])
    seam("TOP", [(-0.25, -0.25), (0.25, -0.25), (0.25, 0.18), (-0.25, 0.18), (-0.25, -0.25)], 1.2)   # roof hatch
    # Numbers.
    for side in ("SIDE_L", "SIDE_R"):
        number(side, -0.22, 0.585, 0.33)
    number("TOP", 0.40, -1.52, 0.27, turn=3)             # bonnet, read from ahead
    number("TOP", -0.36, 0.02, 0.30, turn=1)             # roof, read from behind
    # Title sponsor.
    for side in ("SIDE_L", "SIDE_R"):
        word(side, "TESSARO", -0.30, 0.165, 0.085, lowink if k["style"] == 1 else light, fit=0.9)
        word(side, "RACING", 0.42, 0.165, 0.04, accent)
        word(side, "TESSARO", 1.30, 0.905, 0.058, light if k["style"] == 0 else ink, fit=0.70)
    word("TOP", "TESSARO", 0.0, -1.385, 0.15, light if k["style"] == 0 else ink, turn=3, fit=0.95,
         plate=base if k["style"] == 0 else light, pad=0.22)
    word("TOP", "TESSARO", 0.0, 2.09, 0.12, light, turn=1, fit=1.1, plate=(16, 16, 19), pad=0.25)
    word("TOP", "BREVIK", 0.36, 0.02, 0.085, ink, turn=1, fit=0.34, plate=light, pad=0.3)
    word("TOP", "VOLTERN", 0.0, -2.275, 0.05, light if k["style"] == 0 else ink, turn=3, fit=0.6)
    word("WING", "TESSARO", 0.0, 0.17, 0.20, light, fit=1.35)
    word("WING", "ONDRAX", 0.80, 0.16, 0.055, accent, fit=0.2)
    word("WING", "BREVIK", -0.80, 0.16, 0.045, accent, fit=0.2)
    for end in ("END_L", "END_R"):
        box(end, 0.33, 0.06, 0.19, 0.17, light, r=0.02)
        word(end, k["number"], 0.33, 0.06, 0.12, ink, fit=0.15)
        word(end, "BREVIK", 0.10, 0.07, 0.05, light, fit=0.22)
        word(end, "ZORVANE", 0.14, -0.03, 0.035, accent, fit=0.3)
    # The sun strip (the banner's own rectangle: 1.1 m by 0.16 m).
    bx, by, bw, bh = PANEL["BANNER"]
    cv.word("TESSARO", bx + bw * 0.42, by + bh * 0.5, bh * 0.62, ink)
    cv.shape(bx + bw * 0.88, by + bh * 0.5, bh * 0.55, bh * 0.38, base if k["style"] == 0 else (14, 58, 168), r=6)
    cv.word(k["number"], bx + bw * 0.88, by + bh * 0.5, bh * 0.52, light)
    cv.word("RACING", bx + bw * 0.09, by + bh * 0.5, bh * 0.26, accent if k["style"] == 1 else (196, 14, 20))
    # Small decals: stacks ahead of the front wheel, on the door's front, behind the rear wheel, the sill.
    onbase = light
    for side in ("SIDE_L", "SIDE_R"):
        word(side, "ONDRAX", -2.17, 0.52, 0.045, ink, fit=0.2, plate=accent, pad=0.3)
        word(side, "BREVIK", -2.17, 0.42, 0.036, onbase, fit=0.2)
        word(side, "TAVRIN", -2.17, 0.345, 0.034, onbase, fit=0.2)
        word(side, "CINDREL", -1.36, 0.862, 0.03, onbase, fit=0.3)
        # door, forward of the number
        word(side, "VOLTERN", -0.64, 0.74, 0.055, light, fit=0.34, plate=(20, 20, 24), pad=0.3, slant=0.2)
        word(side, "HALSTEAD", -0.64, 0.645, 0.036, onbase if k["style"] == 0 else ink, fit=0.32)
        word(side, "PELLORIN", -0.63, 0.565, 0.05, accent if k["style"] == 0 else ink, fit=0.3)
        word(side, "FENNHOLT", -0.62, 0.485, 0.036, lowink, fit=0.28)
        # door, behind the number
        word(side, "ZORVANE", 0.02, 0.78, 0.05, onbase, fit=0.4)
        word(side, "JORVEX", 0.10, 0.50, 0.06, ink, fit=0.26, plate=accent, pad=0.28, slant=0.25)
        word(side, "QUELTA", 0.09, 0.40, 0.05, lowink, fit=0.24)
        word(side, "GT", -0.22, 0.80, 0.04, ink, fit=0.3, plate=accent, pad=0.3)
        word(side, k["driver"], -0.10, 1.135, 0.03, light, fit=0.42)
        box(side, -0.37, 1.135, 0.06, 0.036, (240, 240, 236), r=0.003)
        box(side, -0.39, 1.135, 0.02, 0.036, (20, 120, 70), r=0.0)
        box(side, -0.35, 1.135, 0.02, 0.036, (240, 170, 0), r=0.0)
        # rear quarter and behind the rear wheel
        word(side, "DRUMMEL", 1.99, 0.74, 0.05, light, fit=0.22, plate=(180, 20, 24) if k["style"] == 1 else (20, 20, 24), pad=0.3)
        word(side, "VELQUIST", 1.99, 0.64, 0.03, lowink, fit=0.24)
        word(side, "MYRKWELL", 1.99, 0.565, 0.03, lowink, fit=0.24)
        word(side, "ONDRAX", 2.0, 0.47, 0.045, accent, fit=0.22)
        word(side, "OILS", 0.42, 0.115, 0.025, lowink)
        # an emblem or two: a ring and a chevron
        box(side, 0.45, 0.60, 0.12, 0.12, light, kind="oval")
        box(side, 0.45, 0.60, 0.085, 0.085, (20, 90, 160) if k["style"] == 0 else (200, 20, 30), kind="oval")
        box(side, 0.45, 0.60, 0.035, 0.035, light, kind="oval")
        word(side, "BRAKES", 0.45, 0.515, 0.022, lowink, fit=0.16)
    # Bonnet and top: small marks either side.
    word("TOP", "ONDRAX", -0.42, -1.60, 0.06, ink, turn=3, fit=0.3, plate=accent, pad=0.3)
    word("TOP", "PELLORIN", -0.42, -1.75, 0.045, light if k["style"] == 0 else ink, turn=3, fit=0.3)
    word("TOP", "HALSTEAD", 0.86, 1.30, 0.045, light if k["style"] == 0 else ink, turn=1, fit=0.3)
    word("TOP", "VOLTERN", -0.86, 1.30, 0.045, light if k["style"] == 0 else ink, turn=1, fit=0.3)
    # Nose: marks on the bumper's corners, a tow arrow.
    tx = 0.52
    box("FRONT", tx, 0.33, 0.09, 0.05, (220, 30, 20), kind="tri", turn=1)
    # Tail: the beam carries two marks, the number and a tow arrow.
    word("REAR", "VOLTERN", 0.56, 0.462, 0.07, light if k["style"] == 0 else ink, fit=0.5)
    word("REAR", "HALSTEAD", -0.56, 0.462, 0.055, light if k["style"] == 0 else ink, fit=0.5)
    box("REAR", 0.20, 0.462, 0.17, 0.13, light, r=0.02)
    word("REAR", k["number"], 0.20, 0.462, 0.10, ink, fit=0.14)
    box("REAR", -0.20, 0.462, 0.17, 0.11, accent, r=0.02)
    word("REAR", "GT", -0.20, 0.462, 0.04, ink, fit=0.15)
    return np.clip(cv.c, 0, 1)


def write_picture(col, path, quality=90):
    img = bpy.data.images.new(os.path.basename(path), SIZE, SIZE, alpha=False)
    px = np.ones((SIZE, SIZE, 4), np.float32)
    px[:, :, :3] = col[::-1]
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = path
    img.file_format = "JPEG"
    img.save(filepath=path, quality=quality)
    bpy.data.images.remove(img)
    log("wrote", path, f"{os.path.getsize(path) / 1024:.0f} KB")


def tyre_picture(masks, path):
    """The sidewall's ring as a strip: the maker's name twice round, a stripe."""
    w, h = 1024, 128
    a = np.zeros((h, w, 3), np.float32)
    a[:] = srgb((30, 30, 32))
    yy = np.arange(h)[:, None]
    a[(yy > 14) & (yy < 22)] = srgb((250, 200, 0))          # the stripe, near the shoulder
    a[(yy > 108) & (yy < 111)] = srgb((70, 70, 72))
    cv = Canvas(masks)
    cv.c = np.zeros((SIZE, SIZE, 3), np.float32)
    cv.c[:h, :w] = a
    stretch = 1.75                                           # the strip is longer round than across
    for name, cx, hh, colour in (("TYRE", 260, 46, (236, 236, 232)), ("TYRE2", 770, 22, (200, 200, 200))):
        m = masks[name]
        ww = int(hh * m.shape[1] / m.shape[0] * stretch)
        cv.blend(cx - ww // 2, 66 - hh // 2, shrink(m, hh, ww), colour)
    out = cv.c[:h, :w]
    img = bpy.data.images.new("tyrewall", w, h, alpha=False)
    px = np.ones((h, w, 4), np.float32)
    px[:, :, :3] = out[::-1]
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = path
    img.file_format = "JPEG"
    img.save(filepath=path, quality=88)
    bpy.data.images.remove(img)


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
