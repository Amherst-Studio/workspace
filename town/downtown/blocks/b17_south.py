"""Hotel, college houses and the lots south-east."""
from fill import *
def build(P):
    rest(P, (-331,1653,-120,1830))

def detail(P):
    """Flush refuse apron and paired drag marks under the existing bin."""
    for m, x, y, h, _, _, _, opts in P.items:
        if m != 'dumpster_open' or opts.get('block') != 'b17_south':
            continue

        def at(u, v):
            return turn(x, y, h, u, v)

        slab = [at(u, v) for u, v in ((-1.35, -1.1), (1.35, -1.1),
                                      (1.35, 2.4), (-1.35, 2.4))]
        g = Polygon(slab)
        if not box(-331, 1653, -120, 1830).covers(g) or P.bayg.hit(g):
            continue
        if not SURF['paved'].covers(g):
            continue
        P.poly('concrete', slab, h=.002)
        P.strip('joint', [at(-1.35, 1.1), at(1.35, 1.1)], .022, h=.0025)
        for u, end in ((-.78, 2.24), (.78, 1.96)):
            P.strip('stain_rust', [at(u, .74), at(u, 1.42),
                                   at(u + .06, end)], .065, h=.003)
