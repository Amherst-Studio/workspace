"""Highway-type steel guard rail on posts, 2.4 m: the low side of a sloping lot. Dented."""
from _parts import *
NAME = 'guardrail'; KIND = 'prop'; SOLID = [(-1.22, 1.22, -.1, .16)]; SKIRT = .35
def lod0(m, lod=0):
    P = [(-.0, .42), (-.07, .47), (-.07, .53), (-.01, .57), (-.01, .6), (-.07, .64), (-.07, .7), (0, .75)]
    if lod: P = [(0, .42), (-.07, .5), (-.02, .585), (-.07, .67), (0, .75)]
    X = (-1.2, 1.2) if lod else (-1.2, -.3, .25, .7, 1.2); D = {-.3: 0, .25: .035, .7: .01}
    for a, b in zip(X, X[1:]):
        for p, q in zip(P, P[1:]):
            r = [(a, p[0] + D.get(a, 0), p[1]), (b, p[0] + D.get(b, 0), p[1]), (b, q[0] + D.get(b, 0), q[1]), (a, q[0] + D.get(a, 0), q[1])]; m.poly(r, 'metal', '#9da1a1'); m.poly(r[::-1], 'metal', '#8f9393')
    for x in (-1.2, 1.2): m.box(x - .05, x + .05, .02, .14, -.35, .72, 'metal' if lod else 'wood', '#75695a', 'd')

    # The distant model calls this same function. Keep its simplified web.
    if lod:
        return
    # Backing blocks fill the gap to each timber post. Their front edge
    # follows the local dent of the rail's flat central web.
    for x, slope in ((-1.174, 0), (1.174, -.01 / .5)):
        end = math.copysign(1.2, x)
        def rail_y(u):
            return -.01 + slope * (u - end)
        a, b = x - .022, x + .022
        footprint = [(a, rail_y(a)), (b, rail_y(b)), (b, .02), (a, .02)]
        m.poly([(u, v, .57) for u, v in reversed(footprint)], 'metal', GALV)
        m.poly([(u, v, .60) for u, v in footprint], 'metal', GALV)
        for (u, v), (p, q) in ((footprint[1], footprint[2]), (footprint[3], footprint[0])):
            m.poly([(u, v, .57), (p, q, .57), (p, q, .60), (u, v, .60)], 'metal', GALV)
        head = []
        for i in range(6):
            angle = i * math.pi / 3
            u = x + .015 * math.cos(angle)
            head.append((u, rail_y(u), .585 + .015 * math.sin(angle)))
        plate(m, head, .008, 'metal', STEEL, 'd')

def lod1(m): lod0(m, 1)
