"""Mountain Farms, Route 9 (Russell Street), Hadley: the open-air strip that replaced the 1973 enclosed mall.

KNOWN   footprint ring (record). One storey (record, Wikipedia). Strip of separate stores, rebuilt about 1999-2004; Walmart
        at the east end, opened 2000; the grocer (Whole Foods) toward the far end (DeadMalls, Wikipedia; read).
        Tenant names: the centre's own directory page, read 24 Dec 2026.
INFERRED the north-west side of the ring is the shop front (it faces the car park and Route 9, and steps unit by unit);
        the south-east side is service; unit edges follow the steps of the ring.
INVENTED which tenant sits where between the two ends, every height, colour, portal shape, window layout and window
        display, the covered walk's posts, street furniture and cart corrals, the second "PHARMACY" door, the grocer's
        end gable, the raised roofs, all back-of-house detail and roof plant. No photograph was seen.
GROUND  the walk, doors and dock stand on engine/terrain.py's height at each spot (SEAT fixes the raise).
"""
import math, os, sys
import numpy as np
from shapely.geometry import Polygon, Point, box as area
from mesh import Mesh
from letters import sign, width
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
import terrain                                   # read only: the ground the walk and doors must meet

NAME = 'mountain_farms'
IDS = ['ma-113143_900839']
ROOF = 5.5
SEAT = {'ma-113143_900839': 0.59}
SCHEME = 11                                      # grey steel service doors
DEEP = -2.3                                      # walls go below the lowest ground of the service side
GROUND = None

# unit: sign, front edges, parapet height, wall (slot, colour), trim, portal (kind, slot, colour), sign colour, canopy colour, style
def U(text, edges, h, wall, trim, kind, portal, ink='#f1ecdd', canopy='#35564a', style='sans', span=None):
    return dict(text=text, edges=edges, h=h, wall=wall, trim=trim, kind=kind, portal=portal, ink=ink, canopy=canopy, style=style, span=span)

UNITS = [
    U('WALMART', [1, 3], 8.3, ('block', '#b9b4a6'), '#2f5d8c', 'flat', ('stucco', '#2d5f96'), '#f4f4ee', '#6d7a86'),
    U('TALON FURNITURE', [5], 6.9, ('brick', '#8c4a38'), '#d8cdb4', 'step', ('stucco', '#d5c6a2'), '#4a2a1e', '#6e3b30'),
    U('MATTRESS FIRM', [7], 6.4, ('stucco', '#cfc3a8'), '#eee6d0', 'flat', ('stucco', '#e1d8c2'), '#8a2226', '#7b2e2c'),
    U("MICHAELS", [9], 7.6, ('stucco', '#b9936b'), '#e6dcc4', 'arch', ('stucco', '#e4d9bf'), '#a3242b', '#35564a'),
    U('MARSHALLS', [11], 8.0, ('brick', '#94533d'), '#ddd2ba', 'gable', ('stucco', '#d9ccae'), '#1f3763', '#2f4762', 'serif'),
    U('THE PAPER STORE', [13, 15, 16, 17, 18, 19], 6.3, ('clapboard', '#d8d3c2'), '#f0ece0', 'gable', ('clapboard', '#c6c9b8'), '#2e4a3a', '#35564a', 'serif'),
    U('PANERA BREAD', [21], 7.1, ('stucco', '#b88a4e'), '#e7d7b4', 'arch', ('stone', '#b3a48a'), '#3f2717', '#6b4a2a', 'serif'),
    U('WARBY PARKER', [23], 6.5, ('brick', '#a2674d'), '#e2dccb', 'flat', ('metal_panel', '#d9dcd8'), '#22324d', '#43505a'),
    U('J.CREW FACTORY', [25], 7.3, ('stucco', '#ded8c8'), '#f2eee2', 'step', ('stucco', '#2b3f55'), '#f1ecdd', '#2b3f55', 'serif'),
    U('AT&T', [27], 6.2, ('metal_panel', '#8f979c'), '#c8ced1', 'flat', ('metal_panel', '#e3e5e2'), '#1d5d8f', '#4d5962'),
    U("JERSEY MIKE'S", [29, 31, 33], 6.6, ('brick', '#87463a'), '#d9cfb8', 'gable', ('stucco', '#d8ccb0'), '#8c2025', '#8c2f2b'),
    U('ULTA BEAUTY', [35], 7.9, ('stucco', '#a9a49a'), '#dad6cb', 'flat', ('stucco', '#e8e3d8'), '#b4532a', '#5a5552'),
    U('FAMOUS FOOTWEAR', [37], 6.7, ('brick', '#9b5a41'), '#e0d6bd', 'step', ('stucco', '#d6c092'), '#1f3560', '#35564a'),
    U("DAVE'S HOT CHICKEN", [39], 7.4, ('board_batten', '#4c4f52'), '#b8b0a2', 'flat', ('stucco', '#e6e0d2'), '#b4282c', '#3b3d40'),
    U('EASTERN MOUNTAIN SPORTS', [41], 7.0, ('wall_shingle', '#8a7a5e'), '#d8cfb5', 'gable', ('board_batten', '#5c6b52'), '#f1ead6', '#44553f', span=(0, .23)),
    U('OLD NAVY', [41], 8.1, ('stucco', '#c7bfae'), '#e9e3d2', 'flat', ('stucco', '#23406b'), '#f4f2ea', '#2b4468', span=(.23, .48)),
    U('HOMEGOODS', [41], 6.6, ('brick', '#8f4f3c'), '#ddd3bc', 'arch', ('stucco', '#ded4bc'), '#7a1f2a', '#6e3b30', 'serif', span=(.48, .72)),
    U('BARNES & NOBLE', [41], 8.6, ('stone', '#b7ab92'), '#e6dfca', 'gable', ('brick', '#7f4434'), '#efe3bd', '#2f4a3c', 'serif', span=(.72, 1)),
    U('FIVE BAYS', [43], 6.2, ('stucco', '#d6c8a6'), '#eee6cf', 'none', None),
    U('WHOLE FOODS MARKET', [45, 47, 49], 7.7, ('brick', '#97604a'), '#d9cfae', 'gable', ('wood', '#8a6a45'), '#f0e8cc', '#3c5a39', 'serif'),
]
UNITS[18]['text'] = ''          # edge 43: a small unnamed unit between the two anchors

