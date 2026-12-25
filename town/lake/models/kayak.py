"""Orange sit-in kayak 3.2 m lying on the grass."""
from _parts import *
NAME = 'kayak'; KIND = 'large'; SKIRT = .03; SOLID = [(-1.6, 1.6, -.36, .36)]
ORANGE, UNDER, RIM, SEAT, CORD = '#d8661f', '#b9561d', '#1c1e1f', '#3a3d40', '#25282a'
L = 1.6
def half(t): return .36 * max(0, 1 - abs(t) ** 2.4) ** .9
def lift(t): return .17 * t ** 6
def top(t): return .29 - .02 * t ** 2 - .012 * t ** 6

def ring(t, full=True):
    """Closed section, going from the keel up the +Y side, over the deck and down -Y."""
    b, k, z = half(t), lift(t), top(t); g = k + (.175 - .03 * t * t - .09 * t ** 6)
    S = [(.55, k + .012), (.90, k + .065), (1, g), (.88, min(g + .035, z - .006)), (.52, z - .022)] if full else [(.75, k + .03), (1, g), (.52, z - .022)]
    R = [(0, k)] + S + [(0, z)] + [(-a, h) for a, h in S[::-1]]
    return [(L * t, a * b, h) for a, h in R]

def hull(m, T, full):
    R = [ring(t, full) for t in T]
    for A, B in zip(R, R[1:]):
        n = len(A)
        for i in range(n):
            j = (i + 1) % n; q = [A[i], A[j], B[j], B[i]]; z = (A[i][2] + A[j][2]) / 2
            c = UNDER if i in (0, n - 1) else ORANGE
            q = [p for k, p in enumerate(q) if all(math.dist(p, r) > 1e-6 for r in q[:k])]
            if len(q) == 4: m.poly([q[0], q[1], q[2]], 'paint', c, True); m.poly([q[0], q[2], q[3]], 'paint', c, True)
            elif len(q) == 3: m.poly(q, 'paint', c, True)

def deckz(x, y):
    t = x / L; R = ring(t); P = sorted((abs(p[1]), p[2]) for p in R[3:7])
    y = abs(y)
    for (a, za), (b, zb) in zip(P, P[1:]):
        if y <= b: return za + (zb - za) * (y - a) / max(b - a, 1e-6)
    return P[-1][1]

CX, RX, RY = -.12, .44, .225
def ellipse(n, k=1.): return [(CX + RX * k * math.cos(6.2832 * i / n), RY * k * math.sin(6.2832 * i / n)) for i in range(n)]

def cockpit(m, n):
    zt = .33; O, I = ellipse(n, 1.07), ellipse(n, .88)
    for i in range(n):
        j = (i + 1) % n; a, b, c, d = O[i], O[j], I[j], I[i]
        m.poly([(*a, deckz(*a) - .008), (*b, deckz(*b) - .008), (*b, zt), (*a, zt)], 'paint', RIM, True)
        m.poly([(*a, zt), (*b, zt), (*c, zt), (*d, zt)], 'paint', RIM)
        m.poly([(*c, .296), (*c, zt), (*d, zt)][::-1], 'paint', RIM); m.poly([(*c, .296), (*d, zt), (*d, .296)][::-1], 'paint', RIM)
    m.poly([(*p, .296) for p in I], 'paint', '#0f1011')

def lod0(m):
    T = [-1, -.95, -.84, -.68, -.48, -.27, -.07, .13, .34, .53, .70, .84, .94, 1]
    hull(m, T, True); cockpit(m, 18)
    plate(m, [(CX - .25, .13, .297), (CX - .25, -.13, .297), (CX + .08, -.13, .297), (CX + .08, .13, .297)][::-1], .012, 'paint', SEAT, 'd')
    plate(m, [(CX - .27, -.14, .295), (CX - .27, .14, .295), (CX - .34, .12, .43), (CX - .34, -.12, .43)], .03, 'paint', SEAT)
    def cord(a, b):
        P = [(a[0] + (b[0] - a[0]) * i / 3, a[1] + (b[1] - a[1]) * i / 3) for i in range(4)]
        for p, q in zip(P, P[1:]): rod(m, (*p, deckz(*p) + .008), (*q, deckz(*q) + .008), .007, CORD, n=4, slot='paint')
    for x0, x1 in ((.50, .86), (-1.04, -.74)):
        w0, w1 = half(x0 / L) * .6, half(x1 / L) * .6
        for a, b in (((x0, w0), (x1, -w1)), ((x0, -w0), (x1, w1)), ((x0, -w0), (x0, w0)), ((x1, -w1), (x1, w1))): cord(a, b)
    for x, r in ((1.12, .075), (-1.24, .06)):
        P = [(x + r * math.cos(6.2832 * i / 10), r * math.sin(6.2832 * i / 10)) for i in range(10)]
        for i in range(10):
            a, b = P[i], P[(i + 1) % 10]; m.poly([(x, 0, deckz(x, 0) + .016), (*a, deckz(*a) + .006), (*b, deckz(*b) + .006)], 'paint', RIM)
    for t in (-.93, .93): rod(m, (L * t, -.04, top(t) - .005), (L * t, .04, top(t) - .005), .016, RIM, slot='paint', caps=True)

def lod1(m):
    hull(m, [-1, -.82, -.45, 0, .45, .82, 1], False)
    O = ellipse(8, 1.07)
    m.poly([(*p, .315) for p in O], 'paint', '#17191a')
    for i in range(8):
        a, b = O[i], O[(i + 1) % 8]; m.poly([(*a, .26), (*b, .26), (*b, .315), (*a, .315)], 'paint', RIM)
    plate(m, [(CX - .27, -.14, .295), (CX - .27, .14, .295), (CX - .34, .12, .43), (CX - .34, -.12, .43)], .03, 'paint', SEAT, 's')
