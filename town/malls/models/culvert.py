"""Concrete pipe end with wing walls and an iron grate, stones washed out in front."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop import *
NAME = 'culvert'; KIND = 'prop'; SKIRT = .6; SOLID = [(-1.1, 1.1, -.35, .45)]
CZ, RP = .36, .36
def lod0(m, lod=0):
    n = 5 if lod else 16; k = '#9d998e'
    ang = [6.2832 * i / n for i in range(n)]
    ring = [(RP * math.cos(a), CZ + RP * math.sin(a)) for a in ang]
    def edge(a):
        c, s = math.cos(a), math.sin(a); t = min(.62 / abs(c) if abs(c) > 1e-6 else 9, (.95 - CZ) / s if s > 1e-6 else 9, (CZ + .6) / -s if s < -1e-6 else 9)
        return (t * c, CZ + t * s)
    corners = [(.62, .95), (-.62, .95), (-.62, -.6), (.62, -.6)]; cang = [math.atan2(z - CZ, x) % 6.2832 for x, z in corners]
    for i in range(n):
        a, b = ang[i], ang[i] + 6.2832 / n; A, B = ring[i], ring[(i + 1) % n]; E, F = edge(a), edge(b)
        pts = [A, E] + [c for c, t in zip(corners, cang) if a < t < b] + [F, B]
        m.poly([(x, 0, z) for x, z in pts], 'concrete', k)
        if not lod:
            p = [(A[0], 0, A[1]), (B[0], 0, B[1]), (B[0], .42, B[1]), (A[0], .42, A[1])]; m.poly(p, 'concrete', '#4e4b45')
    m.poly([(x, .42, z) for x, z in ring], 'concrete', '#17181a')
    m.box(-.62, .62, 0, .45, -.6, .95, 'concrete', k, 'fd')
    m.box(-.68, .68, -.05, .5, .954, 1.05, 'concrete', CONC)
    for s in (-1, 1):
        q = [(s * .62, 0, -.6), (s * 1.1, -.55, -.6), (s * 1.1, -.55, .32), (s * .62, 0, .94)]
        o = (s * .105, .092, 0)
        f = [q[0], q[1], q[2], q[3]]; b = [(p[0] + o[0], p[1] + o[1], p[2]) for p in f]
        faces = [f, b[::-1], [f[1], b[1], b[2], f[2]], [f[2], b[2], b[3], f[3]]]
        if lod: faces = [f, b[::-1], faces[3]]
        for p in faces: m.poly(p if s > 0 else p[::-1], 'concrete', '#a09c91')
    if lod:
        for x in (-.14, .14): strip(m, (x, -.03, 0), (x, -.03, .72), (.05, 0, 0), '#574438')
        return
    for i in range(6):
        x = -.3 + i * .12; h = math.sqrt(max(0, (RP + .03) ** 2 - x * x)); rod(m, (x, -.03, CZ - h), (x, -.03, CZ + h), .018, '#574438', 5)
    for z in (.2, .52): rod(m, (-.4, -.058, z), (.4, -.058, z), .016, '#4e3e34', 5)
    R = random.Random(33)
    for i in range(15):
        x = R.uniform(-.85, .85); y = R.uniform(-.62, -.12) if abs(x) < .7 else R.uniform(-.7, -.45); s = R.uniform(.07, .15)
        blob(m, R, x, y, -.05, s, s * .8, s * .85, ('#7f7b72', '#8e897d', '#6f6b62'), n=5, rings=((1.0, 0), (.85, .6)), jit=.22, slot='stone')
def lod1(m): lod0(m, 1)
