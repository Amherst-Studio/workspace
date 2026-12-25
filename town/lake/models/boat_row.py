"""Old dark green wooden rowing boat 3.4 m turned over on the bank."""
from _parts import *
NAME = 'boat_row'; KIND = 'large'; SKIRT = .1; SOLID = [(-1.7, 1.7, -.66, .66)]
GREENS = ('#2f4a39', '#36533f', '#2b4233'); WORN = ('#647060', '#70705e'); KEEL, RAIL, INSIDE = '#6f6455', '#776a57', '#6b6354'
H = .50
# station: t from stern (-1) to bow (+1), half beam, sheer height when afloat, keel height
ST = [(-1, .47, .47, .075), (-.78, .56, .435, .035), (-.45, .63, .405, .005), (-.05, .65, .39, 0), (.32, .59, .40, .005), (.63, .45, .43, .025), (.85, .25, .465, .06), (1, 0, .50, .11)]
SEC = [(1, 0), (.965, .34), (.84, .70), (.52, .91), (0, 1)]

def ring(s, sec):
    t, b, sh, k = s; g, top = H - sh, H + .02 - k
    S = sec + [(-a, d) for a, d in sec[-2::-1]]
    return [(1.7 * t, a * b, g + (top - g) * d) for a, d in S]

def tri(m, q, c, smooth=False, slot='wood'):
    q = [p for j, p in enumerate(q) if all(math.dist(p, r) > 1e-6 for r in q[:j])]
    if len(q) == 4: m.poly(q[:3], slot, c, smooth); m.poly([q[0], q[2], q[3]], slot, c, smooth)
    elif len(q) == 3: m.poly(q, slot, c, smooth)

def shell(m, st, sec, lod=0):
    R = [ring(s, sec) for s in st]; r = random.Random(7); n = len(R[0]) - 1
    for A, B in zip(R, R[1:]):
        for i in range(n):
            strake = min(i, n - 1 - i); c = GREENS[strake % 3]
            if not lod and r.random() < .09: c = r.choice(WORN)
            tri(m, [A[i], A[i + 1], B[i + 1], B[i]], c)
            if not lod: tri(m, [(x, y * .96, z - .02) for x, y, z in (A[i], B[i], B[i + 1], A[i + 1])], INSIDE)
    tri_t = R[0]; m.poly(tri_t[::-1], 'wood', '#33503d')
    if not lod: m.poly([(x + .03, y, z) for x, y, z in tri_t], 'wood', INSIDE)

def rails(m, st, w):
    for s in (-1, 1):
        P = [(1.7 * t, s * b, H - sh + .02) for t, b, sh, k in st]
        for a, b in zip(P, P[1:]): beam(m, a, b, w, .045, 'wood', RAIL, True)

def keelstrip(m, st):
    P = [(1.7 * t, 0, H + .028 - k) for t, b, sh, k in st]
    for a, b in zip(P, P[1:]): beam(m, a, b, .05, .035, 'wood', KEEL, True)

def lod0(m):
    shell(m, ST, SEC); rails(m, ST, .04); keelstrip(m, ST)
    t, b, sh, k = ST[0]
    beam(m, (-1.715, 0, H - sh), (-1.715, 0, H + .045 - k), .07, .03, 'wood', KEEL)
    beam(m, (1.71, 0, H - .5), (1.69, 0, H - .06), .05, .045, 'wood', KEEL)
    for x, w, z in ((-1.15, .55, .13), (-.1, .64, .2), (.85, .4, .14)): m.box(x - .1, x + .1, -w, w, z, z + .025, 'wood', INSIDE)
    m.tube((-.75, -.72, .045), (-.62, .72, .045), .065, n=7, slot='wood', color='#5c4c3b')

def lod1(m):
    st = [ST[0], ST[2], ST[4], ST[6], ST[7]]
    shell(m, st, [(1, 0), (.9, .62), (0, 1)], 1); keelstrip(m, [ST[0], ST[3], ST[5], ST[7]])
    for s in (-1, 1):
        for a, b in zip(st, st[1:]):
            p = lambda q, d: (1.7 * q[0], s * (q[1] + .02), H - q[2] + d)
            beam(m, p(a, .022), p(b, .022), .035, .045, 'wood', RAIL, False)
