"""Cast-iron tree grate 1.5 m square with slots around a round opening."""
from _parts import *
NAME = 'tree_grate'; KIND = 'prop'; SOLID = []; LIE = True; SKIRT = .05
def lod0(m):
    c = '#4d4a45'; m.poly([(-.7, -.7, .003), (.7, -.7, .003), (.7, .7, .003), (-.7, .7, .003)], 'metal', '#1b1a18')
    for a in ((-.75, .75, -.75, -.69), (-.75, .75, .69, .75), (-.75, -.69, -.69, .69), (.69, .75, -.69, .69)): m.box(*a, 0, .02, 'metal', c, 'd')
    N = 24
    for r0, r1 in ((.24, .32), (.37, .46), (.51, .62)):
        for i in range(N): a, b = 6.2832 * i / N, 6.2832 * (i + 1) / N; m.poly([(r0 * math.cos(a), r0 * math.sin(a), .016), (r1 * math.cos(a), r1 * math.sin(a), .016), (r1 * math.cos(b), r1 * math.sin(b), .016), (r0 * math.cos(b), r0 * math.sin(b), .016)], 'metal', c)
    for i in range(12): a = 6.2832 * (i + .5) / 12; u = (math.cos(a), math.sin(a)); w = .02; m.poly([(u[0] * r - u[1] * s, u[1] * r + u[0] * s, .012) for r, s in ((.3, -w), (.69, -w), (.69, w), (.3, w))], 'metal', c)
    for sx in (-1, 1):
        for sy in (-1, 1): p = [(sx * .69, sy * .69, .017), (sx * .4, sy * .69, .017), (sx * .69, sy * .4, .017)]; m.poly(p if sx * sy > 0 else p[::-1], 'metal', c)
    # Square fasteners sit on the four triangular corner plates.
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * .60, sy * .60
            m.lathe([(.048, .017), (.040, .020)], n=4, center=(x, y), slot='metal', color='#514d46', smooth=False)
            disc(m, x, y, .020, .040, '#706b61', n=4)

def lod1(m): m.box(-.75, .75, -.75, .75, 0, .012, 'metal', '#45423d', 'd'); disc(m, 0, 0, .017, .24, '#1b1a18', 8)