def letters(m, *a):
    """sign() without the side strips: the faces stand 2-3 cm off the board, which halves the triangles."""
    t = Mesh(); sign(t, *a)
    if not a[-1]:
        t.f = [f for f in t.f if len(f[0]) == 3]
    m.add(t)

class Wall:
    """One ring edge as a local frame: s along it, o out from it."""
    def __init__(s, ring, i):
        a, b = np.array(ring[i], float), np.array(ring[(i + 1) % len(ring)], float)
        s.i, s.a = i, a
        s.L = float(np.linalg.norm(b - a)); s.d = (b - a) / s.L; s.n = np.array([s.d[1], -s.d[0]])
        s.yaw = math.atan2(s.d[1], s.d[0])
    def gz(s, u, o=1.5):
        """Game ground at (u, o), relative to the model floor."""
        x, y, _ = s.P(u, o, 0)
        return float(GROUND(x, y)) - SEAT[IDS[0]]
    def P(s, u, o, z):
        q = s.a + s.d * u + s.n * o
        return (q[0], q[1], z)
    def quad(s, m, u0, u1, z0, z1, o, slot, col):
        if u1 - u0 > .005 and z1 - z0 > .005:
            m.poly([s.P(u0, o, z0), s.P(u1, o, z0), s.P(u1, o, z1), s.P(u0, o, z1)], slot, col)
    def box(s, m, u0, u1, o0, o1, z0, z1, slot, col, skip=''):
        t = Mesh(); t.box(u0, u1, -o1, -o0, z0, z1, slot, col, skip); m.add(t, (s.a[0], s.a[1], 0), s.yaw)

def holes(w, m, u0, u1, z0, z1, ops, slot, col, depth=.28, glass='#2c4049', step=2.7, door=None):
    """Wall from u0..u1 with real openings ops=[(a,b,zlo,zhi)] , reveals, recessed glass and mullions."""
    at = u0
    for a, b, lo, hi in ops:
        w.quad(m, at, a, z0, z1, 0, slot, col); w.quad(m, a, b, z0, lo, 0, slot, col); w.quad(m, a, b, hi, z1, 0, slot, col)
        # reveals
        m.poly([w.P(a, 0, lo), w.P(a, -depth, lo), w.P(a, -depth, hi), w.P(a, 0, hi)], slot, col)
        m.poly([w.P(b, -depth, lo), w.P(b, 0, lo), w.P(b, 0, hi), w.P(b, -depth, hi)], slot, col)
        m.poly([w.P(a, 0, hi), w.P(a, -depth, hi), w.P(b, -depth, hi), w.P(b, 0, hi)], slot, col)
        m.poly([w.P(a, -depth, lo), w.P(a, 0, lo), w.P(b, 0, lo), w.P(b, -depth, lo)], 'concrete', '#8e8b84')
        w.quad(m, a, b, lo, hi, -depth, 'glass', glass)
        n = max(1, round((b - a) / step))
        for k in range(n + 1):
            u = a + (b - a) * k / n
            w.quad(m, max(a, u - .04), min(b, u + .04), lo, hi, -depth + .08, 'metal', '#3b4043')
        if hi - lo > 2.4:
            w.quad(m, a, b, lo + 1.85, lo + 1.93, -depth + .1, 'metal', '#3b4043')
        w.quad(m, a, b, lo, lo + .13, -depth + .11, 'metal', '#3b4043')
        at = b
    w.quad(m, at, u1, z0, z1, 0, slot, col)

