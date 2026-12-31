"""Stockade board fence, 2.4 m panel, 1.8 m high, pointed boards gone grey; seen from both sides."""
from _parts import *
NAME = 'fence_board'; KIND = 'prop'; SOLID = [(-1.22, 1.22, -.07, .07)]; SKIRT = .3
def lod0(m, h=1.8, pal=('#8b8172', '#7f7668', '#968a78', '#756d61'), miss=(), seed=5):
    R = random.Random(seed)
    for x in (-1.2, 1.2): m.box(x - .05, x + .05, -.01, .09, -.3, h - .02, 'wood', '#6e665a', 'd')
    for z in (.3, h - .4): m.box(-1.15, 1.15, .012, .06, z, z + .085, 'wood', '#79705f', 'lr')
    n = 17; w = 2.4 / n
    for i in range(n):
        if i in miss: continue
        x = -1.2 + i * w; c = R.choice(pal); H = h + R.uniform(-.015, .015); a, b = x + .006, x + w - .006; P = [(a, H - .09), (a, -.08), (b, -.08), (b, H - .09), ((a + b) / 2, H)]
        m.poly([(p, -.012, q) for p, q in P], 'wood', c); m.poly([(p, .008, q) for p, q in reversed(P)], 'wood', c)
        for j in ((3, 4), (4, 0)): m.poly([(P[j[0]][0], -.012, P[j[0]][1]), (P[j[0]][0], .008, P[j[0]][1]), (P[j[1]][0], .008, P[j[1]][1]), (P[j[1]][0], -.012, P[j[1]][1])], 'wood', c)
    # The intact fence keeps its peaked post caps and lower rail supports.
    if not miss:
        for x in (-1.2, 1.2):
            rim = [(x + dx, y, h - .02) for dx, y in ((-.05, -.01), (.05, -.01), (.05, .09), (-.05, .09))]
            for a, b in zip(rim, rim[1:] + rim[:1]):
                m.poly([a, b, (x, .04, h)], 'metal', '#797c78')
        m.box(-1.15, -1.06, .012, .06, .233, .3, 'wood', '#695847', 'lu')
        m.box(1.06, 1.15, .012, .06, .233, .3, 'wood', '#695847', 'ru')

def lod1(m, h=1.8, c='#847a6b'):
    m.box(-1.2, 1.2, -.012, .008, -.08, h - .04, 'wood', c, 'dlr'); [m.box(x - .05, x + .05, .012, .09, -.3, h - .02, 'wood', '#6e665a', 'df') for x in (-1.2, 1.2)]; [m.box(-1.15, 1.15, .012, .06, z, z + .085, 'wood', '#79705f', 'lrf') for z in (.3, h - .4)]
