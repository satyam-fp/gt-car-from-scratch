p='tools/gtcar.py'
s=open(p).read()
def rep(a,b_,n=1):
    global s
    assert s.count(a)==n, (s.count(a), a[:80])
    s=s.replace(a,b_)
rep('M["Glass"] = material("Glass", (0.03, 0.04, 0.05), 0.04, 0.0, alpha=0.38)','M["Glass"] = material("Glass", (0.008, 0.01, 0.013), 0.03, 0.0, alpha=0.6)')
rep('M["Cage"] = material("Cage", (0.42, 0.43, 0.45), 0.4, 0.3)','M["Cage"] = material("Cage", (0.66, 0.67, 0.69), 0.4, 0.2)')
rep('    T = 0.021\n','    T = 0.027\n')
# wiper parked low and level along the screen's foot
rep('''    tube(bm, [on(0.02, -1.19), on(0.12, -1.0, 0.02), on(0.22, -0.84)], 0.006, 5)
    tube(bm, [on(0.17, -1.04, 0.008), on(0.22, -0.84, 0.008), on(0.26, -0.66, 0.008)], 0.005, 5)''','''    foot = lambda x: -1.25 + 0.3 * (abs(x) / 0.8) ** 2 + 0.06
    tube(bm, [on(0.0, foot(0.0) - 0.03), on(-0.10, foot(-0.10), 0.016), on(-0.20, foot(-0.20), 0.012)], 0.006, 5)
    tube(bm, [on(x, foot(x), 0.008) for x in (-0.44, -0.3, -0.15, 0.0, 0.12)], 0.005, 5)''')
# mirrors forward and in, where the driver sees them
rep('c = Vector((s * 1.0, -0.86, 0.975))','c = Vector((s * 0.92, -1.02, 1.0))')
rep('tube(bm, [(s * 0.86, -0.84, 0.855), (s * 0.95, -0.85, 0.935), (s * 1.0, -0.85, 0.95)], 0.011, 6)','tube(bm, [(s * 0.86, -1.0, 0.86), (s * 0.90, -1.01, 0.94), (s * 0.92, -1.01, 0.975)], 0.011, 6)')
# the sun strip seen from inside too
rep('''                loop[uv].uv = ((bx + bw * jj / 10) / SIZE, 1 - (by + bh * ii / 2) / SIZE)
    new_object("SunStrip", bm, [M["Paint"]])''','''                loop[uv].uv = ((bx + bw * jj / 10) / SIZE, 1 - (by + bh * ii / 2) / SIZE)
    under = [[bm.verts.new(v.co - Vector((0, 0, 0.008))) for v in row] for row in rows]
    for i in range(2):                    # its under face, for the driver's eye
        for j in range(10):
            f = bm.faces.new((under[i][j], under[i][j + 1], under[i + 1][j + 1], under[i + 1][j]))
            for loop, (jj, ii) in zip(f.loops, ((j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1))):
                loop[uv].uv = ((bx + bw * jj / 10) / SIZE, 1 - (by + bh * ii / 2) / SIZE)
    new_object("SunStrip", bm, [M["Paint"]], keep=True)''')
# shift lights on the binnacle
rep('''    box(bm, (0.30, -0.775, 0.60), (0.52, -0.74, 0.74), 0)           # a switch panel''','''    for k in range(9):                                              # shift lights along its top
        x = -0.10 + k * 0.025
        box(bm, (x - 0.008, -0.705, 0.782), (x + 0.008, -0.697, 0.796), 4 if k < 6 else 7)
    box(bm, (0.30, -0.775, 0.60), (0.52, -0.74, 0.74), 0)           # a switch panel''')
rep('''    inter = [M["Interior"], M["Cage"], M["Seat"], M["Harness"], M["Display"], M["Extinguisher"], M["Dark"]]''','''    inter = [M["Interior"], M["Cage"], M["Seat"], M["Harness"], M["Display"], M["Extinguisher"], M["Dark"],
             M["Rainlight"]]''')
# the louvre a turned, risen tyre showed through: the wing's top a little higher, the louvre shallower
rep('(-1.94, 0.80), (-1.7, 0.875), (-1.2, 0.878), (-0.92, 0.862),','(-1.94, 0.80), (-1.7, 0.893), (-1.2, 0.893), (-0.92, 0.862),')
rep('recess(bm, crease, [cell[th_i(i_fa0, t), 6] for t in (50, 70, 90, 110)], 0.02, 0.012, LOUVRE)','recess(bm, crease, [cell[th_i(i_fa0, t), 6] for t in (50, 70, 90, 110)], 0.02, 0.005, LOUVRE)')
# the driver's eye
rep('''    "chaseoff":''','''    "eye": (EYE, (0.0, -6.0, 0.72), "fov58"),                       # the driver's eye, as the game's inside view
    "chaseoff":''')
rep('''VIEW = {''','''EYE = (0.0, 0.03, 0.92)       # the driver's eyes, in Blender's frame; the game's is (0, 0.92, -0.03)
VIEW = {''')
rep('''        scene.render.filepath = os.path.join(where, f"{name}{suffix}.jpg")
        bpy.ops.render.render(write_still=True)''','''        glass = MATS["Glass"].node_tree.nodes["Principled BSDF"].inputs["Alpha"]
        was = glass.default_value
        if name == "eye":                   # the game does not draw the player's own glass from inside
            glass.default_value = 0.0
            cam.data.clip_start = 0.04
        scene.render.filepath = os.path.join(where, f"{name}{suffix}.jpg")
        bpy.ops.render.render(write_still=True)
        glass.default_value = was
        cam.data.clip_start = 0.1''')
open(p,'w').write(s)
print('ok')
