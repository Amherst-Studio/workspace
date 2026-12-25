"""Black iron fire bowl on three legs with ash and two half-burnt logs."""
from _parts import *
NAME = 'fire_bowl'; KIND = 'prop'; SKIRT = .08; SOLID = [(-.4, .4, -.4, .4)]
IRON, ASH, BARK, CHAR, END = '#222021', '#8d8a85', '#6a5038', '#1c1a19', '#b08a5c'
def both(m, p, slot, color):
    """Thin sheet: two faces 3 mm apart, cut into the same triangles, so that neither side shows through."""
    for i in range(1, len(p) - 1):
        a, b, c = p[0], p[i], p[i + 1]
        u = [b[k] - a[k] for k in range(3)]; v = [c[k] - a[k] for k in range(3)]
        n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); L = math.sqrt(sum(q * q for q in n))
        if L < 1e-9: continue
        d = [q / L * .0015 for q in n]
        m.poly([tuple(q[k] + d[k] for k in range(3)) for q in (a, b, c)], slot, color)
        m.poly([tuple(q[k] - d[k] for k in range(3)) for q in (c, b, a)], slot, color)
def band(m, a, b, w, color, slot='metal'):
    """Flat two-sided strip w wide from a to b (far level)."""
    d = [b[i] - a[i] for i in range(3)]
    s = (w / 2, 0, 0) if abs(d[2]) > abs(d[0]) else (0, 0, w / 2)
    both(m, [tuple(p[i] + q * s[i] for i in range(3)) for p, q in ((a, -1), (b, -1), (b, 1), (a, 1))], slot, color)
def lod0(m, lod=0):
    n = 6 if lod else 16
    prof = [(0, .2), (.22, .22), (.34, .29), (.39, .39), (.405, .4), (.375, .405), (.31, .33), (.2, .28), (0, .27)]
    if lod: prof = [(0, .2), (.34, .29), (.4, .4), (.3, .33), (0, .28)]
    m.lathe(prof, n, slot='metal', color=IRON)
    for i in range(3):
        a = 6.2832 * i / 3 + .5; c, s = math.cos(a), math.sin(a)
        beam(m, (.35 * c, .35 * s, -.04), (.22 * c, .22 * s, .25), .04, .04, 'metal', IRON)
    if not lod:
        m.lathe([(.29, .315), (.17, .33), (0, .36)], 9, slot='concrete', color=ASH, smooth=False)
    for a, b, r in (((-.3, -.12, .37), (.22, .1, .42), .065), ((-.16, .22, .38), (.14, -.2, .46), .055)):
        d = [b[i] - a[i] for i in range(3)]; P = lambda t: tuple(a[i] + d[i] * t for i in range(3))
        k = 4 if lod else 8
        m.tube(a, P(.5), r, r * .96, k, 'wood', BARK, False); m.tube(P(.5), b, r * .9, r * .6, k, 'wood', CHAR, False)
        if not lod:
            m.tube(a, P(-.004), r * .99, r * .99, k, 'wood', END, True)
            m.tube(b, P(1.01), r * .6, r * .2, k, 'wood', CHAR, True)
        else: m.tube(P(-.01), a, r, r, k, 'wood', END, True)
def lod1(m):
    m.lathe([(0, .2), (.35, .31), (.405, .4), (0, .34)], 6, slot='metal', color=IRON)
    for i in range(3):
        a = 6.2832 * i / 3 + .5; c, s = math.cos(a), math.sin(a)
        band(m, (.35 * c, .35 * s, -.04), (.22 * c, .22 * s, .26), .05, IRON)
    band(m, (-.3, -.12, .39), (.22, .1, .43), .11, BARK, 'wood'); band(m, (-.16, .22, .4), (.14, -.2, .47), .09, CHAR, 'wood')