def dress(w, m, a, b, lo, hi, h, depth=.28):
    """What stands in a shop window: ceiling lights, sale posters, display tables, figures or blinds (h picks)."""
    o = -depth + .014
    q = lambda u0, u1, z0, z1, col, up=0, slot='paint': w.quad(m, u0, u1, z0, z1, o + up, slot, col)
    L = b - a; kind = h % 5
    q(a + .25, b - .25 - (h % 3) * .3, hi - .42, hi - .3, '#a89a72', .004, 'lit_glass')
    if kind in (0, 3):                                    # posters
        for i, col in enumerate((('#b8483a', '#d9d3c0', '#3f6f8a', '#c99a3a')[h % 4], '#d9d3c0')[:2 if L > 2.6 else 1]):
            u = a + .35 + i * (L - 1.5)
            q(u, u + .8, lo + .55, lo + 1.65, col, .008)
            q(u + .1, u + .7, lo + .72, lo + .95, '#e8e4d6' if col != '#d9d3c0' else '#8a3a34', .03)
    elif kind == 1:                                       # figures on a plinth
        q(a + .3, b - .3, lo + .13, lo + .4, '#6d6457')
        for i in range(int(L // 1.2)):
            u = a + .7 + i * 1.15
            col = ('#7d5a55', '#5f7285', '#8b846f', '#66735c')[(h + i) % 4]
            m.poly([w.P(u + .1, o + .004, lo + .4), w.P(u + .34, o + .004, lo + .4), w.P(u + .46, o + .004, lo + 1.38), w.P(u - .02, o + .004, lo + 1.38)], 'paint', col)
            m.poly([w.P(u + .15, o + .008, lo + 1.45), w.P(u + .29, o + .008, lo + 1.45), w.P(u + .34, o + .008, lo + 1.66), w.P(u + .22, o + .008, lo + 1.77), w.P(u + .1, o + .008, lo + 1.66)], 'paint', '#948a7c')
    elif kind == 2:                                       # shelving
        for z in (.55, 1.05, 1.55):
            q(a + .2, b - .2, lo + z, lo + z + .09, '#77736a')
            q(a + .35, a + .35 + L * .4, lo + z + .09, lo + z + .36, ('#8a6a4a', '#64707a', '#7a7f66')[int(z) + h % 2], .004)
    else:                                                 # half-drawn blinds
        q(a + .08, b - .08, hi - 1.0 - (h % 2) * .25, hi - .46, '#8f9290')

def bollard(w, m, u, o, z, col='#c2a12f'):
    w.box(m, u - .08, u + .08, o - .08, o + .08, z - .1, z + .95, 'paint', col, 'd')

def bench(w, m, u, o, z):
    w.box(m, u - .9, u + .9, o, o + .5, z + .4, z + .48, 'wood', '#7a5a3c')
    w.box(m, u - .9, u + .9, o, o + .07, z + .55, z + .95, 'wood', '#7a5a3c', 'd')
    for v in (u - .75, u + .68):
        w.box(m, v, v + .07, o + .02, o + .45, z, z + .4, 'metal', '#33373a', 'du')

def cart(w, m, u, o, z):
    for dz0, dz1 in ((.5, .95),):
        w.box(m, u - .28, u + .28, o, o + .8, z + dz0, z + dz1, 'metal', '#8f9598', 'd')
    w.box(m, u - .24, u + .24, o + .05, o + .72, z, z + .12, 'metal', '#45494c', 'd')
    w.box(m, u - .28, u + .28, o - .06, o, z + .98, z + 1.04, 'paint', '#a03a30', 'd')

def corral(w, m, pieces, u, o, z, n=4):
    """Cart corral in front of an anchor: two dark rails and a few trolleys."""
    for side in (-.75, .75):
        for i in range(2):
            pieces.append(('rail_modern', *w.P(u + side, o + .6 + 1.2 * i, z), w.yaw + math.pi / 2, 1, 1))
    for i in range(n):
        cart(w, m, u - .02 * (i % 2), o + .2 + .55 * i, z)

def doors(w, m, c, z0=0, depth=.28):
    """A pair of glazed doors standing in the storefront at u=c."""
    o = -depth + .09
    for u in (c - 1.0, c - .02, c + .96):
        w.box(m, u, u + .06, o, o + .07, z0 + .14, z0 + 2.46, 'metal', '#c3c6c4', 'bdu')
    w.quad(m, c - .94, c + .96, z0 + 2.36, z0 + 2.45, o + .062, 'metal', '#c3c6c4')
    w.quad(m, c - .94, c + .96, z0 + .14, z0 + .34, o + .06, 'metal', '#c3c6c4')
    for u in (c - .2, c + .14):
        w.quad(m, u, u + .05, z0 + .9, z0 + 1.45, o + .14, 'metal', '#e0e0dc')

def parapet(w, m, u0, u1, h, slot, col, trim, j, lod):
    w.quad_back = None
    m.poly([w.P(u1, -.4, ROOF), w.P(u0, -.4, ROOF), w.P(u0, -.4, h), w.P(u1, -.4, h)], slot, col)
    if lod:
        m.poly([w.P(u0, -.4, h), w.P(u0, 0, h), w.P(u1, 0, h), w.P(u1, -.4, h)], 'concrete', trim)
        return
    for u, flip in ((u0 + .006, 1), (u1 - .006, 0)):
        q = [w.P(u, -.4, ROOF), w.P(u, 0, ROOF), w.P(u, 0, h), w.P(u, -.4, h)]
        m.poly(q[::-1] if flip else q, slot, col)
    w.box(m, u0, u1, -.46, .14, h + j, h + .2 + j, 'concrete', trim)

def walk(w, m, u0, u1, z, col, lod, posts=True, dz=0):
    """Covered walk: paving, roof slab with fascia, posts on brick feet."""
    if u1 - u0 < .6:
        return
    j = (w.i % 7) * .014
    w.box(m, u0, u1, .006, 2.9, z + j, z + .34 + j, 'metal_panel', col, 'blr' if lod else 'b')
    if lod:
        return
    w.box(m, u0, u1, 2.9, 3.0, z + .08 + j, z + .26 + j, 'paint', '#e4ddc8', 'b')
    m.poly([w.P(u0 + .05, .012, z - .02 + j), w.P(u0 + .05, 2.6, z - .02 + j), w.P(u1 - .05, 2.6, z - .02 + j), w.P(u1 - .05, .012, z - .02 + j)][::-1], 'paint', '#cfc9b8')
    if posts:
        n = max(1, round((u1 - u0) / 6.6))
        for k in range(n):
            u = u0 + (u1 - u0) * (k + .5) / n
            w.box(m, u - .24, u + .24, 2.34, 2.82, dz + .14, dz + 1.0, 'brick', '#83503f', 'du')
            m.poly([w.P(u - .24, 2.34, dz + 1.0), w.P(u - .24, 2.82, dz + 1.0), w.P(u + .24, 2.82, dz + 1.0), w.P(u + .24, 2.34, dz + 1.0)][::-1], 'concrete', '#bdb6a6')
            w.box(m, u - .11, u + .11, 2.47, 2.69, dz + 1.0, z + j - .006, 'paint', '#ded7c3', 'dub')

def fit(text, room, cap, style):
    return min(cap, room / width(text, 1.0, style))

def portal(w, m, pieces, unit, c, pw, h, lod, dz=0):
    """Projecting entrance frontispiece: two piers, a head carrying the name, one of four tops."""
    slot, col = unit['portal']; trim = unit['trim']; kind = unit['kind']
    a, b = c - pw / 2, c + pw / 2
    big = unit['text'] in ('WALMART', 'WHOLE FOODS MARKET', 'BARNES & NOBLE')
    o = 3.25 if big else 3.12
    top = h + (1.0 if big else .65); head = 3.95
    pier = .95 if big else .7
    for u0, u1 in ((a, a + pier), (b - pier, b)):
        w.box(m, u0, u1, o - .9, o, dz + .14, head, slot, col, 'du')
        if not lod:
            w.box(m, u0 - .08, u1 + .08, o - .98, o + .08, dz - .3, dz + 1.05, 'stone', '#9d9584', 'd')
            w.box(m, u0 - .06, u1 + .06, o - .96, o + .06, head - .24, head - .006, 'concrete', trim, 'u')
    w.box(m, a, b, .008, o, head, top, slot, col, 'b')
    w.box(m, a, b, -.3, .008, h + .21, top, slot, col, 'fdu')
    if kind == 'gable':
        rise = min(2.0, pw * .17); e = .25
        m.poly([w.P(a, o, top), w.P(b, o, top), w.P(c, o, top + rise)], slot, col)
        m.poly([w.P(b, -.3, top), w.P(a, -.3, top), w.P(c, -.3, top + rise)], slot, col)
        for u0, u1, z0, z1 in ((a - e, c, top + .02, top + rise + .1), (c, b + e, top + rise + .1, top + .02)):
            m.poly([w.P(u0, o + .28, z0), w.P(u1, o + .28, z1), w.P(u1, -.4, z1), w.P(u0, -.4, z0)], 'roof_seam', '#4b5a52')
            if not lod:
                m.poly([w.P(u0, o + .28, z0 - .16), w.P(u1, o + .28, z1 - .16), w.P(u1, o + .28, z1), w.P(u0, o + .28, z0)], 'paint', trim)
                m.poly([w.P(u1, o + .28, z1 - .16), w.P(u0, o + .28, z0 - .16), w.P(u0, o, z0 - .16), w.P(u1, o, z1 - .16)], 'paint', trim)
        if not lod:
            r = min(.42, rise * .3); zc = top + rise * .42
            m.poly([w.P(c + r * math.cos(t), o + .03, zc + r * math.sin(t)) for t in np.arange(8) * math.pi / 4], 'glass', '#33474f')
    elif kind == 'arch':
        rise = min(1.5, pw * .14); n = 8 if not lod else 3
        pts = [(c - pw * .32 * math.cos(math.pi * k / n), top + rise * math.sin(math.pi * k / n)) for k in range(n + 1)]
        m.poly([w.P(u, o, z) for u, z in pts][::-1], slot, col)
        m.poly([w.P(u, o - .4, z) for u, z in pts], slot, col)
        for (u0, z0), (u1, z1) in zip(pts, pts[1:]):
            m.poly([w.P(u0, o - .46, z0 + .006), w.P(u0, o + .12, z0 + .006), w.P(u1, o + .12, z1 + .006), w.P(u1, o - .46, z1 + .006)], 'metal', trim)
    elif kind == 'step':
        w.box(m, c - pw * .28, c + pw * .28, o - .45, o - .004, top, top + .7, slot, col, 'd')
        if not lod:
            w.box(m, c - pw * .30, c + pw * .30, o - .5, o + .12, top + .7, top + .88, 'concrete', trim)
    if not lod:
        if kind != 'gable':
            w.box(m, a - .16, b + .16, o - .5, o + .2, top - .006, top + .24, 'concrete', trim)
        w.box(m, a - .05, b + .05, o - .1, o + .1, head + .3, head + .46, 'concrete', trim, 'b')
        for u in (a + pier / 2, b - pier / 2):
            pieces.append(('sconce', *w.P(u, o, 2.45 + dz), w.yaw, 1.5, 1.5))
        anchor = unit['text'] in ('WALMART', 'PHARMACY', 'WHOLE FOODS MARKET', 'BARNES & NOBLE', 'OLD NAVY', 'MARSHALLS')
        n = max(3, int((pw - 2 * pier) // 2.6) + 1) if anchor else 0      # bollards before the doors of the big stores
        for i in range(n):
            bollard(w, m, a + pier + .2 + (pw - 2 * pier - .4) * i / (n - 1), o + .35, dz,
                    '#c2a12f' if unit['text'] in ('WALMART', 'PHARMACY') else '#4a4d50')
    text = unit['text']
    if text and not lod:                                    # a raised panel behind the name
        w.quad(m, a + .3, b - .3, head + .48, head + .56, o + .012, 'paint', trim)
    if text:
        z0, z1 = head + .55, top - .25
        cap = fit(text, pw - .9, min(1.35 if big else .95, z1 - z0), unit['style'])
        lines = [text]
        if cap < .5 and ' ' in text:                        # two lines where the unit is narrow
            ws = text.split(' '); k = len(ws) // 2 if len(ws) > 2 else 1
            lines = [' '.join(ws[:k]), ' '.join(ws[k:])]
            cap = min(fit(t, pw - .8, min(.75, (z1 - z0) / 2.4), unit['style']) for t in lines)
        total = cap * (1.35 * len(lines) - .35); base = (z0 + z1) / 2 + total / 2 - cap
        for k, t in enumerate(lines):
            x, y, _ = w.P(c, o + .10, 0)
            letters(m, t, x, y, base - k * cap * 1.35, cap, w.yaw, .02, 'paint', unit['ink'], unit['style'], lod)

def shop(w, m, pieces, unit, u0, u1, main, lod, k):
    """One unit's stretch of one front edge."""
    slot, col = unit['wall']; h = unit['h']; trim = unit['trim']; L = u1 - u0
    j = (w.i % 5) * .022 + (k % 3) * .009
    dz = max(-1.1, min(.9, float(np.median([w.gz(u) for u in np.linspace(u0 + .3, u1 - .3, 5)]))))
    pw = 0; c = (u0 + u1) / 2
    if main and unit['portal'] and L > 6:
        want = width(unit['text'], 1.0, unit['style']) * (1.3 if unit['text'] == 'WALMART' else .85) + 2
        pw = min(L - 1.0, max(7.0, min(want, L * .62, 17.0)))
    # storefront openings between brick or stucco piers
    ops = []
    if L > 3.2:
        m0, m1 = u0 + .55, u1 - .55
        nb = max(1, round((m1 - m0) / 5.6))
        cuts = []
        if pw:
            cuts = [(m0, c - pw / 2 + .2), (c - pw / 2 + 1.25, c + pw / 2 - 1.25), (c + pw / 2 - .2, m1)]
        else:
            cuts = [(m0 + (m1 - m0) * i / nb, m0 + (m1 - m0) * (i + 1) / nb) for i in range(nb)]
        for a, b in cuts:
            if b - a < 1.2:
                continue
            n = max(1, round((b - a) / 5.4))
            for i in range(n):
                x0, x1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
                ops.append((x0 + .22, x1 - .22, dz + (.14 if (pw and abs((x0 + x1) / 2 - c) < 1) else .62), dz + 3.3))
    if lod:
        w.quad(m, u0, u1, DEEP, h, 0, slot, col)
        for a, b, lo, hi in ops:
            w.quad(m, a, b, lo, hi, .02, 'glass', '#2c4049')
    else:
        holes(w, m, u0, u1, DEEP, h, ops, slot, col)
        for i, (a, b, lo, hi) in enumerate(ops):
            if lo < dz + .3:
                for off in ((-2.2, 0, 2.2) if b - a > 6.5 else (0,)):
                    doors(w, m, (a + b) / 2 + off, dz)
            else:
                dress(w, m, a, b, lo, hi, w.i * 7 + i * 3 + k)
    parapet(w, m, u0, u1, h, slot, col, trim, j, lod)
    if not lod:
        w.box(m, u0, u1, .006, .2 + j, h - .55, h - .28, 'concrete', trim, 'b')
        w.box(m, u0 + .02, u1 - .02, .007, .09, h - .9, h - .72, slot, trim, 'b')
        for u in (u0, u1):                                   # pilasters at the ends of the unit
            a, b = (u + .008, u + .42) if u == u0 else (u - .42, u - .008)
            w.box(m, a, b, .005, .16 + (k % 2) * .012, dz + .14, h - .56, unit['portal'][0] if unit['portal'] else slot, trim, 'bdu')
        w.box(m, u0, u1, .004, 3.2, DEEP, dz + .14, 'concrete', '#a5a196', 'bd')       # the walk, down to the ground
        upper(w, m, unit, u0, u1, c, pw, h, k)
        if L > 6:                                                                    # things on the walk
            for i, (a, b, lo, hi) in enumerate(ops[:-1]):
                u = (b + ops[i + 1][0]) / 2
                if (i + k) % 2 == 0 and not (pw and abs(u - c) < pw / 2):
                    pieces.append(('planter_box', *w.P(u, .004, dz + .14), w.yaw, 1.3, 1.3))
            u = u0 + L * (.18 if k % 2 else .82)
            if not (pw and abs(u - c) < pw / 2 + 1):
                if k % 3:
                    bench(w, m, u, .45, dz + .14)
                else:                                                                # litter bin and newspaper box
                    w.box(m, u - .3, u + .3, 2.0, 2.55, dz + .14, dz + 1.15, 'metal', '#2f4a3c', 'd')
                    w.box(m, u + .6, u + 1.05, 2.05, 2.5, dz + .14, dz + 1.25, 'paint', '#31598a', 'd')
    z = 3.55 + (k % 3) * .13 + max(-.35, min(dz, .3))
    if pw:
        walk(w, m, u0, c - pw / 2 - .01, z, unit['canopy'], lod, dz=dz)
        walk(w, m, c + pw / 2 + .01, u1, z, unit['canopy'], lod, dz=dz)
        portal(w, m, pieces, unit, c, pw, h, lod, dz)
        if unit['text'] in ('WALMART', 'WHOLE FOODS MARKET') and not lod:
            corral(w, m, pieces, c + pw / 2 + 2.2, 3.6, dz)
    elif L > 2.5:
        walk(w, m, u0, u1, z, unit['canopy'], lod, posts=L > 4, dz=dz)

def upper(w, m, unit, u0, u1, c, pw, h, k):
    """The wall between walk roof and coping: four treatments, so neighbours differ."""
    slot, col = unit['wall']; trim = unit['trim']; z0, z1 = 4.45, h - 1.05
    runs = [(u0 + .6, c - pw / 2 - .3), (c + pw / 2 + .3, u1 - .6)] if pw else [(u0 + .6, u1 - .6)]
    style = (k * 3 + 1) % 4
    for a, b in runs:
        if b - a < 1.6:
            continue
        n = max(1, int((b - a) // (4.8 if style != 2 else 3.0)))
        for i in range(n):
            u = a + (b - a) * (i + .5) / n
            if style == 0 and z1 - z0 > .5:                  # high windows in a surround
                w.box(m, u - 1.15, u + 1.15, .006, .09, z0 - .09, z0, 'concrete', trim, 'b')
                w.quad(m, u - 1.08, u + 1.08, z0, z1, .012, 'paint', trim)
                w.quad(m, u - 1.0, u + 1.0, z0 + .07, z1 - .07, .02, 'glass', '#33474f')
                w.quad(m, u - .03, u + .03, z0 + .07, z1 - .07, .042, 'paint', trim)
            elif style == 1:                                 # projecting piers
                w.box(m, u - .28, u + .28, .006, .17, 4.2, h - .92, slot, col, 'bd')
                w.box(m, u - .36, u + .36, .006, .24, h - .92, h - .76, 'concrete', trim, 'b')
            elif style == 2:                                 # dentil course
                w.box(m, u - .2, u + .2, .006, .2, h - 1.15, h - .9, 'concrete', trim, 'bu')
            elif style == 3 and z1 - z0 > .5:                # timber trellis
                for v in (-.8, 0, .8):
                    w.box(m, u + v - .04, u + v + .04, .006, .1, z0, z1, 'wood', '#6b5238', 'bdu')
                for z in (z0 + .12, z1 - .2):
                    w.quad(m, u - 1.0, u + 1.0, z, z + .09, .11, 'wood', '#6b5238')

def dumpster(w, m, u, z, col):
    w.box(m, u - 1.0, u + 1.0, .5, 1.7, z - .1, z + 1.3, 'metal', col, 'd')
    m.poly([w.P(u - 1.05, .45, z + 1.5), w.P(u - 1.05, 1.75, z + 1.34), w.P(u + 1.05, 1.75, z + 1.34), w.P(u + 1.05, .45, z + 1.5)], 'metal', '#2c2f31')

def back(w, m, pieces, lod, k):
    """Service side: block and brick by bay, pilasters, docks, doors, louvres, pipes."""
    tones = [('block', '#aaa397'), ('block', '#9d968a'), ('block', '#b4ad9f'), ('brick', '#8a5a48')]
    east = w.i in (0, 83, 84, 85, 86); west = w.i == 50
    h = 8.0 if east else 7.4 if west else 6.2 + (w.i * 7 % 3) * .35
    if east: slot, col = 'block', '#b9b4a6'
    elif west: slot, col = 'brick', '#97604a'
    else: slot, col = tones[w.i % 4]
    L = w.L; ops = []
    if west:
        n = 9
        for i in range(n):
            u = 4 + (L - 8) * (i + .5) / n
            ops.append((u - 1.6, u + 1.6, 1.1 if 2 <= i <= 6 else 2.6, 3.9))
    if lod:
        w.quad(m, 0, L, DEEP, h, 0, slot, col)
        for a, b, lo, hi in ops:
            w.quad(m, a, b, lo, hi, .02, 'glass', '#2c4049')
    else:
        holes(w, m, 0, L, DEEP, h, ops, slot, col, step=1.7)
    parapet(w, m, 0, L, h, slot, col, '#8d8a83', (w.i % 5) * .022, lod)
    if lod:
        if east or west:
            w.quad(m, 0, L, h - 1.5, h - .8, .02, 'paint', '#2f5d8c' if east else '#3c5a39')
        return
    if east or west:
        w.box(m, 0, L, .006, .09, h - 1.5, h - .8, 'metal_panel', '#2f5d8c' if east else '#3c5a39', 'b')
    if west:                                              # the grocer's end wall: piers between the windows
        dz = w.gz(L / 2)
        for i in range(10):
            u = min(L - .5, max(.5, 4 + (L - 8) * i / 9))
            w.box(m, u - .35, u + .35, .004, .2, 1.0, h - 1.51, 'brick', '#8a5240', 'bdu')
        w.box(m, 0, L, .006, .24, DEEP, 1.0, 'stone', '#9d9584', 'bd')
        for i in (1, 3, 5, 7):
            u = 4 + (L - 8) * (i + .5) / 9
            w.box(m, u - 2.0, u + 2.0, .25, 1.3, 4.15, 4.3, 'metal_panel', '#3c5a39', 'b')
        # a raised timber gable over the name
        c = L * .5; top = h + 1.3
        w.box(m, c - 8, c + 8, -.35, .3, h - 1.52, top, 'wood', '#8a6a45', 'd')
        m.poly([w.P(c - 8, .3, top), w.P(c + 8, .3, top), w.P(c, .3, top + 1.9)], 'wood', '#8a6a45')
        m.poly([w.P(c + 8, -.35, top), w.P(c - 8, -.35, top), w.P(c, -.35, top + 1.9)], 'wood', '#8a6a45')
        for a, b, za, zb in ((c - 8.4, c, top, top + 2.0), (c, c + 8.4, top + 2.0, top)):
            m.poly([w.P(a, .7, za), w.P(b, .7, zb), w.P(b, -.45, zb), w.P(a, -.45, za)], 'roof_seam', '#4b5a52')
            m.poly([w.P(a, .7, za - .2), w.P(b, .7, zb - .2), w.P(b, .7, zb), w.P(a, .7, za)], 'paint', '#d9cfae')
        x, y, _ = w.P(c, .31, 0)
        letters(m, 'WHOLE FOODS MARKET', x, y, h - .45, min(1.2, 14.6 / width('WHOLE FOODS MARKET', 1.0, 'serif')), w.yaw, .03, 'paint', '#f0e8cc', 'serif')
        w.box(m, 0, L, .25, 2.4, DEEP, dz + .1, 'concrete', '#a5a196', 'bd')
        for i in (2, 7):                                  # benches between the planters
            bench(w, m, 4 + (L - 8) * (i + 1) / 9, .3, dz + .1)
        for i in range(9):
            pieces.append(('planter_box', *w.P(4 + (L - 8) * (i + .5) / 9, .25, dz + .1), w.yaw, 1.6, 1.4))
        corral(w, m, pieces, L * .88, 2.8, dz)
        return
    w.box(m, 0, L, .005, .05, DEEP, .9, 'concrete', '#7f7b73', 'bd')
    for u in np.arange(.3, L - .3, 8.2):
        w.box(m, u - .25, u + .25, .006, .18, .9, h - .1, slot, col, 'bd')
    if L < 9:
        return
    nb = int(L // 16) + 1
    for i in range(nb):
        u = L * (i + .5) / nb
        kind = (w.i + i) % 4
        z = min(.6, w.gz(u))
        if i % 2 == 0:                                                    # repainted patch over old openings
            a, b = max(.6, u - 6.5), min(L - .6, u - 1.6 + (w.i % 3) * 2.2)
            tone = '#%02x%02x%02x' % tuple(int(col[j:j + 2], 16) + (-11, 9, -7, 7)[(w.i + i) % 4] for j in (1, 3, 5))
            w.quad(m, a, b, .92, 2.9 + (i % 3) * .7, .012, slot, tone)
        if kind == 0 and not east:                                        # loading dock
            w.box(m, u - 2.2, u + 2.2, .06, 1.3, DEEP, z + .91, 'concrete', '#8b877e', 'bd')
            pieces.append(('dock_door', *w.P(u, .05, z + .91), w.yaw, 1, 1))
            w.quad(m, u - 1.5, u + 1.5, z + .9, z + 4.1, .056, 'metal', '#7d8184')
            w.box(m, u - 2.0, u + 2.0, .19, 1.5, z + 4.35, z + 4.48, 'metal', '#565b5e', 'b')
            for v in (u - 2.45, u + 2.45):
                bollard(w, m, v, 1.1, z)
        else:
            pieces.append(('service_door', *w.P(u, .05, z + .03), w.yaw, 1, 1))
            w.quad(m, u - .5, u + .5, z, z + 2.1, .056, 'metal', '#8b9194')
            w.box(m, u - .9, u + .9, .06, 1.1, DEEP, z + .05, 'concrete', '#8b877e', 'bd')
            w.box(m, u - .7, u + .7, .056, .7, z + 2.45, z + 2.55, 'metal', '#565b5e', 'b')
        v = u + 3.2
        if v < L - 1.5:
            w.box(m, v - .8, v + .8, .006, .12, h - 2.3, h - 1.3, 'metal', '#62676a', 'b')
            for zz in np.arange(h - 2.2, h - 1.4, .34):
                w.quad(m, v - .74, v + .74, zz, zz + .09, .13, 'metal', '#8a9093')
            pieces.append(('electric_meter' if i % 2 else 'gas_meter', *w.P(v - 1.4, .05, z), w.yaw, 1, 1))
        v = u + 5.6
        if v < L - 1.4:
            what = (w.i + i) % 3
            if what == 0:
                dumpster(w, m, v, w.gz(v), ('#3d5a45', '#384f6b', '#6e3f35')[(w.i // 2 + i) % 3])
            elif what == 1:                                               # pallets
                for t in range(3):
                    w.box(m, v - .6 + t * .05, v + .6, .5, 1.5, w.gz(v) - .1 + t * .34, w.gz(v) + .14 + t * .34, 'wood', '#8d7350', 'd')
            else:                                                         # transformer on its pad
                w.box(m, v - .9, v + .9, .8, 2.3, w.gz(v) - .2, w.gz(v) + .15, 'concrete', '#9a968e', 'd')
                w.box(m, v - .7, v + .7, 1.0, 2.0, w.gz(v) + .15, w.gz(v) + 1.55, 'metal', '#46604c', 'd')
        v = u - 3.4
        if v > 1:
            w.box(m, v - .07, v + .07, .006, .15, w.gz(v), h - .2, 'metal', '#6c7072', 'bd')
            w.box(m, v - .2, v + .2, .006, .4, h - .45, h - .19, 'metal', '#6c7072', 'b')
    if L > 45:                                                            # a long duct high on the long walls
        w.box(m, L * .2, L * .42, .19, .75, 4.4, 5.0, 'metal', '#8f9497', 'b')
        w.box(m, L * .42 - .65, L * .42, .19, .75, 5.0, h + .7, 'metal', '#8f9497', 'd')
        for t in np.linspace(.2, .42, 5)[:-1]:
            w.box(m, L * t + .2, L * t + .34, .006, .8, 4.22, 4.4, 'metal', '#4f5356', 'b')

# raised roofs over the bigger boxes: (west, east, south, north, height, wall colour). All invented.
HIGH = [(95, 240, 68, 200, 7.4, '#aaa69a'), (-275, -215, -190, -60, 6.7, '#9a7260'), (-182, -152, -120, -30, 7.0, '#a69c88'),
        (-70, -28, -80, -15, 6.5, '#98948a'), (25, 75, -35, 40, 6.9, '#a7a398')]

def blocks(poly):
    out = []
    for x0, x1, y0, y1, h, col in HIGH:
        g = poly.intersection(area(x0, y0, x1, y1)).buffer(-5, join_style='mitre')
        for p in getattr(g, 'geoms', [g]):
            if p.area > 120:
                p = p.simplify(1.5)
                c = list(p.exterior.coords)[:-1]
                if not p.exterior.is_ccw:
                    c = c[::-1]
                out.append((Polygon(c), c, h, col))
    return out

def roofscape(m, ring, lod):
    poly = Polygon(ring)
    m.poly([(x, y, ROOF) for x, y in ring], 'roof_membrane', '#77756f')
    inner = poly.buffer(-7)
    high = blocks(poly)
    for p, c, h, col in high:
        for (ax, ay), (bx, by) in zip(c, c[1:] + c[:1]):
            m.poly([(ax, ay, ROOF), (bx, by, ROOF), (bx, by, h), (ax, ay, h)], 'metal_panel', col)
        m.poly([(x, y, h) for x, y in c], 'roof_membrane', '#b9b8b0' if h > 7.2 else '#a4a29a' if h < 6.8 else '#77746d')
    def top(x, y, clear):
        for p, c, h, col in high:
            if p.exterior.distance(Point(x, y)) < clear:
                return None
            if p.contains(Point(x, y)):
                return h
        return ROOF
    if not lod:
        rng = np.random.default_rng(7)
        x0, y0, x1, y1 = poly.bounds
        n = 0; laid = []
        for _ in range(4000):                                        # patches: newer and older membrane
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
            a, b = rng.uniform(3, 9), rng.uniform(2, 6)
            r = area(x - a, y - b, x + a, y + b)
            if n < 22 and inner.contains(r) and all(not r.intersects(p) for p in [q[0] for q in high] + laid):
                laid.append(r)
                z = ROOF + .02 + (n % 5) * .008
                m.poly([(x - a, y - b, z), (x + a, y - b, z), (x + a, y + b, z), (x - a, y + b, z)], 'roof_membrane',
                       ('#8d8b84', '#5f5d58', '#a3a29b', '#6a6862')[n % 4])
                n += 1
    for p, c, h, col in high[:1]:                            # skylight rows over the supercentre
        x0, y0, x1, y1 = p.bounds
        for gy in np.arange(y0 + 5, y1, 11):
            for gx in np.arange(x0 + 5, x1, 9):
                if not lod and top(gx, gy, 2.0) == h:
                    t = Mesh(); t.box(-1.1, 1.1, -.55, .55, 0, .3, 'paint', '#d3d8d6', 'd'); m.add(t, (gx, gy, h), .55)
    x0, y0, x1, y1 = poly.bounds
    k = 0
    for gy in np.arange(y0 + 8, y1, 22):
        for gx in np.arange(x0 + 8, x1, 22):
            k += 1
            x, y = gx + (k * 7 % 5) - 2, gy + (k * 11 % 5) - 2
            z = top(x, y, 3.5)
            if not inner.contains(Point(x, y)) or k % 7 == 3 or z is None or (z > 7.2 and k % 2):
                continue
            ang = math.radians(17 if x < 30 else 52)
            t = Mesh()
            if k % 3:
                a, b, h = 1.9, 1.05, 1.15
            else:
                a, b, h = 1.0, .8, .8
            if lod:
                if k % 3:
                    t.box(-a, a, -b, b, 0, h + .25, 'metal', '#a9aca9', 'd')
            else:
                t.box(-a, a, -b, b, 0, .25 + h, 'metal', '#a9aca9' if k % 2 else '#959891', 'd')
                if k % 3:
                    for fx in (-.85, .85):
                        ring6 = [(fx + .6 * math.cos(q), .6 * math.sin(q)) for q in np.arange(4) * math.pi / 2]
                        t.poly([(px, py, .25 + h + .006) for px, py in ring6], 'metal', '#4f5356')
                    t.box(a, a + .9, -.4, .4, .25, .7, 'metal', '#8a8e90', 'dl')
            m.add(t, (x, y, z), ang)

def build(b, lod, m, pieces):
    global GROUND
    GROUND = terrain.around(b['origin'], b['ring'])
    ring = b['ring']; n = len(ring)
    W = [Wall(ring, i) for i in range(n)]
    done = set()
    for k, unit in enumerate(UNITS):
        longest = max(unit['edges'], key=lambda i: W[i].L)
        for i in unit['edges']:
            w = W[i]; done.add(i)
            a, z = unit['span'] or (0, 1)
            if unit['text'] == 'WALMART' and i != longest:          # the supercentre's second door
                shop(w, m, pieces, dict(unit, text='PHARMACY'), w.L * a, w.L * z, True, lod, k)
            else:
                shop(w, m, pieces, unit, w.L * a, w.L * z, i == longest, lod, k)
    # the little returns between two front units
    for i in range(1, 50):
        if i in done:
            continue
        near = [u for u in UNITS if (i - 1) in u['edges'] or (i + 1) in u['edges']]
        u = max(near, key=lambda u: u['h'])
        w = W[i]; slot, col = u['wall']
        w.quad(m, 0, w.L, DEEP, u['h'], 0, slot, col)
        parapet(w, m, 0, w.L, u['h'], slot, col, u['trim'], .012 + (i % 3) * .013, lod)
    for k, i in enumerate([0] + list(range(50, n))):
        back(W[i], m, pieces, lod, k)
    roofscape(m, ring, lod)
