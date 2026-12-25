"""Heap of four orange and yellow life jackets."""
from _parts import *
NAME = 'vests_heap'; KIND = 'prop'; SKIRT = .05; SOLID = [(-.45, .45, -.35, .35)]
OR, YE, STRAP, BUCK = '#d8601d', '#e0b01f', '#1f2224', '#4a4f52'
def half(s): return [(s * .025, -.26), (s * .21, -.24), (s * .22, .02), (s * .14, .1), (s * .16, .26), (s * .075, .27), (s * .025, .1)]
def jacket(m, lod, at, yaw, tx, ty, color):
    c, s = math.cos(yaw), math.sin(yaw)
    def P(x, y, z):
        z += x * tx + y * ty
        return (at[0] + x * c - y * s, at[1] + x * s + y * c, at[2] + z)
    if lod:
        q = [(-.22, -.25), (.22, -.25), (.16, .26), (-.16, .26)]
        m.poly([P(x, y, .075) for x, y in q], 'paint', color)
        for a, b in zip(q, q[1:] + q[:1]): m.poly([P(*a, 0), P(*b, 0), P(*b, .075), P(*a, .075)], 'paint', color)
        return
    for side in (-1, 1):
        o = half(side)
        if side < 0: o = o[::-1]
        mx, my = side * .11, -.04
        inner = [(mx + (x - mx) * .7, my + (y - my) * .84) for x, y in o]
        n = len(o)
        for i in range(n):
            j = (i + 1) % n
            m.poly([P(*o[i], 0), P(*o[j], 0), P(*o[j], .045), P(*o[i], .045)], 'paint', color)
            m.poly([P(*o[i], .045), P(*o[j], .045), P(*inner[j], .085), P(*inner[i], .085)], 'paint', color)
        m.poly([P(x, y, .085) for x, y in inner], 'paint', color)
        m.poly([P(x, y, 0) for x, y in o[::-1]], 'paint', color)
    # back yoke behind the neck, and two belts with buckles
    yoke = [(-.13, .2), (.13, .2), (.13, .29), (-.13, .29)]
    m.poly([P(x, y, .03) for x, y in yoke], 'paint', color)
    for y in (-.15, -.03):
        m.poly([P(x, v, .092) for x, v in ((-.19, y), (.19, y), (.19, y + .035), (-.19, y + .035))], 'paint', STRAP)
        m.poly([P(x, v, .098) for x, v in ((-.035, y - .005), (.035, y - .005), (.035, y + .04), (-.035, y + .04))], 'metal', BUCK)
def lod0(m, lod=0):
    jacket(m, lod, (-.24, .04, .005), .35, .03, .02, OR)
    jacket(m, lod, (.23, -.01, .01), -.6, -.04, .03, YE)
    jacket(m, lod, (-.06, -.04, .11), 1.75, .08, -.07, YE)
    jacket(m, lod, (.04, .06, .2), -2.6, -.12, .1, OR)
def lod1(m): lod0(m, 1)
