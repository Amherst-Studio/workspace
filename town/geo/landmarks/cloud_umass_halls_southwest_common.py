"""Shared parts of the two Southwest low rises of this batch (Pierpont and Emerson). Building frame: u east, v north,
turned by 3.5 degrees; wall frame: x along the wall, -y outward. Brick floors over a concrete beam, recessed concrete
ground storeys, board-formed concrete stair ends. No ids of its own."""
import math
import os
import sys
from mesh import Mesh

sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import face, q, bx, lamp, offset

NAME = 'cloud_umass_halls_southwest_common'
IDS = []
TURN = math.radians(3.5)
BRICK = ('#9f7868', '#9b7465', '#a47c6b')
REVEAL = '#775a4e'
SILL = '#a89184'
CONC = '#c5bea0'
CONC2 = '#bab297'
JOINT = '#99947e'
FRAME = '#3b342f'
GLASS = ('#263236', '#2d3a40', '#1f2a2f', '#38444a')
BLIND = '#b9bab2'
MEMB = '#a9a8a2'
DOOR = '#6b5a48'
METAL = '#9a988e'
MOD = 6.0
# (centre, width) in one 6 m module: wide, narrow, narrow, wide; the next floor is shifted by half a module.
ROWS = (((1.05, 1.72), (2.6, .5), (3.4, .5), (4.95, 1.72)),
        ((.4, .5), (1.95, 1.72), (4.05, 1.72), (5.6, .5)))


def layout(L, phase):
    if L < 1.6:
        return []
    if L < 4.6:
        return [(L / 2, 1.72 if L > 2.7 else .5)]
    n = max(1, round(L / MOD))
    p = L / n
    return [(k * p + c * p / MOD, w * min(1, p / MOD * 1.05)) for k in range(n) for c, w in ROWS[phase]]


def window(f, a, b, z, h, k):
    """Deep set dark frame, one mullion in the wide ones, blinds in some, stone sill."""
    r = .18
    f.poly([(a, 0, z), (a, r, z), (a, r, h), (a, 0, h)], 'brick', REVEAL)
    f.poly([(b, r, z), (b, 0, z), (b, 0, h), (b, r, h)], 'brick', REVEAL)
    f.poly([(a, 0, h), (a, r, h), (b, r, h), (b, 0, h)], 'brick', REVEAL)
    q(f, a, b, z, h, -r, GLASS[k % 4], 'glass')
    d = -r + .025
    q(f, a, a + .055, z, h, d, FRAME, 'metal')
    q(f, b - .055, b, z, h, d, FRAME, 'metal')
    q(f, a + .055, b - .055, h - .06, h, d, FRAME, 'metal')
    q(f, a + .055, b - .055, z, z + .07, d, FRAME, 'metal')
    if b - a > 1:
        m = a + (b - a) * (.42 if k % 2 else .58)
        q(f, m - .035, m + .035, z + .07, h - .06, d, FRAME, 'metal')
        if k % 7 in (0, 2, 3, 5):
            drop = (.45, .7, .6)[k % 3]
            l, rr = (m + .035, b - .055) if k % 2 else (a + .055, m - .035)
            q(f, l, rr, h - drop, h - .06, d, BLIND, 'paint')
    f.box(a - .06, b + .06, -.08, r, z - .11, z, 'stone', SILL, 'blr')


def brickwork(f, L, c, tint, lod, seed, z0=None):
    """The brick floors with their windows, from the beam (or z0) to the coping."""
    zb, fh, top = c['zb'], c['fh'], c['top'] - .12
    z0 = zb if z0 is None else z0
    if lod:
        q(f, 0, L, z0, top, 0, tint)
        for i in range(c['nfl']):
            for j, (x, w) in enumerate(layout(L, (i + seed) % 2)):
                q(f, x - w / 2, x + w / 2, zb + i * fh + .86, zb + i * fh + 2.34, .02, GLASS[(i + j) % 4], 'glass')
        return
    z = z0
    for i in range(c['nfl']):
        s, h = zb + i * fh + .86, zb + i * fh + 2.34
        q(f, 0, L, z, s, 0, tint)
        prev = 0
        for j, (x, w) in enumerate(layout(L, (i + seed) % 2)):
            a, b = x - w / 2, x + w / 2
            q(f, prev, a, s, h, 0, tint)
            window(f, a, b, s, h, j * 5 + i * 3 + seed)
            prev = b
        q(f, prev, L, s, h, 0, tint)
        z = h
    q(f, 0, L, z, top, 0, tint)


