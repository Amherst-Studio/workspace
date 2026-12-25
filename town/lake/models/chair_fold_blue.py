"""Blue folding canvas chair with wooden arms and frame."""
from _parts import *
NAME = 'chair_fold_blue'; KIND = 'prop'; SKIRT = .05; SOLID = [(-.33, .33, -.32, .34)]
BLUE, BLUE2, WD = '#27598f', '#1f4a7a', '#a57c4e'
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
    for s in (-1, 1):
        x = s * .27
        beam(m, (x, -.3, -.03), (x, .25, .63), .03, .045, 'wood', WD, False)
        beam(m, (x + s * .032, .3, -.03), (x + s * .032, -.24, .63), .03, .045, 'wood', WD, False)
        beam(m, (x, .17, .44), (x, .34, .96), .042, .04, 'wood', WD)
        m.box(x - .035, x + .06, -.3, .29, .63, .66, 'wood', WD)
        if not lod: beam(m, (s * .25, -.2, .452), (s * .25, .22, .452), .024, .03, 'wood', WD, False)
    n = 1 if lod else 4
    seat = [(-.2 + .41 * i / n, .45 - .035 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for (y0, z0), (y1, z1) in zip(seat, seat[1:]): both(m, [(-.237, y0, z0), (.237, y0, z0), (.237, y1, z1), (-.237, y1, z1)], 'paint', BLUE)
    xs = [-.26 + .52 * i / n for i in range(n + 1)]; bulge = lambda x: .045 * (1 - (x / .26) ** 2)
    for a, b in zip(xs, xs[1:]):
        both(m, [(a, .248 + bulge(a), .66), (b, .248 + bulge(b), .66), (b, .334 + bulge(b), .93), (a, .334 + bulge(a), .93)], 'paint', BLUE2)
    if not lod:
        for y, z in ((-.27, .02), (.27, .02)): rod(m, (-.28, y, z), (.28, y, z), .016, WD, 6, 'wood')
        rod(m, (-.27, -.2, .45), (.27, -.2, .45), .016, WD, 6, 'wood')
def lod1(m):
    for s in (-1, 1):
        x = s * .27
        band(m, (x, -.3, -.03), (x, .25, .63), .045, WD, 'wood'); band(m, (x + s * .032, .3, -.03), (x + s * .032, -.24, .63), .045, WD, 'wood')
        band(m, (x, .17, .44), (x, .34, .96), .04, WD, 'wood')
        both(m, [(x - .035, -.3, .66), (x + .06, -.3, .66), (x + .06, .29, .66), (x - .035, .29, .66)], 'wood', WD)
    both(m, [(-.25, -.2, .45), (.25, -.2, .45), (.25, .21, .45), (-.25, .21, .45)], 'paint', BLUE)
    both(m, [(-.26, .27, .66), (.26, .27, .66), (.26, .355, .93), (-.26, .355, .93)], 'paint', BLUE2)
