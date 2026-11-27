p='tools/gtcar.py'
s=open(p).read()
def rep(a,b_,n=1):
    global s
    assert s.count(a)==n, (s.count(a), a[:80])
    s=s.replace(a,b_)
# material: a picture's own alpha blended
rep('''             image=None, cutout=False, two_sided=False, strength=1.0):''','''             image=None, cutout=False, two_sided=False, strength=1.0, soft=False):''')
rep('''        if cutout:                      # a Round node''','''        if soft:                        # the picture's own alpha, blended
            m.node_tree.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
            m.surface_render_method = "BLENDED"
        if cutout:                      # a Round node''')
# rim: barrel, a machined lip, spokes; and its stand-in at speed
rep('''    lathe(bm, [(-hr, 0.26), (-hr, 0.228), (hr - 0.03, 0.228), (hr - 0.006, 0.236), (hr + 0.002, 0.250),
               (hr - 0.004, 0.2605), (hr - 0.02, 0.2605)], 40)
    a_rim, a_hub = hr - 0.022, hr - 0.105''','''    blur = bmesh.new()
    for b in (bm, blur):
        lathe(b, [(-hr, 0.26), (-hr, 0.228), (hr - 0.03, 0.228), (hr - 0.006, 0.236)], 40)
        lathe(b, [(hr - 0.006, 0.236), (hr + 0.002, 0.250), (hr - 0.004, 0.2605), (hr - 0.02, 0.2605)], 40, mat=1)
    a_rim, a_hub = hr - 0.022, hr - 0.105''')
rep('''    lathe(bm, [(a_hub - 0.035, 0.082), (a_hub + 0.004, 0.080), (a_hub + 0.016, 0.062), (a_hub + 0.016, 0.0)][::-1], 28)
    out["Rim"] = (bm, ("Wheel",))''','''    for b in (bm, blur):
        lathe(b, [(a_hub - 0.035, 0.082), (a_hub + 0.004, 0.080), (a_hub + 0.016, 0.062), (a_hub + 0.016, 0.0)][::-1], 28)
    out["Rim"] = (bm, ("Wheel", "RimLip"))
    # At speed the spokes are a soft disc: what they cover of each circle, as a see-through picture.
    rr = [lerp(r0, r1, t) for t in (0.0, 0.25, 0.5, 0.75, 1.0)]
    lathe(blur, [(a_of(r) - 0.012, r) for r in rr], 40, mat=2, uv=([0.0, 0.25, 0.5, 0.75, 1.0], 1))
    out["RimBlur"] = (blur, ("Wheel", "RimLip", "RimBlur"))''')
rep('''    out["Tyre"] = (bm, ("Rubber", "Tyrewall"))''','''    out["Tyre"] = (bm, ("Rubber", "Tyrewall"))
    out["TyreBlur"] = (bm.copy(), ("Rubber", "TyrewallBlur"))''')
rep('''    lathe(bm, [(ad + 0.016, 0.112), (ad + 0.016, 0.196), (ad - 0.016, 0.196), (ad - 0.016, 0.112)], 40)
    for f in bm.faces:
        f.material_index = 0''','''    lathe(bm, [(ad + 0.016, 0.112), (ad + 0.016, 0.198), (ad - 0.016, 0.198), (ad - 0.016, 0.112)], 40,
          uv=([0.0, 1.0, 1.0, 0.0], 18))''')
rep('''            me.polygons.foreach_set("use_smooth", [part in ("Tyre", "Disc")] * len(me.polygons))''','''            me.polygons.foreach_set("use_smooth", [part in ("Tyre", "TyreBlur", "Disc")] * len(me.polygons))''')
rep('''        for part in ("Rim", "Nut", "PadBehind", "PadAhead"):
            me = made[kind][part]''','''        for part in ("Rim", "RimBlur", "Nut", "PadBehind", "PadAhead"):
            me = made[kind][part]''')
rep('''        for part in ("Tyre", "Rim", "Nut", "Disc"):
            link_copy(f"{name}{part}", made[kind][part + sfx], node, off)''','''        # The parts named ...Blur are the tyre and rim as they look at
        # speed (lettering and spokes smeared round): the game shows them in
        # place of ...Tyre and ...Rim when the wheel turns fast.
        for part in ("Tyre", "Rim", "Nut", "Disc", "TyreBlur", "RimBlur"):
            link_copy(f"{name}{part}", made[kind][part + sfx], node, off)''')