def beam(f, L, zb):
    """Pale concrete transfer beam under the brick."""
    q(f, 0, L, zb - .36, zb, .06, '#d5d0c1', 'concrete')
    f.poly([(0, -.06, zb), (L, -.06, zb), (L, 0, zb), (0, 0, zb)], 'concrete', '#d5d0c1')
    f.poly([(0, .62, zb - .36), (L, .62, zb - .36), (L, -.06, zb - .36), (0, -.06, zb - .36)], 'concrete', CONC2)


def bays(L):
    n = max(1, round(L / 3.6))
    return n, L / n


def glazing(f, a, b, g, h, k):
    """Dark framed ground floor glazing at the back of the recess: kick panels, tall lights, transoms."""
    d = -.6
    q(f, a, b, g - .5, g + .14, d, CONC2, 'concrete')
    q(f, a, b, g + .14, h, d, GLASS[k % 4], 'glass')
    for j in range(4):
        x = a + (b - a - .07) * j / 3
        q(f, x, x + .07, g + .14, h, d + .03, FRAME, 'metal')
    for j in range(3):
        l, r = a + (b - a - .07) * j / 3 + .07, a + (b - a - .07) * (j + 1) / 3
        for z in (g + .14, g + .68, g + 2.14, h - .07):
            q(f, l, r, z, z + .07, d + .03, FRAME, 'metal')
        if (j + k) % 3 == 0:
            q(f, l, r, g + .21, g + .68, d + .012, '#a7a79d', 'paint')
        if (j + k) % 4 == 1:
            q(f, l, r, g + 2.21, h - .07, d + .012, BLIND, 'paint')


def door(f, a, b, g, h):
    """Glazed entrance: two brown leaves 2.1 m high with vision lights and pull handles, side lights, transom, lamps."""
    d = -.6
    cx = (a + b) / 2
    q(f, a, b, g - .5, g + .02, d, CONC2, 'concrete')
    q(f, a, cx - 1.02, g + .02, h, d, GLASS[1], 'glass')
    q(f, cx + 1.02, b, g + .02, h, d, GLASS[3], 'glass')
    q(f, cx - 1.02, cx + 1.02, g + 2.14, h, d, '#b9ab82', 'lit_glass')
    for x in (a, cx - 1.02, cx + .955, b - .065):
        q(f, x, x + .065, g + .02, h, d + .05, FRAME, 'metal')
    q(f, cx - .955, cx + .955, g + 2.12, g + 2.2, d + .05, FRAME, 'metal')
    for s in (-1, 1):
        l, r = sorted((cx + s * .005, cx + s * .955))
        v0, v1 = sorted((cx + s * .2, cx + s * .38))
        q(f, l, v0, g + .02, g + 2.12, d + .06, DOOR, 'metal')
        q(f, v1, r, g + .02, g + 2.12, d + .06, DOOR, 'metal')
        q(f, v0, v1, g + .02, g + .92, d + .06, DOOR, 'metal')
        q(f, v0, v1, g + 1.88, g + 2.12, d + .06, DOOR, 'metal')
        q(f, v0, v1, g + .92, g + 1.88, d + .02, '#54656a', 'glass')
        u = cx + s * .1
        f.tube((u, .46, g + .92), (u, .46, g + 1.32), .022, n=6, slot='metal', color=METAL)
        for z in (g + .95, g + 1.29):
            f.tube((u, .54, z), (u, .46, z), .016, n=5, slot='metal', color=METAL, caps=False)
        bx(f, cx + s * .5 - .16, cx + s * .5 + .16, -.54, -.47, g + 2.02, g + 2.08, FRAME, 'metal')
        bx(f, l + .08, r - .08, -.54, -.515, g + .06, g + .26, METAL, 'metal')
    bx(f, cx - 1.05, cx + 1.05, -.58, 1.5, g - .35, g + .02, '#a19d92', 'concrete', 'bd')
    bx(f, cx - .75, cx + .75, -.3, .45, g + .02, g + .032, '#57544e', 'metal', 'bd')
    bx(f, cx + 1.16, cx + 1.3, -.55, -.49, g + 1.0, g + 1.3, '#2c2d2e', 'metal')
    q(f, cx + 1.19, cx + 1.27, g + 1.2, g + 1.25, -.485, '#86b08e', 'lit_glass')
    for s in (-1, 1):
        lamp(f, cx + s * min(1.5, (b - a) / 2 - .1), g + 2.3)


