"""White wooden lifeguard chair with a ladder, footboard and arms."""
from _parts import *
NAME = 'chair_guard'; KIND = 'prop'; SKIRT = .2; SOLID = [(-.75, .75, -.8, .7)]
W, WD = '#e7e5dc', '#d3d0c5'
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
    front = lambda s, z: (s * (.68 - .28 * z / 1.9), -.72 + .42 * z / 1.9, z)
    back = lambda s, z: (s * (.68 - .28 * z / 1.9), .62 - .34 * z / 1.9, z)
    for s in (-1, 1):
        beam(m, front(s, -.2), front(s, 2.12), .08, .1, 'wood', W)
        beam(m, back(s, -.2), back(s, 2.62), .08, .1, 'wood', W)
        if not lod:
            beam(m, front(s, .55), back(s, .55), .04, .09, 'wood', WD)
            beam(m, front(s, .15), back(s, 1.45), .035, .07, 'wood', WD, False)
            x = s * .44; m.box(x - .065, x + .065, -.34, .34, 2.12, 2.155, 'wood', W)
    m.box(-.44, .44, -.32, .3, 1.855, 1.9, 'wood', W)
    for z in (2.2, 2.42): m.box(-.42, .42, back(1, z)[1] - .075, back(1, z)[1] - .045, z, z + .15, 'wood', W)
    m.box(-.54, .54, -.66, -.33, 1.34, 1.38, 'wood', WD)
    if lod:
        for z in (.45, 1.0): m.box(front(-1, z)[0], front(1, z)[0], front(1, z)[1] - .02, front(1, z)[1] + .02, z - .04, z + .04, 'wood', W)
        return
    for i in range(4):
        z = .27 + i * .29; x, y, _ = front(1, z); m.box(-x, x, y - .08, y + .04, z, z + .045, 'wood', W)
    beam(m, back(-1, .55), back(1, .55), .04, .09, 'wood', WD, False)
    beam(m, back(-1, .1), back(1, 1.4), .03, .07, 'wood', WD, False)
def lod1(m):
    front = lambda s, z: (s * (.68 - .28 * z / 1.9), -.72 + .42 * z / 1.9, z)
    back = lambda s, z: (s * (.68 - .28 * z / 1.9), .62 - .34 * z / 1.9, z)
    for s in (-1, 1):
        band(m, front(s, -.2), front(s, 2.12), .09, W, 'wood'); band(m, back(s, -.2), back(s, 2.62), .09, W, 'wood')
    for y0, y1, z in ((-.32, .3, 1.9), (-.66, -.33, 1.38)): both(m, [(-.48, y0, z), (.48, y0, z), (.48, y1, z), (-.48, y1, z)], 'wood', W)
    band(m, (-.42, back(1, 2.35)[1] - .06, 2.38), (.42, back(1, 2.35)[1] - .06, 2.38), .36, W, 'wood')
    for z in (.45, 1.0): band(m, front(-1, z), front(1, z), .08, W, 'wood')