# pictures
rep('''    a[15:22] = srgb((250, 200, 0))          # the stripe, near the shoulder
    a[108:111] = srgb((70, 70, 72))''','''    a[17:19] = srgb((190, 150, 10))         # a thin stripe, near the shoulder
    a[108:110] = srgb((52, 52, 54))''')
rep('''    for name, cx, hh, colour in (("TYRE", 260, 46, (236, 236, 232)), ("TYRE2", 770, 22, (200, 200, 200))):''','''    for name, cx, hh, colour in (("TYRE", 250, 19, (150, 150, 146)), ("TYRE2", 760, 10, (112, 112, 110))):''')
rep('''    img.save(filepath=path, quality=88)
    bpy.data.images.remove(img)


def weave_picture''','''    img.save(filepath=path, quality=88)
    bpy.data.images.remove(img)
    # The same at speed: each ring its own average.
    img = bpy.data.images.new("tyrewall_blur", 8, h, alpha=False)
    px = np.ones((h, 8, 4), np.float32)
    px[:, :, :3] = out[::-1].mean(axis=1, keepdims=True)
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = path.replace(".jpg", "_blur.jpg")
    img.file_format = "JPEG"
    img.save(filepath=img.filepath_raw, quality=90)
    bpy.data.images.remove(img)


def small_picture(kind):
    """Two small pictures for the wheels: the spokes smeared round into
    rings (how much of each circle they cover), and a brake disc's face
    with its vent slots."""
    if kind == "rimblur":
        w, h = 4, 32
        px = np.zeros((h, w, 4), np.float32)
        for row in range(h):
            r = lerp(0.066, 0.234, (row + 0.5) / h)
            cover = 7 * 0.046 / (2 * pi * r) if r < 0.128 else 14 * 0.025 / (2 * pi * r)
            px[row] = (0.10, 0.10, 0.11, min(0.85, cover * 1.25))
    else:
        w, h = 32, 32
        v, u = np.mgrid[0:h, 0:w] / 32.0
        slot = (np.abs(((u - v * 0.6) % 1.0) - 0.5) < 0.07) & (v > 0.15) & (v < 0.85)
        g = np.where(slot, 0.10, 0.47 + 0.05 * np.sin(v * 40))
        px = np.ones((h, w, 4), np.float32)
        px[:, :, 0], px[:, :, 1], px[:, :, 2] = g, g, g * 0.98
    img = bpy.data.images.new(kind, w, h, alpha=True)
    img.pixels.foreach_set(px.ravel())
    img.pack()
    return img


def weave_picture''')
rep('''        for key, name in (("tyre", "tyrewall.jpg"), ("weave", "weave.jpg")):''','''        for key, name in (("tyre", "tyrewall.jpg"), ("tyreblur", "tyrewall_blur.jpg"), ("weave", "weave.jpg")):''')
rep('''    M["Tyrewall"] = material("Tyrewall", (1, 1, 1), 0.7, image=tex.get("tyre"))''','''    M["Tyrewall"] = material("Tyrewall", (1, 1, 1), 0.7, image=tex.get("tyre"))
    M["TyrewallBlur"] = material("TyrewallBlur", (1, 1, 1), 0.7, image=tex.get("tyreblur"))
    M["RimBlur"] = material("RimBlur", (1, 1, 1), 0.4, 0.8, image=small_picture("rimblur"), soft=True, two_sided=True)
    M["RimLip"] = material("RimLip", (0.72, 0.73, 0.75), 0.22, 1.0)''')
rep('''    M["Wheel"] = material("Wheel", (0.09, 0.09, 0.10), 0.36, 0.9)''','''    M["Wheel"] = material("Wheel", (0.17, 0.17, 0.185), 0.36, 0.85)''')
rep('''    M["Disc"] = material("Disc", (0.32, 0.31, 0.30), 0.42, 0.9)''','''    M["Disc"] = material("Disc", (1, 1, 1), 0.38, 0.9, image=small_picture("disc"))''')
rep('M["Reflector"] = material("Reflector", (0.75, 0.75, 0.78), 0.12, 1.0)','M["Reflector"] = material("Reflector", (0.42, 0.42, 0.44), 0.15, 1.0)')
# blur stand-ins are not for the still pictures
rep('''        cam = stage()''','''        for o in OBJECTS:
            if o.name.endswith("Blur") != ("--blur" in ARGS) and o.name.endswith(("Blur", "Tyre", "Rim")) and o.parent \\
                    and o.parent.name in WHEELS:
                o.hide_render = True
        cam = stage()''')
open(p,'w').write(s)
print('ok')
