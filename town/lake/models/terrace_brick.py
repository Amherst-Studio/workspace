"""Round terrace 4.2 m across of red-brown bricks laid in rings, just above the grass."""
from _parts import *
NAME = 'terrace_brick'; KIND = 'large'; SKIRT = .12; SOLID = []
COL, MORTAR = ('#8a4a38', '#7d4030', '#96563e', '#844a3c', '#6f3b30', '#9a6048'), '#8b7d6d'
def pt(r, a, z): return (r * math.cos(a), r * math.sin(a), z)
def lod0(m, lod=0):
    R = random.Random(11); Z = .05
    if lod:
        n = 24
        for i in range(n):
            a, b = 6.2832 * i / n, 6.2832 * (i + 1) / n
            m.poly([(0, 0, Z), pt(.65, a, Z), pt(.65, b, Z)], 'concrete', COL[(1, 3)[i % 2]])
            for k, (r0, r1) in enumerate(((.65, 1.31), (1.31, 2.1))):
                m.poly([pt(r0, a, Z), pt(r1, a, Z), pt(r1, b, Z), pt(r0, b, Z)], 'concrete', COL[(0, 2, 4, 3)[(i + 2 * k) % 4]])
            m.poly([pt(2.1, a, -.12), pt(2.1, b, -.12), pt(2.1, b, Z), pt(2.1, a, Z)], 'concrete', COL[4])
        return
    n = 40
    for i in range(n):
        a, b = 6.2832 * i / n, 6.2832 * (i + 1) / n
        m.poly([(0, 0, Z - .004), pt(2.09, a, Z - .004), pt(2.09, b, Z - .004)], 'concrete', MORTAR)
        m.poly([pt(2.1, a, -.12), pt(2.1, b, -.12), pt(2.1, b, Z), pt(2.1, a, Z)], 'concrete', R.choice(COL))
    m.poly([pt(.2, 6.2832 * i / 12, Z) for i in range(12)], 'concrete', COL[1])
    edges = [.21, .43, .65, .87, 1.09, 1.31, 1.53, 1.75, 1.97, 2.1]
    for k, (r0, r1) in enumerate(zip(edges, edges[1:])):
        w = (10, 16, 22, 26, 30, 32, 32, 32, 32)[k]; off = R.random()
        for i in range(w):
            a, b = 6.2832 * (i + off) / w, 6.2832 * (i + 1 + off) / w
            g0, g1 = .006 / r0, .006 / r1; q = r1 if k == 8 else r1 - .012
            m.poly([pt(r0, a + g0, Z), pt(q, a + g1, Z), pt(q, b - g1, Z), pt(r0, b - g0, Z)], 'concrete', R.choice(COL))
def lod1(m): lod0(m, 1)
