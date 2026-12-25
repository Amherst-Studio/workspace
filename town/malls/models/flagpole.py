"""A 9 m white flagpole on a round concrete base, United States flag hanging loosely."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop import *
NAME = 'flagpole'; KIND = 'large'; SKIRT = .3; SOLID = [(-.45, .45, -.45, .45)]
RED, WH, BLUE = '#9e2b33', '#dedbd0', '#27365e'
TOP, HOIST, FLY = 8.72, 1.25, 2.1
def S(u, v, off=0):
    """Point on the flag: u along the fly, v down the hoist. It droops and folds away from the pole."""
    x = .07 + FLY * (.62 * u - .1 * u * u) + .07 * math.sin(v * 5 + u * 3) * u
    y = .16 * math.sin(u * 10.5 + v * 1.7) * min(1, u * 2.2) + off
    z = TOP - v * HOIST * (1 - .12 * u) - FLY * .62 * u ** 1.35
    return (x, y, z)
def flag(m, nu, nv, lod=0):
    for j in range(nv):
        for i in range(nu):
            v0, v1, u0, u1 = j / nv, (j + 1) / nv, i / nu, (i + 1) / nu
            c = (BLUE if i < round(nu * .42) and j < round(nv * 7 / 13) else RED if j % 2 == 0 else WH)
            a, b, cc, d = S(u0, v1), S(u1, v1), S(u1, v0), S(u0, v0)
            for t in ((a, b, cc), (a, cc, d)): both(m, list(t), 'paint', c)
    if not lod:
        for r, n in ((.09, 3), (.2, 2), (.31, 3), (.42, 2)):
            for k in range(n):
                v = (k + .5) / n * .52; u = r * .95 + .02; du, dv = .016, .02
                for off in (-.007, .007):
                    p = [S(u - du, v + dv * .5, off), S(u + du, v + dv * .5, off), S(u, v - dv, off)]; m.poly(p if off < 0 else p[::-1], 'paint', WH)
def lod0(m):
    m.lathe([(.45, -.3), (.45, .22), (.38, .3), (.11, .3)], n=14, slot='concrete', color=CONC)
    m.lathe([(.11, .3), (.11, .42), (.08, .46)], n=10, slot='metal', color=GALV)
    pole(m, 0, 0, .3, 9.0, .075, '#e3e4de', 10, r1=.04, cap=True)
    m.lathe([(.001, 8.98), (.07, 9.02), (.1, 9.09), (.07, 9.16), (.001, 9.19)], n=10, slot='metal', color='#c2a24a')
    for x, y in ((.085, -.02), (.085, .02)): rod(m, (x, y, 1.25), (.055, y, 8.85), .006, '#cfccc0', 3)
    m.box(.06, .11, -.05, .05, 1.22, 1.3, 'metal', STEEL)
    flag(m, 12, 13)
def lod1(m):
    m.lathe([(.45, -.3), (.45, .25), (.001, .3)], n=8, slot='concrete', color=CONC)
    pole(m, 0, 0, .25, 9.1, .075, '#e3e4de', 4, r1=.04, cap=False)
    flag(m, 5, 7, 1)
