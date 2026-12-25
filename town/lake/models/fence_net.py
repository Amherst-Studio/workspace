"""Two and a half metres of dark netting on thin black metal posts."""
from _parts import *
NAME = 'fence_net'; KIND = 'prop'; SKIRT = .3; SOLID = [(-1.25, 1.25, -.03, .03)]
C, NET = '#1a1c1e', '#2a302c'
def strip(m, x0, x1, z, h): both(m, [(x0, 0, z), (x1, 0, z), (x1, 0, z + h), (x0, 0, z + h)], 'metal', NET)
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
def lod0(m, lod=0):
    for x in (-1.232, 0, 1.232):
        pole(m, x, 0, -.3, 1.12, .018, C, 3 if lod else 6, cap=not lod)
    strip(m, -1.25, 1.25, 1.06, .014 if lod else .009)
    strip(m, -1.25, 1.25, .08, .014 if lod else .009)
    if lod:
        for z in (.4, .73): both(m, [(-1.25, .004, z), (1.25, .004, z), (1.25, .004, z + .01), (-1.25, .004, z + .01)], 'metal', NET)
        for x in (-.93, -.62, -.31, .31, .62, .93): both(m, [(x - .004, 0, .09), (x + .004, 0, .09), (x + .004, 0, 1.06), (x - .004, 0, 1.06)], 'metal', NET)
        return
    weld(m, -1.25, 1.25, .085, 1.062, 0, .0045, .125, NET)
def lod1(m): lod0(m, 1)