def court(f, L, c, gf, lod, doorx=None):
    """Recessed ground storey between square concrete columns."""
    zb = c['zb']
    h = zb - .36
    n, p = bays(L)
    if lod:
        g = min(gf(0), gf(L), gf(L / 2)) - .5
        q(f, 0, L, g, zb, 0, CONC)
        for k in range(n):
            q(f, k * p + .3, (k + 1) * p - .3, gf(k * p + p / 2) + .2, h - .1, .02, GLASS[k % 4], 'glass')
        return
    beam(f, L, zb)
    for k in range(n):
        a, b = k * p + (.36 if k == 0 else .18), (k + 1) * p - (.36 if k == n - 1 else .18)
        g = gf(k * p + p / 2)
        if doorx is not None and k * p <= doorx < (k + 1) * p:
            door(f, a, b, g, h)
        else:
            glazing(f, a, b, g, h, k)
    for k in range(1, n):
        x = k * p
        f.box(x - .18, x + .18, .02, .62, gf(x) - .5, h, 'concrete', CONC, 'bdu')
    for x0, x1, s in ((0, .36, 1), (L - .36, L, -1)):
        g = gf((x0 + x1) / 2) - .5
        q(f, x0, x1, g, h, 0, CONC, 'concrete')
        x = x1 if s > 0 else x0
        pts = [(x, 0, g), (x, .6, g), (x, .6, h), (x, 0, h)]
        f.poly(pts if s > 0 else pts[::-1], 'concrete', CONC2)


def sidedoor(f, cx, g):
    """Painted metal door 2.1 m high in a dark frame: vision light, lever handle, kick plate, closer, lamp."""
    q(f, cx - .55, cx + .55, g + .02, g + 2.14, -.37, '#3a3a37', 'metal')
    q(f, cx - .48, cx + .48, g + .03, g + 2.1, -.355, '#6e675c', 'metal')
    q(f, cx - .47, cx + .47, g + .06, g + .3, -.345, METAL, 'metal')
    q(f, cx - .3, cx - .06, g + 1.2, g + 1.85, -.343, '#54656a', 'glass')
    for x0, x1 in ((cx - .57, cx - .48), (cx + .48, cx + .57)):
        bx(f, x0, x1, -.37, -.28, g + .02, g + 2.16, FRAME, 'metal')
    bx(f, cx - .48, cx + .48, -.37, -.28, g + 2.1, g + 2.16, FRAME, 'metal', 'blr')
    bx(f, cx + .28, cx + .4, -.355, -.27, g + 1.0, g + 1.05, METAL, 'metal')
    bx(f, cx - .2, cx + .2, -.355, -.29, g + 1.99, g + 2.06, FRAME, 'metal')
    bx(f, cx - .9, cx + .9, -.3, .95, g - .4, g + .03, '#8f8b80', 'concrete', 'bd')
    l = Mesh()
    lamp(l, cx + .85, g + 1.95)
    f.add(l, at=(0, .3, 0))


