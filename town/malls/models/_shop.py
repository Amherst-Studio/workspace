"""Helpers for the shopping-centre makers (on top of downtown/models/_parts.py): shopping carts, wheels, strips, lumps."""
from _parts import *

def strip(m, a, b, w, color, slot='metal'):
    """Flat two-sided bar from a to b; w = (dx, dy, dz) is its width as a vector."""
    both(m, [tuple(a[i] - w[i] / 2 for i in range(3)), tuple(b[i] - w[i] / 2 for i in range(3)), tuple(b[i] + w[i] / 2 for i in range(3)), tuple(a[i] + w[i] / 2 for i in range(3))], slot, color)

def wheel(m, x, y, r, w, n=8, axis='x', z=None, color=BLACK, hub=None):
    z = r if z is None else z; d = (w / 2, 0, 0) if axis == 'x' else (0, w / 2, 0)
    m.tube((x - d[0], y - d[1], z), (x + d[0], y + d[1], z), r, n=n, slot='metal', color=color)
    if hub:
        for s in (-1, 1):
            p = [(x + s * (w / 2 + .006), y + r * .55 * math.cos(6.2832 * i / n), z + r * .55 * math.sin(6.2832 * i / n)) for i in range(n)]
            m.poly(p if s > 0 else p[::-1], 'metal', hub)

def quad(m, q, slot, color):
    """A bent quad as two triangles."""
    m.poly([q[0], q[1], q[2]], slot, color); m.poly([q[0], q[2], q[3]], slot, color)

def blob(m, R, x, y, z, rx, ry, h, colors, n=7, rings=((1.0, 0), (.93, .45), (.6, .83)), jit=.14, slot='paint'):
    """Faceted dome standing on z."""
    P = []
    for k, (q, e) in enumerate(rings):
        a0 = k * 3.1416 / n
        P.append([(x + rx * q * (1 + R.uniform(-jit, jit)) * math.cos(a0 + 6.2832 * i / n), y + ry * q * (1 + R.uniform(-jit, jit)) * math.sin(a0 + 6.2832 * i / n), z + h * e * (1 + (R.uniform(-jit, jit) if e else 0))) for i in range(n)])
    for a, b in zip(P, P[1:]):
        for i in range(n):
            j = (i + 1) % n; m.poly([a[i], a[j], b[i]], slot, R.choice(colors)); m.poly([a[j], b[j], b[i]], slot, R.choice(colors))
    top = (x, y, z + h); t = P[-1]
    for i in range(n): m.poly([t[i], t[(i + 1) % n], top], slot, R.choice(colors))

def pallet(m, x, y, w=1.2, d=1.0, z=0, color='#94805f', foot=0):
    for yy in (-d / 2 + .02, 0, d / 2 - .06): m.box(x - w / 2, x + w / 2, y + yy, y + yy + .04, z - foot, z + .11, 'wood', color, 'ud')
    m.box(x - w / 2, x + w / 2, y - d / 2, y + d / 2, z + .11, z + .135, 'wood', color)

# ---------------------------------------------------------------- shopping carts: handle at -Y, nose +Y, 1.0 long
WIRE, CHROME = '#9da1a2', '#868b8d'
# basket corners: rear (handle end) and nose, top and bottom
RT, RB, NT, NB = (.28, -.34, .97), (.24, -.27, .55), (.23, .5, .92), (.19, .44, .63)
def _s(p, s): return (p[0] * s, p[1], p[2])
def _mix(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))

def handle(m, y=0, n=5):
    if n: rod(m, (-.3, y - .46, 1.02), (.3, y - .46, 1.02), .022, 'accent', n)
    else: strip(m, (-.3, y - .46, 1.02), (.3, y - .46, 1.02), (0, 0, .045), 'accent')
    for s in (-1, 1): strip(m, (s * .275, y - .46, 1.02), (s * .28, y - .33, .96), (0, 0, .03), CHROME)

