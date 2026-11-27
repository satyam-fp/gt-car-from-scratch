p='tools/gtcar.py'
s=open(p).read()
def rep(a,b_,n=1):
    global s
    assert s.count(a)==n, (s.count(a), a[:80])
    s=s.replace(a,b_)
rep('''SIZE = 2048
S = 340.0            # pixels to a metre, sides and top
SF = 325.0           # nose and tail
SW = 526.0           # wing''','''SIZE = int(opt("--size", 4096))       # 4096: a small decal's letters are then 20 px and more; 2048 for a lighter picture
K = SIZE // 2048
S = 340.0 * K        # pixels to a metre, sides and top
SF = 325.0 * K       # nose and tail
SW = 526.0 * K       # wing''')
rep('''    "BANNER": (0, 1850, 620, 90), "SOLID": (1660, 1520, 60, 60), "UNDER": (1740, 1520, 60, 60),
}''','''    "BANNER": (0, 1850, 620, 90), "SOLID": (1660, 1520, 60, 60), "UNDER": (1740, 1520, 60, 60),
}
PANEL = {name: tuple(v * K for v in rect) for name, rect in PANEL.items()}''')
rep('return x0 + (0.95 - a) * SW, y0 + 5 + (0.43 - b) * SW','return x0 + (0.95 - a) * SW, y0 + 5 * K + (0.43 - b) * SW')
rep('return x0 + (0.95 - a) * SW, y0 + 10 + b * SW','return x0 + (0.95 - a) * SW, y0 + 10 * K + b * SW')
rep('"END_R": SW, "BANNER": 540.0}','"END_R": SW, "BANNER": 540.0 * K}')
rep('    for _ in range(8):                    # a margin past each island\'s edge','    for _ in range(8 * K):                # a margin past each island\'s edge')
rep('        px = 150 / h','        px = 240 / h')
rep('''        cv.line([(px + 1.2, py + 1.2) for px, py in q], width * 0.8, (255, 255, 255), alpha=0.16)
        cv.line(q, width, (6, 6, 8), alpha=0.9)''','''        cv.line([(px + 1.2 * K, py + 1.2 * K) for px, py in q], width * 0.8 * K, (255, 255, 255), alpha=0.16)
        cv.line(q, width * K, (6, 6, 8), alpha=0.9)''')
rep('base if k["style"] == 0 else (14, 58, 168), r=6)','base if k["style"] == 0 else (14, 58, 168), r=6 * K)')
# layered scheme: a hatch fading off the scheme's edge, a pinstripe along the sill's top
rep('''    fill(lt(z, 0.215) * lt(y, -1.0), black)                                    # the bumper's lower lip''','''    hatch = (((y * 22 + z * 22) % 1.0) < 0.42).astype(np.float32)
    if k["style"] == 0:
        fill(wedge * band(d, 0.095, 0.20) * hatch * np.clip((0.20 - d) / 0.105, 0, 1) * lt(y, 1.80) * lt(z, 0.86) * 0.85, light)
    else:
        fill(band(d, 0.085, 0.19) * hatch * np.clip((0.19 - d) / 0.105, 0, 1) * lt(z, 0.86) * ge(ax, 0.7) * 0.85, accent)
    fill(lt(z, 0.215) * lt(y, -1.0), black)                                    # the bumper's lower lip''')
rep('''    fill(lt(z, 0.245) * band(y, -1.02, 0.9), black)                            # the sills''','''    fill(lt(z, 0.245) * band(y, -1.02, 0.9), black)                            # the sills
    fill(band(z, 0.245, 0.257) * band(y, -0.97, 0.66), accent)''')
# decals of more kinds: bordered blocks, roundels, two-colour marks
rep('''    def pin(panel, a, b):''','''    def block(panel, name, a, b, h, fg, bg, edge, fit=None, slant=0.0, turn=None):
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

    def pin(panel, a, b):''')
rep('''    # Bonnet and top: small marks either side.''','''    teal, plum = (0, 132, 124), (120, 28, 96)
    for side in ("SIDE_L", "SIDE_R"):
        # a row along the door's foot, and more round the wheels
        block(side, "CINDREL", -0.60, 0.315, 0.042, ink, light, accent, fit=0.2)
        roundel(side, -0.40, 0.315, 0.085, teal, accent)
        block(side, "TAVRIN", -0.18, 0.315, 0.042, light, teal, light, fit=0.2, slant=0.2)
        block(side, "DRUMMEL", 0.10, 0.315, 0.042, light, plum, accent, fit=0.2)
        block(side, "MYRKWELL", 0.37, 0.33, 0.036, ink, accent, ink, fit=0.2)
        roundel(side, -0.93, 0.62, 0.075, plum, light)
        block(side, "VELQUIST", -0.44, 0.83, 0.03, ink, light, ink, fit=0.24)
        block(side, "QUELTA", -2.17, 0.265, 0.036, light, teal, light, fit=0.17)
        roundel(side, 0.76, 0.52, 0.07, accent, ink)
    block("TOP", "JORVEX", 0.0, -2.115, 0.04, ink, accent, ink, turn=3, fit=0.3, slant=0.2)
    for sx in (-1, 1):
        roundel("TOP", sx * 0.90, 1.02, 0.09, teal if sx > 0 else plum, accent, turn=1)
        block("TOP", "FENNHOLT" if sx > 0 else "MYRKWELL", sx * 0.36, 0.26, 0.036, ink, light, accent, turn=1, fit=0.3)
        block("TOP", "CINDREL" if sx > 0 else "TAVRIN", sx * 0.36, -1.20, 0.04, light, teal if sx > 0 else plum, light, turn=3, fit=0.26)
    block("REAR", "ZORVANE", 0.0, 0.68, 0.036, ink, light, accent, fit=0.3)
    roundel("REAR", 0.20, 0.862, 0.06, teal, accent)
    roundel("REAR", -0.20, 0.862, 0.06, plum, accent)
    # Bonnet and top: small marks either side.''')
open(p,'w').write(s)
print('ok')