def lower(f, L, c, gf, lod, levels, sdoor=None):
    """Concrete frame below the beam on the low sides: piers, slab edges, strip windows at each level.
    levels: floor heights, lowest first."""
    zb = c['zb']
    h = zb - .36
    n, p = bays(L)

    def foot(a, b):
        """Bottom of a piece between a and b: half a metre under its own stretch of ground."""
        return min(gf(a), gf((a + b) / 2), gf(b)) - .5

    if lod:
        for k in range(n):
            q(f, k * p, (k + 1) * p, foot(k * p, (k + 1) * p), zb, 0, CONC)
        for z in levels:
            if z + 1 > gf(L / 2):
                q(f, .4, L - .4, z + .95, z + 2.15, .02, GLASS[0], 'glass')
        return
    beam(f, L, zb)
    for k in range(n + 1):
        x0, x1 = max(0, k * p - .22), min(L, k * p + .22)
        g = foot(x0, x1)
        q(f, x0, x1, g, h, .02, CONC, 'concrete')
        for x, s in ((x0, -1), (x1, 1)):
            if 0 < x < L:
                pts = [(x, -.02, g), (x, .3, g), (x, .3, h), (x, -.02, h)]
                f.poly(pts[::-1] if s > 0 else pts, 'concrete', CONC2)
    for k in range(n):
        a, b = k * p + .22, (k + 1) * p - .22
        if k == 0:
            a = .22
        gm = gf((a + b) / 2)
        cuts = []
        isdoor = sdoor is not None and k * p <= sdoor < (k + 1) * p
        for z in levels:
            if isdoor and z <= gm + .1:
                continue
            if z + .7 > gm:
                cuts.append((z + .98, z + 2.18))
        z = foot(a, b)
        if isdoor:
            cx = (a + b) / 2
            q(f, a, cx - .55, z, gm + 2.14, -.3, CONC2, 'concrete')
            q(f, cx + .55, b, z, gm + 2.14, -.3, CONC2, 'concrete')
            sidedoor(f, cx, gm)
            z = gm + 2.14
        for s, t in cuts:
            if s < z + .05 or t > h - .1:
                continue
            q(f, a, b, z, s, -.3, CONC2, 'concrete')
            q(f, a, b, s, t, -.4, GLASS[(k + int(t)) % 4], 'glass')
            f.poly([(a, .3, s), (b, .3, s), (b, .4, s), (a, .4, s)], 'stone', SILL)
            f.poly([(a, .3, t), (a, .4, t), (b, .4, t), (b, .3, t)], 'concrete', CONC2)
            m = max(1, round((b - a) / .95))
            for j in range(m + 1):
                x = a + (b - a - .06) * j / m
                q(f, x, x + .06, s, t, -.375, FRAME, 'metal')
            for j in range(m):
                l, r = a + (b - a - .06) * j / m + .06, a + (b - a - .06) * (j + 1) / m
                q(f, l, r, s, s + .06, -.375, FRAME, 'metal')
                q(f, l, r, t - .06, t, -.375, FRAME, 'metal')
                if (j + k) % 3 == 0:
                    q(f, l, r, t - .55, t - .06, -.385, BLIND, 'paint')
            z = t
        q(f, a, b, z, h, -.3, CONC2, 'concrete')
    # slab edges stand a little proud of the infill
    for z in levels[1:]:
        for k in range(n):
            a, b = k * p + .22, (k + 1) * p - .22
            if gf((a + b) / 2) < z - .1:
                q(f, a, b, z - .24, z + .04, -.2, CONC, 'concrete')
                f.poly([(a, .2, z + .04), (b, .2, z + .04), (b, .3, z + .04), (a, .3, z + .04)], 'concrete', CONC)
                f.poly([(a, .3, z - .24), (b, .3, z - .24), (b, .2, z - .24), (a, .2, z - .24)], 'concrete', CONC)


