p='tools/gtcar.py'
s=open(p).read()
def rep(a,b_,n=1):
    global s
    assert s.count(a)==n, (s.count(a), a[:80])
    s=s.replace(a,b_)
rep('keep = [f for f in bm.faces if f.material_index == PAINT and -1.3 < f.calc_center_median().y < 0.5','keep = [f for f in bm.faces if f.material_index == PAINT and -0.97 < f.calc_center_median().y < 0.5')
rep('pts[j] = (x - 0.005, yy, z - (0.003 if j == 6 else 0.0))','pts[j] = (x - 0.010, yy, z - (0.006 if j == 6 else 0.0))')
rep('GROOVE_W = 0.007','GROOVE_W = 0.009')
rep('    def seam(panel, pts, width=1.7):','    def seam(panel, pts, width=2.4):')
rep('''        tube(bm, [(x, nose_y(x) - 0.09, 0.095), (x, nose_y(x) + 0.006, 0.33)], 0.007, 6)
''','')
rep('sheet(bm, [inner, outer], 0.007)','sheet(bm, [inner, outer], 0.012)')
rep('plate(bm, neck, x - 0.007, x + 0.007)','plate(bm, neck, x - 0.013, x + 0.013)')
rep('weave = (((xx // 3 + yy // 3) % 2) * 0.022 + ((xx // 3 - yy // 3) % 4 == 0) * 0.012).astype(np.float32)','weave = (((xx + yy) % 2) * 0.008 + ((xx - yy) % 4 == 0) * 0.006).astype(np.float32)')
rep('''            edge(grid[i][6], grid[i + 1][6])[crease] = 0.45
            edge(grid[i][7], grid[i + 1][7])[crease] = 0.3''','''            edge(grid[i][6], grid[i + 1][6])[crease] = 0.62
            edge(grid[i][7], grid[i + 1][7])[crease] = 0.4''')
rep('''            edge(grid[i][5], grid[i + 1][5])[crease] = 0.5''','''            edge(grid[i][5], grid[i + 1][5])[crease] = 0.62''')
rep('(0.9 if j in (1, 2, 3) else 0.3) if i else 0.6','(0.9 if j in (1, 2, 3) else 0.3) if i else 0.8')
# vanes in the side openings
rep('''    # Roof scoop.''','''    # Vanes standing in the vents behind the front wheels and the intakes ahead of the rear ones.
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
    prism(bm, ring(xs - 0.004, 0.040), ring(xs + 0.008, 0.036))
    new_object("FuelCap", bm, [M["Reflector"]])
    # Roof scoop.''')
rep('''LAMP_X, LAMP_Z = (0.42, 0.93), (0.705, 0.80)''','''    ring = lambda x, r: [(x, FILLER[0] + r * cos(a), FILLER[1] + r * sin(a)) for a in np.linspace(0, 2 * pi, 25)[:-1]]
    bm = bmesh.new()
    prism(bm, ring(0.925, 0.056), ring(1.3, 0.056))
    cuts.append((bm, M["Lamp"]))
    return cuts


FILLER = (0.50, 0.745)                    # the fuel filler, on the left: along the car, and up
LAMP_X, LAMP_Z = (0.42, 0.93), (0.705, 0.80)''')
rep('''    cuts.append((bm, M["Dark"]))
    return cuts


    ring = lambda x, r''','''    cuts.append((bm, M["Dark"]))
    ring = lambda x, r''')
for a in ('box("SIDE_L", 0.50, 0.745, 0.14, 0.14, (8, 8, 10), kind="oval")','box("SIDE_L", 0.50, 0.745, 0.125, 0.125, (200, 200, 204), kind="oval")','box("SIDE_L", 0.50, 0.745, 0.105, 0.105, (26, 26, 30), kind="oval")'):
    rep('    '+a+'\n','')
open(p,'w').write(s)
print('ok')