def cart(m, y=0, full=True):
    """full: every wire (~330 triangles); else the outer frame (~120)."""
    Y = lambda p: (p[0], p[1] + y, p[2])
    for s in (-1, 1):
        a, b, c, d = (Y(_s(p, s)) for p in (RT, NT, NB, RB))
        for p, q in ((a, b), (d, c)):
            if full: rod(m, p, q, .011, CHROME, 3)
            else: strip(m, p, q, (0, 0, .025), CHROME)
        strip(m, _mix(a, d, .5), _mix(b, c, .5), (0, 0, .014), WIRE)
        for i in range(6 if full else 3): t = .04 + .92 * i / (5 if full else 2); strip(m, _mix(d, c, t), _mix(a, b, t), (0, .014 if full else .022, 0), WIRE)
        rail = Y((s * .25, -.3, .2)); nose = Y((s * .2, .4, .2))
        for p, q in ((rail, nose), (rail, d), (nose, Y((s * .2, .17, .56)))):
            if full: rod(m, p, q, .014, CHROME, 3)
            else: strip(m, p, q, (.025, 0, 0) if p[2] == q[2] else (0, .028, 0), CHROME)
        for wy in (-.3, .39): wheel(m, s * .25 if wy < 0 else s * .2, y + wy, .065, .035, 6 if full else 4)
    for T, B, k in ((RT, RB, 4), (NT, NB, 4)):
        tl, tr, br, bl = Y(_s(T, -1)), Y(T), Y(B), Y(_s(B, -1))
        strip(m, tl, tr, (0, 0, .024), CHROME); strip(m, bl, br, (0, 0, .02), CHROME)
        for i in range(1, k if full else 2): t = i / (k if full else 2); strip(m, _mix(bl, br, t), _mix(tl, tr, t), (.014, 0, 0), WIRE)
    for i in range(5 if full else 2): t = (i + .5) / (5 if full else 2); strip(m, Y(_mix(_s(RB, -1), _s(NB, -1), t)), Y(_mix(RB, NB, t)), (0, .03, 0), WIRE)
    if full: strip(m, Y((-.2, .4, .2)), Y((.2, .4, .2)), (0, 0, .03), CHROME); strip(m, Y((-.25, -.3, .24)), Y((.25, -.3, .24)), (0, .1, 0), WIRE)
    handle(m, y, 5 if full else 0)

def nested(m, y):
    """A cart pushed into the one in front: only its handle, rear hoop, top rails and back wheels show."""
    handle(m, y, 0)
    for s in (-1, 1):
        a, d = (s * RT[0], y + RT[1], RT[2] + .012), (s * RB[0], y + RB[1], RB[2] + .012)
        strip(m, d, a, (0, .022, 0), CHROME); strip(m, a, (a[0] * .93, y - .08, .975), (0, 0, .022), CHROME); strip(m, (s * .25, y - .3, 0), d, (0, .032, 0), CHROME)
    strip(m, (-.28, y + RT[1], RT[2] + .012), (.28, y + RT[1], RT[2] + .012), (0, 0, .025), CHROME)

def cart_far(m, y0, y1, handles=(0,)):
    """Far cart, or a whole nested row from the handle of the cart at y0 to the one at y1."""
    a, b = (.27, y0 - .34), (.23, y1 + .5)
    for s in (-1, 1):
        q = [(s * .24, a[1] + .07, .55), (s * .19, b[1] - .06, .63), (s * b[0], b[1], .92), (s * a[0], a[1], .97)]
        both(m, q[:3], 'metal', WIRE); both(m, [q[0], q[2], q[3]], 'metal', WIRE)
        strip(m, (s * .25, a[1] + .04, 0), (s * .22, a[1] + .07, .55), (0, .06, 0), CHROME); strip(m, (s * .2, b[1] - .1, 0), (s * .19, b[1] - .15, .6), (0, .06, 0), CHROME)
    both(m, [(-.24, a[1] + .07, .55), (.24, a[1] + .07, .55), (.27, a[1], .97), (-.27, a[1], .97)], 'metal', WIRE)
    for h in handles: strip(m, (-.3, h - .46, 1.02), (.3, h - .46, 1.02), (0, 0, .06), 'accent')