def concrete(f, L, z0, z1, lod, lines=(), tint=CONC):
    """Board-formed wall: flat panels divided by narrow joint lines."""
    if lod:
        q(f, 0, L, z0, z1, 0, tint, 'concrete')
        return
    z = z0
    for j in lines:
        if z0 + .1 < j < z1 - .1:
            q(f, 0, L, z, j, 0, tint, 'concrete')
            q(f, 0, L, j, j + .035, 0, JOINT, 'concrete')
            z = j + .035
    q(f, 0, L, z, z1, 0, tint, 'concrete')


def roof(m, ring, c, lod, skip=()):
    """Membrane deck behind a low parapet with a pale metal coping; skip: edges hidden by raised blocks."""
    top, deck = c['top'], c['deck']
    if lod:
        m.poly([(x, y, top - .12) for x, y in ring], 'roof_membrane', MEMB)
        return
    out, inner = offset(ring, .07), offset(ring, -.3)
    m.poly([(x, y, deck) for x, y in inner], 'roof_membrane', MEMB)
    n = len(ring)
    for i in range(n):
        if i in skip:
            continue
        j = (i + 1) % n
        a, b, o, p, u, v = ring[i], ring[j], out[i], out[j], inner[i], inner[j]
        m.poly([(*o, top - .12), (*p, top - .12), (*p, top), (*o, top)], 'metal', '#9b978d')
        m.poly([(*o, top), (*p, top), (*v, top), (*u, top)], 'metal', '#a7a49a')
        m.poly([(*a, top - .12), (*b, top - .12), (*p, top - .12), (*o, top - .12)], 'metal', '#8a867c')
        m.poly([(*v, deck), (*u, deck), (*u, top), (*v, top)], 'brick' if not lod else 'concrete', '#7f6457')


def block(m, u0, u1, v0, v1, z0, z1, lod, lines=(), rail=False):
    """Raised concrete stair or lift head with its own flat lid."""
    for p0, p1 in (((u0, v0), (u1, v0)), ((u1, v0), (u1, v1)), ((u1, v1), (u0, v1)), ((u0, v1), (u0, v0))):
        face(m, p0, p1, lambda f, L: concrete(f, L, z0, z1, lod, lines))
    m.poly([(u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1)], 'roof_membrane', '#8f8e88')
    if lod or not rail:
        return
    pts = [(u0 + .2, v0 + .2), (u1 - .2, v0 + .2), (u1 - .2, v1 - .2), (u0 + .2, v1 - .2)]
    for i, a in enumerate(pts):
        b = pts[(i + 1) % 4]
        for z in (z1 + .5, z1 + .95):
            m.tube((*a, z), (*b, z), .025, n=4, slot='metal', color='#b4b5b0', caps=False)
        n = max(1, round(math.dist(a, b) / 1.3))
        for k in range(n):
            x, y = a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n
            m.tube((x, y, z1), (x, y, z1 + .95), .025, n=4, slot='metal', color='#b4b5b0', caps=False)


def unit(m, x, y, z, w, d, h, lod):
    m.box(x - w / 2, x + w / 2, y - d / 2, y + d / 2, z, z + h, 'metal_panel', '#a4a59f', 'd')
    if not lod:
        m.tube((x, y, z + h), (x, y, z + h + .18), min(w, d) * .3, n=8, slot='metal', color='#6f716e')


def stairlight(f, x, z0, z1, lod):
    """Narrow glazed slot in a concrete stair wall."""
    q(f, x - .35, x + .35, z0, z1, .012, GLASS[2], 'glass')
    if lod:
        return
    for u in (x - .39, x + .33):
        bx(f, u, u + .06, 0, .06, z0, z1, FRAME, 'metal')
    z = z0
    while z < z1 - .5:
        bx(f, x - .33, x + .33, .012, .05, z, z + .06, FRAME, 'metal')
        z += 1.4
    bx(f, x - .42, x + .42, 0, .1, z0 - .1, z0, CONC2, 'concrete')
    bx(f, x - .42, x + .42, 0, .1, z1, z1 + .1, CONC2, 'concrete')
