"""Shared parts of the condominium rows of Amity Place (batch west-condos). Not a landmark itself.

A row is drawn in its own frame: y runs along the row, the front is -x, the back +x, z is the height of the scan. A building file gives
the numbers (dict P), calls row() and garage() and turns the result into the space of the record with turned().
MEASURED per building in its file (scan/<id>.npz): roof planes, bay rhythm, chimney places, garage roofs, ground.
FOUND in outside photographs of the complex (sources in out/research/toa-9555.md): clapboard walls; two-storey front bays, each under its own
small gable with a louvred vent; three windows over three, the middle upper one taller, one casing round each group; doors in the notches
between the bays; back bays with a sliding door, a fixed light over it and two windows above; small hood over the service corner; patios of
brick pavers between lattice screens; sided chimneys with caps; skylights; single garages with white doors; colour schemes tan with grey-blue
trim, and sage green with white trim.
INFERRED: window sizes from the photographs; which notch holds which door.
MADE UP: curtains, lamps, plants, chairs, grills, wreaths (vary from unit to unit), gutter and pipe places.
"""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'lib'))
import numpy as np, shapely
from shapely.geometry import Polygon, box as sbox
from mesh import Mesh

NAME, IDS = 'cloud_west_condos_rows_common', []

GLASS, DARK, ROOF = '#2f3940', '#3b3e40', '#64686a'
PAVE, STEPC, WHITE, METAL = '#8b6f64', '#9b9890', '#d9dad5', '#8d9296'
TAN = dict(wall='#bbb1a0', trim='#5b7088', sash='#d8d9d5', door='#435971', gdoor='#d6d6d0', fence='#6a7a8c', roof=ROOF)
SAGE = dict(wall='#989c84', trim='#d6d7d1', sash='#d8d9d5', door='#6b2a2d', gdoor='#d6d6d0', fence='#d2d3cc', roof=ROOF)

def shade(c, k):
    return '#' + ''.join(f'{max(0, min(255, round(int(c[i:i+2], 16) * k))):02x}' for i in (1, 3, 5))

def lerp(table, y):
    T = sorted(table)
    return float(np.interp(y, [a for a, _ in T], [b for _, b in T]))

# ------------------------------------------------------------ walls, windows, doors (frame F: x along the wall, y = -out, z up)
def flat(F, shape, slot, color, d=0.):
    for p in getattr(shape, 'geoms', [shape]):
        if p.area < 1e-4: continue
        p = shapely.geometry.polygon.orient(p)
        if not p.interiors and p.convex_hull.area - p.area < 1e-5:
            F.poly([(x, -d, z) for x, z in list(p.exterior.coords)[:-1]], slot, color); continue
        for t in shapely.constrained_delaunay_triangles(p).geoms:
            if t.area > 1e-5:
                t = shapely.geometry.polygon.orient(t)
                F.poly([(x, -d, z) for x, z in list(t.exterior.coords)[:-1]], slot, color)

def quad(F, x0, x1, z0, z1, d, color, slot='paint'):
    F.poly([(x0, -d, z0), (x1, -d, z0), (x1, -d, z1), (x0, -d, z1)], slot, color)

def bar(F, x0, x1, z0, z1, d0, d1, color, slot='paint', skip='b'):
    """A board from d0 to d1 out of the wall."""
    F.box(x0, x1, -d1, -d0, z0, z1, slot, color, skip)

def window(F, o, C, lod, k=0):
    """o=(x0,x1,z0,z1). Glass 7 cm behind the siding, white sash, muntins; the casing is drawn by group()."""
    x0, x1, z0, z1 = o
    if lod:
        quad(F, x0, x1, z0, z1, .004, GLASS, 'glass'); return
    s = C['sash']
    quad(F, x0, x1, z0, z1, -.07, GLASS, 'glass')
    for a, b in (((x0, z0), (x0, z1)), ((x1, z1), (x1, z0)), ((x0, z1), (x1, z1)), ((x1, z0), (x0, z0))):
        F.poly([(a[0], 0, a[1]), (a[0], .07, a[1]), (b[0], .07, b[1]), (b[0], 0, b[1])], 'paint', s)
    t = .055
    for a, b, c, e in ((x0, x0+t, z0, z1), (x1-t, x1, z0, z1), (x0+t, x1-t, z0, z0+t+.02), (x0+t, x1-t, z1-t, z1)):
        quad(F, a, b, c, e, -.035, s)
    zm = (z0+z1)/2
    if z1-z0 < .6:                                             # a fixed light: upright muntins only
        for i in range(1, 4):
            x = x0+t+(x1-x0-2*t)*i/4
            quad(F, x-.01, x+.01, z0+t+.02, z1-t, -.055, s)
        return
    bar(F, x0+t, x1-t, zm-.03, zm+.03, -.07, -.025, s)
    w = x1-x0
    n = 3 if w > .8 else 2
    for i in range(1, n):
        x = x0+t+(w-2*t)*i/n
        quad(F, x-.01, x+.01, z0+t+.02, zm-.03, -.055, s); quad(F, x-.01, x+.01, zm+.03, z1-t, -.055, s)
    for z in ((z0+zm)/2, (zm+z1)/2):
        quad(F, x0+t, x1-t, z-.01, z+.01, -.05, s)
    h = (k*37) % 7                                            # blinds and curtains differ from window to window
    if h in (1, 4):
        quad(F, x0+t, x1-t, z1-t-(z1-z0)*(.22 if h == 1 else .45), z1-t, -.064, '#c9c4b6', 'paint')
    if h == 2:
        for a, b in ((x0+t, x0+t+w*.2), (x1-t-w*.2, x1-t)):
            quad(F, a, b, z0+t+.02, z1-t, -.062, '#b7aa98', 'paint')

def group(F, wins, C, lod):
    """One casing round a group of windows that stand side by side (the taller middle one steps it up)."""
    if lod: return
    U = shapely.unary_union([sbox(a-.1, c-.1, b+.1, e+.1) for a, b, c, e in wins])
    U = U.difference(shapely.unary_union([sbox(a, c, b, e) for a, b, c, e in wins]))
    flat(F, U, 'paint', C['trim'], .028)
    for p in getattr(U, 'geoms', [U]):
        R = list(shapely.geometry.polygon.orient(p).exterior.coords)
        for a, b in zip(R, R[1:]):
            F.poly([(a[0], -.028, a[1]), (a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], -.028, b[1])], 'paint', C['trim'])
    lo = min(c for _, _, c, _ in wins)
    bar(F, min(a for a, *_ in wins)-.13, max(b for _, b, *_ in wins)+.13, lo-.15, lo-.101, 0, .07, C['trim'])

def door(F, x, z0, C, lod, w=.92, storm=True, knock=0):
    """Front or back door, 2.1 m high, 8 cm behind the wall, with casing, handle and storm sash."""
    x0, x1, z1 = x-w/2, x+w/2, z0+2.1
    if lod:
        quad(F, x0, x1, z0, z1, .004, C['door']); return
    quad(F, x0, x1, z0, z1, -.08, C['door'])
    for a, b in (((x0, z0), (x0, z1)), ((x1, z1), (x1, z0)), ((x0, z1), (x1, z1)), ((x1, z0), (x0, z0))):
        F.poly([(a[0], 0, a[1]), (a[0], .08, a[1]), (b[0], .08, b[1]), (b[0], 0, b[1])], 'paint', C['sash'])
    for a, b in ((x0-.11, x0), (x1, x1+.11)):
        bar(F, a, b, z0, z1, 0, .03, C['trim'])
    bar(F, x0-.13, x1+.13, z1, z1+.13, 0, .045, C['trim'])
    bar(F, x0, x1, z0-.04, z0+.025, -.08, .04, METAL, 'metal')
    if storm:
        f = shade(C['door'], 1.18)
        for a, b, c, e in ((x0+.03, x0+.11, z0+.03, z1-.03), (x1-.11, x1-.03, z0+.03, z1-.03),
                           (x0+.11, x1-.11, z0+.03, z0+.3), (x0+.11, x1-.11, z1-.11, z1-.03), (x0+.11, x1-.11, z0+.98, z0+1.05)):
            bar(F, a, b, c, e, -.08, -.04, f)
        quad(F, x0+.11, x1-.11, z0+1.05, z1-.11, -.064, '#3d4a54', 'glass')
    else:
        for c, e in ((.2, .75), (.95, 1.45), (1.6, 1.95)):
            for a, b in ((x0+.12, x-.05), (x+.05, x1-.12)):
                bar(F, a, b, z0+c, z0+e, -.08, -.066, shade(C['door'], 1.12))
    F.tube((x1-.13, .02, z0+1.0), (x1-.13, .08, z0+1.0), .03, .03, 8, 'metal', '#b9a574')
    bar(F, x1-.16, x1-.1, z0+1.12, z0+1.19, -.035, -.015, '#b9a574', 'metal')

def lamp(F, x, z):
    bar(F, x-.07, x+.07, z-.14, z+.14, 0, .02, DARK, 'metal')
    bar(F, x-.075, x+.075, z-.11, z+.08, .03, .15, '#e8dfc4', 'glass', '')
    bar(F, x-.1, x+.1, z+.08, z+.12, .02, .17, DARK, 'metal', '')

def wall(m, p0, p1, z0, top, C, lod, wins=(), groups=(), holes=(), k=0, slot='clapboard', color=None):
    """Wall from p0 to p1 (outside on the right hand). top: a height or [(s,z),..] along the wall. wins: openings (x0,x1,z0,z1) in the wall
    frame; groups: lists of windows with one casing; holes: openings drawn by the caller (doors). -> the frame F, to be placed by done()."""
    L = math.dist(p0, p1)
    T = [(0, top), (L, top)] if np.isscalar(top) else list(top)
    S = Polygon([(0, z0), (L, z0)] + T[::-1])
    cut = [sbox(a, c, b, e) for a, b, c, e in list(wins)+list(holes)+[w for g in groups for w in g]]
    F = Mesh()
    if cut and not lod: S = S.difference(shapely.unary_union(cut))
    flat(F, S, slot, color or C['wall'])
    for i, o in enumerate(wins):
        window(F, o, C, lod, k+i); group(F, [o], C, lod)
    for g in groups:
        for i, o in enumerate(g): window(F, o, C, lod, k+i+len(g))
        group(F, g, C, lod)
    F.place = (p0, math.atan2(p1[1]-p0[1], p1[0]-p0[0]))
    return F

def done(m, F):
    (x, y), a = F.place
    m.add(F, at=(x, y, 0), yaw=a)

# ------------------------------------------------------------ roofs and odds
def slab(m, P, color, lod, t=.11, slot='roof_asphalt', edge=None, hide=None):
    """A roof plane with underside and edge; the shingles face up whatever the order of the corners (the game does not draw backs)."""
    if sum(P[i][0]*P[(i+1) % len(P)][1]-P[(i+1) % len(P)][0]*P[i][1] for i in range(len(P))) < 0: P = P[::-1]
    m.poly(P, slot, color)
    if lod: return
    Q = [(x, y, z-t) for x, y, z in P]
    m.poly(Q[::-1], 'paint', shade(color, .9))
    for i in range(len(P)):
        j = (i+1) % len(P)
        if hide and hide(P[i], P[j]): continue
        m.poly([Q[i], Q[j], P[j], P[i]], 'paint', edge or shade(color, .8))

def beam(m, a, b, w, h, color, slot='paint'):
    """Square bar from a to b (rails, rakes, gutters): w across, h up."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b-a)/np.linalg.norm(b-a)
    u = np.cross(d, (0, 0, 1) if abs(d[2]) < .95 else (1, 0, 0)); u /= np.linalg.norm(u)
    v = np.cross(u, d)
    c = [u*w/2+v*h/2, -u*w/2+v*h/2, -u*w/2-v*h/2, u*w/2-v*h/2]
    for i in range(4):
        j = (i+1) % 4
        m.poly([a+c[j], a+c[i], b+c[i], b+c[j]], slot, color)
    m.poly([a+q for q in c], slot, color); m.poly([b+q for q in c[::-1]], slot, color)

def shrub(m, x, y, z, r, color):
    m.lathe([(r*.75, z-.05), (r, z+r*.55), (r*.7, z+r*1.1), (0, z+r*1.35)], 7, (x, y), 'paint', color, False)

def pot(m, x, y, z, k):
    m.lathe([(0, z), (.11, z), (.17, z+.3), (.19, z+.32)], 8, (x, y), 'stucco', ('#8c5a43', '#6f7378', '#a39a89')[k % 3])
    shrub(m, x, y, z+.3, .17, ('#4d6b3c', '#7a5560', '#5c7440')[k % 3])

def lattice(m, p, q, z0, h, color, lod, post=1.5):
    """Lattice screen from p to q: posts, two rails and crossing laths."""
    L = math.dist(p, q); ux, uy = (q[0]-p[0])/L, (q[1]-p[1])/L; nx, ny = uy, -ux
    at = lambda s, z, d=0.: (p[0]+ux*s+nx*d, p[1]+uy*s+ny*d, z)
    if lod:
        for d, a, b in ((.01, 0, L), (-.01, L, 0)):
            m.poly([at(a, z0, d), at(b, z0, d), at(b, z0+h, d), at(a, z0+h, d)][::1 if d > 0 else 1], 'paint', color)
        return
    n = max(1, round(L/post))
    for i in range(n+1):
        c = at(L*i/n, 0)
        m.box(c[0]-.05, c[0]+.05, c[1]-.05, c[1]+.05, z0-.25, z0+h+.08, 'paint', color)
    for z in (z0+.12, z0+h-.03):
        beam(m, at(0, z), at(L, z), .07, .08, color)
    lo, hi = z0+.17, z0+h-.08; H = hi-lo
    for sg, d in ((1, .012), (-1, -.012)):
        s = -H
        while s < L:
            s0, s1, a, b = s, s+H, lo, hi
            if sg < 0: a, b = hi, lo
            if s0 < 0: a, s0 = a+(b-a)*(-s0)/H, 0
            if s1 > L: b, s1 = b-(b-a)*(s1-L)/(s1-s0), L
            if s1-s0 > .06:
                ex, ez = .028, 0
                for side in (1, -1):
                    P = [at(s0, a, d+side*.006), at(min(L, s0+ex), a, d+side*.006), at(min(L, s1+ex), b, d+side*.006), at(s1, b, d+side*.006)]
                    m.poly(P if side > 0 else P[::-1], 'paint', color)
            s += .24

def stoop(m, x, y, floor, g, w, lod, out=-1, deep=.3):
    """Concrete landing and steps down to the ground in front of a door at (x,y); out = -1 toward -x."""
    n = max(1, round((floor-g)/.18))
    r = (floor-g)/n
    for i in range(n):
        d0, d1 = (0, .55) if i == 0 else (.55+.3*(i-1), .55+.3*i)
        m.box(*sorted((x+out*d0, x+out*d1)), y-w/2, y+w/2, g-deep, floor-r*i-.015, 'concrete', STEPC, 'd')

# ------------------------------------------------------------ the row
def row(m, lod, P):
    """See the building files for the meaning of the numbers in P."""
    C = P['col']; xr, zr, k = P['xr'], P['zr'], P['k']; Y0, Y1 = P['Y']
    sk = P.get('skirt', .3)                                      # how far steps and paving reach below the ground
    xfr, xfb = P['front']; xbr, xbb = P['back']                 # recess wall and bay wall, front and back
    gz = P['gable_z']; ez = P['eave_z']; gf, gb = P['ground_front'], P['ground_back']
    Z = lambda x: zr-k*abs(x-xr)
    FL = lambda y: lerp(gf, y)+.3                               # floor of the unit whose door is at y
    BL = lambda y: lerp(gb, y)+.18
    low = lambda g, a, b: min(lerp(g, a), lerp(g, b))-.7
    n = 0
    # ---- front: bays with three over three, notches with the doors
    def cuts(bays, xr_, xb_):
        S, at = [], Y0
        for a, b in sorted(bays):
            a, b = max(a, Y0), min(b, Y1)
            if a > at+.01: S.append((at, a, xr_, False))
            S.append((a, b, xb_, True)); at = b
        if at < Y1-.01: S.append((at, Y1, xr_, False))
        return S
    for i, (a, b, x, bay) in enumerate(cuts(P['fbays'], xfr, xfb)):
        w = b-a; z0 = low(gf, a, b); gr = lerp(gf, (a+b)/2)
        if bay:
            ya, yb = a, b; cy = (a+b)/2; c = w/2; hw = w/2
            o = lambda u, ww, lo, hi: (u-ww/2, u+ww/2, gr+lo, gr+hi)
            low_ = [o(c-.93, .62, .72, 2.32), o(c, .98, .72, 2.32), o(c+.93, .62, .72, 2.32)]
            up_ = [o(c-.93, .62, 3.45, 4.5), o(c, .98, 3.45, 5.12), o(c+.93, .62, 3.45, 4.5)]
            if w < 3.3: low_, up_ = low_[1:2], up_[1:2]
            top = [(0, ez), (hw, gz-.1), (w, ez)]
            F = wall(m, (x, yb), (x, ya), z0, top, C, lod, groups=[low_, up_], k=i*7, color=shade(C['wall'], 1+(i % 3-1)*.014))
            if not lod:
                zv = gr+5.9
                bar(F, c-.3, c+.3, zv-.06, zv+.46, 0, .025, C['trim'])
                for j in range(5): quad(F, c-.23, c+.23, zv+j*.08+.01, zv+j*.08+.055, .032, C['sash'])
                for z in (gr+.3,):
                    bar(F, .0, w, z-.06, z+.06, 0, .014, shade(C['wall'], .93), 'wood')
            done(m, F)
        else:
            doors = [y for y in P['doors'] if a-.01 <= y <= b+.01]
            holes = []; ups = []
            for y in doors:
                s = b-y; holes.append((s-.46, s+.46, FL(y), FL(y)+2.1))
            top = Z(x)
            F = wall(m, (x, b), (x, a), z0, top, C, lod, holes=holes, wins=ups, k=i*7)
            for j, y in enumerate(doors):
                s = b-y
                door(F, s, FL(y), C, lod, storm=P['storm'], knock=i+j)
                if not lod:
                    if w > 1.6: lamp(F, s+.68 if s+.8 < w else s-.68, FL(y)+1.75)
                    else: lamp(F, s, FL(y)+2.4)
                    if (i+j) % 3 == 0:                          # a wreath
                        for t in range(10):
                            u, v = math.cos(t*math.pi/5), math.sin(t*math.pi/5)
                            bar(F, s+u*.17-.05, s+u*.17+.05, FL(y)+1.55+v*.17-.05, FL(y)+1.55+v*.17+.05, -.04, -.02+t*.001, '#5b6b45', 'paint')
            done(m, F)
            if not lod:
                for j, y in enumerate(doors):
                    g = lerp(gf, y)
                    stoop(m, x, y, FL(y), g, min(1.3, w-.06), lod, -1, sk)
                    m.box(x-2.6, x-.86, y-.6, y+.6, g-sk, g+.025+.002*j, 'brick', PAVE, 'd')
    # side walls of the front bays
    for i, (a, b) in enumerate(P['fbays']):
        a, b = max(a, Y0), min(b, Y1)
        for y, p0, p1 in ((a, (xfb, a), (xfr, a)), (b, (xfr, b), (xfb, b))):
            if y in (Y0, Y1): continue
            sw = []
            if not lod and P.get('side_wins', True) and abs(xfr-xfb) > .8 and any(abs(y-d) < 1.4 for d in P['doors']):
                L = abs(xfr-xfb); g = lerp(gf, y)
                sw = [(L/2-.22, L/2+.22, g+.95, g+2.3), (L/2-.22, L/2+.22, g+3.5, g+4.5)]
            done(m, wall(m, p0, p1, lerp(gf, y)-.7, ez, C, lod, wins=sw, k=i*3+1))
    # ---- back: bays with sliding door and two windows, notches with hood and machine
    units = cuts(P['bbays'], xbr, xbb)
    for i, (a, b, x, bay) in enumerate(units):
        w = b-a; z0 = low(gb, a, b); gr = lerp(gb, (a+b)/2); fl = BL((a+b)/2); top = Z(x); c = w/2
        if bay and w > 2.2:
            sw = min(2.2, w-.6)
            slid = [(c-sw/2, c, fl+.03, fl+2.12), (c, c+sw/2, fl+.03, fl+2.12)]
            tr = [(c-sw/2, c, fl+2.3, fl+2.75), (c, c+sw/2, fl+2.3, fl+2.75)]
            hi = min(fl+4.62, top-.27); lo = max(fl+3.02, hi-1.32)                 # clear of the roof that comes down over the bay
            up = [(c-.98, c-.04, lo, hi), (c+.04, c+.98, lo, hi)]
            F = wall(m, (x, a), (x, b), z0, top, C, lod, groups=[slid+tr, up], k=i*5+2, color=shade(C['wall'], 1+(i % 3-1)*.014))
            if not lod:
                bar(F, c-.04, c+.04, fl+.03, fl+2.12, -.07, -.02, C['sash'])
                bar(F, c+.08, c+.11, fl+.95, fl+1.25, -.07, 0, METAL, 'metal')
                m.box(x, x+.55, a+c-sw/2, a+c+sw/2, gr-sk, fl-.02, 'concrete', STEPC, 'dl')
            done(m, F)
        else:
            up = [(c-.33, c+.33, fl+3.5, fl+4.4)] if w > 1.0 else []
            F = wall(m, (x, a), (x, b), z0, top, C, lod, wins=up, k=i*5+2)
            if not lod and w > 1.0:
                lamp(F, max(.2, c-w/2+.25), fl+1.8)
            done(m, F)
            if w > 1.3:
                hood = min(w-.1, 1.9); ym = (a+b)/2
                slab(m, [(x+.95, ym-hood/2, fl+2.3), (x+.95, ym+hood/2, fl+2.3), (x+.02, ym+hood/2, fl+2.72), (x+.02, ym-hood/2, fl+2.72)], C['roof'], lod, .09, edge=C['trim'])
                if not lod:
                    m.box(x+.2, x+.9, ym-.4, ym+.4, gr+.08, gr+.85, 'metal', '#9aa0a0', 'd')
                    m.box(x+.15, x+.95, ym-.46, ym+.46, gr-sk, gr+.078, 'concrete', STEPC, 'd')
                    for j in range(5):
                        m.box(x+.9, x+.912, ym-.34, ym+.34, gr+.2+j*.12, gr+.25+j*.12, 'metal', DARK, 'l')
                    for yy in (ym-hood/2+.08, ym+hood/2-.08):
                        beam(m, (x+.86, yy, gr-.1), (x+.86, yy, fl+2.24), .09, .09, C['trim'])
    for i, (a, b) in enumerate(P['bbays']):
        a, b = max(a, Y0), min(b, Y1)
        if a > Y0+.01: done(m, wall(m, (xbr, a), (xbb, a), lerp(gb, a)-.7, Z(xbb), C, lod) if False else wall(m, (xbr, a), (xbb, a), lerp(gb, a)-.7, [(0, Z(xbr)), (abs(xbb-xbr), Z(xbb))], C, lod))
        if b < Y1-.01: done(m, wall(m, (xbb, b), (xbr, b), lerp(gb, b)-.7, [(0, Z(xbb)), (abs(xbb-xbr), Z(xbr))], C, lod))
    # ---- the two gable ends
    for y, s in ((Y0, 1), (Y1, -1)):
        xl = next((xfb for a, b in P['fbays'] if a-.01 <= y <= b+.01), xfr)
        xh = next((xbb for a, b in P['bbays'] if a-.01 <= y <= b+.01), xbr)
        p0, p1 = ((xl, y), (xh, y)) if s > 0 else ((xh, y), (xl, y))
        S = (lambda x: x-xl) if s > 0 else (lambda x: xh-x)
        pts = [(xl, ez if xl < xfr else Z(xl))] + ([(xfr-.001, ez), (xfr, Z(xfr))] if xl < xfr else []) + [(xr, zr), (xh, Z(xh))]
        T = sorted((S(x), z-.05) for x, z in pts)
        g = lerp(gf, y); c = S(xr)
        gwin = [(c-1.0, c-.5, zr-3.05, zr-2.35), (c-.42, c+.42, zr-3.05, zr-2.0), (c+.5, c+1.0, zr-3.05, zr-2.35)]
        wins = [(c+d-.45, c+d+.45, g+3.55, g+4.75) for d in (-2.9, 2.9)] if P['end_wins'][0 if s > 0 else 1] else []
        F = wall(m, p0, p1, min(lerp(gf, y), lerp(gb, y))-.7, T, C, lod, groups=[gwin], wins=wins, k=11)
        if not lod:
            bar(F, c-.28, c+.28, zr-1.2, zr-.68, 0, .025, C['trim'])
            for j in range(5): quad(F, c-.21, c+.21, zr-1.15+j*.09, zr-1.1+j*.09, .032, C['sash'])
        done(m, F)
        if not lod:
            yy = y-s*.33
            for x, z in ((xfr-.32, Z(xfr-.32)), (xbr+.3, Z(xbr+.3))):
                beam(m, (x, yy, z-.07), (xr, yy, zr-.07), .07, .18, C['trim'])
    # ---- roofs
    R = P.get('over', .3)
    a, b = Y0-R, Y1+R
    xe = xfr-R
    slab(m, [(xe, a, Z(xe)), (xr, a, zr), (xr, b, zr), (xe, b, Z(xe))][::-1], C['roof'], lod, edge=C['trim'], hide=lambda p, q: p[0] == q[0] == xr)
    for ya, yb, x, bay in units:                                 # back slope reaches further down over the bays
        ya = ya-R if ya <= Y0+.01 else ya; yb = yb+R if yb >= Y1-.01 else yb
        xx = x+R
        slab(m, [(xr, ya, zr), (xx, ya, Z(xx)), (xx, yb, Z(xx)), (xr, yb, zr)], C['roof'], lod, edge=C['trim'],
             hide=lambda p, q: p[0] == q[0] == xr or (not bay and p[1] == q[1] and a < p[1] < b))
    for i, (a, b) in enumerate(P['fbays']):
        a, b = max(a, Y0), min(b, Y1); cy = (a+b)/2; hw = (b-a)/2
        sl = (gz-ez)/hw; h = hw+(.14); ze = gz-sl*h; xf = xfb-.28
        xv = xr-(zr-ze)/k; xt = xr-(zr-gz)/k
        up = .06
        slab(m, [(xf, cy, gz+up), (xf, cy-h, ze+up), (xv, cy-h, ze+up), (xt, cy, gz+up)], C['roof'], lod, edge=C['trim'])
        slab(m, [(xf, cy+h, ze+up), (xf, cy, gz+up), (xt, cy, gz+up), (xv, cy+h, ze+up)], C['roof'], lod, edge=C['trim'])
        if not lod:
            for e in (-h, h):
                beam(m, (xf+.01, cy+e, ze-.06), (xf+.01, cy, gz-.06), .06, .2, C['trim'])
    if lod:
        for x, y, top in P['chimneys']:
            m.box(x-.55, x+.55, y-.38, y+.38, Z(x+.55)-.1, top, 'clapboard', C['wall'], 'd')
        return
    # ridge cap, corner boards, gutters, pipes
    beam(m, (xr, Y0-R, zr+.02), (xr, Y1+R, zr+.02), .26, .07, shade(C['roof'], .88), 'roof_asphalt')
    for x, bays, xrc, g, sg in ((xfb, P['fbays'], xfr, gf, -1), (xbb, P['bbays'], xbr, gb, 1)):
        for a, b in bays:
            a, b = max(a, Y0), min(b, Y1); top = ez if sg < 0 else Z(x)-.14
            for y, t in ((a, -1), (b, 1)):
                m.box(*sorted((x+sg*.035, x-sg*.09)), *sorted((y+t*.034, y-t*.09)), lerp(g, y)-.1, top, 'paint', C['trim'], 'd')
    for i, (a, b, x, bay) in enumerate(cuts(P['fbays'], xfr, xfb)):
        if not bay:
            beam(m, (xfr-R-.075, a+.16, Z(xfr-R)-.12), (xfr-R-.075, b-.16, Z(xfr-R)-.12), .12, .11, C['trim'], 'metal')
    for a, b, x, bay in units:
        beam(m, (x+R+.075, a+.02, Z(x+R)-.12), (x+R+.075, b-.02, Z(x+R)-.12), .12, .11, C['trim'], 'metal')
        if bay:
            yy = b-.18
            beam(m, (x+.09, yy, lerp(gb, yy)+.1), (x+.09, yy, Z(x+R)-.2), .08, .08, C['trim'], 'metal')
    for a, b in P['fbays']:
        y = max(a, Y0)+.16
        beam(m, (xfb-.085, y, lerp(gf, y)+.1), (xfb-.085, y, ez-.12), .08, .08, C['trim'], 'metal')
    # chimneys
    for x, y, top in P['chimneys']:
        z0 = Z(x+.55)-.1
        m.box(x-.55, x+.55, y-.38, y+.38, z0, top-.2, 'clapboard', C['wall'], 'du')
        for dx in (-.55, .55):
            for dy in (-.38, .38):
                m.box(x+dx-.06, x+dx+.06, y+dy-.06, y+dy+.06, z0, top-.2, 'clapboard', C['trim'] if P.get('chimney_trim') else shade(C['wall'], .96), 'du')
        m.box(x-.64, x+.64, y-.47, y+.47, top-.199, top-.08, 'metal', '#6e716f')
        for dx in (-.25, .25):
            m.tube((x+dx, y, top-.1), (x+dx, y, top+.04), .11, .11, 8, 'metal', DARK)
    # skylights on the back slope, and vent pipes
    for x, y in P.get('skylights', []):
        x0, x1 = x-.45, x+.45
        slab(m, [(x0, y-.42, Z(x0)+.14), (x1, y-.42, Z(x1)+.14), (x1, y+.42, Z(x1)+.14), (x0, y+.42, Z(x0)+.14)], '#77797a', lod, .15, 'metal')
        m.poly([(x0+.09, y-.33, Z(x0+.09)+.15), (x1-.09, y-.33, Z(x1-.09)+.15), (x1-.09, y+.33, Z(x1-.09)+.15), (x0+.09, y+.33, Z(x0+.09)+.15)], 'glass', '#4a5a68')
    for i, (a, b) in enumerate(P['bbays']):
        y = (a+b)/2+(.7 if i % 2 else -.9); x = xr+2.1+(i % 3)*.3
        m.tube((x, y, Z(x)-.05), (x, y, Z(x)+.32), .055, .055, 7, 'metal', DARK)

def patios(m, lod, P, depth=2.6):
    """Paver patios behind the back bays, lattice screens between them; small things that differ from unit to unit."""
    C = P['col']; gb = P['ground_back']; x = P['back'][1]; xr_ = P['back'][0]
    bays = sorted(P['bbays'])
    edges = [(bays[i][1]+bays[i+1][0])/2 for i in range(len(bays)-1)]
    Y0, Y1 = P['Y']
    for i, y in enumerate(edges):
        g = lerp(gb, y)
        lattice(m, (xr_+1.05, y), (x+depth, y), g+.02, 1.55, C['fence'], lod, 2.0)
    if lod: return
    for i, (a, b) in enumerate(bays):
        cy = (a+b)/2; g = lerp(gb, cy)
        m.box(x+.56, x+depth, cy-1.55, cy+1.55, g-P.get('skirt', .3), g+.03+.003*(i % 2), 'brick', PAVE, 'd')
        px, py = x+depth-.8, cy+(-.6 if i % 2 else .6)
        kind = i % 3
        if kind == 0:                                            # table and two chairs
            m.tube((px, py, g+.03), (px, py, g+.72), .04, .04, 7, 'metal', DARK)
            m.lathe([(0, g+.72), (.45, g+.72), (.45, g+.75), (0, g+.75)], 10, (px, py), 'metal', '#5d6466', False)
        if kind == 1:                                            # covered grill
            m.box(px-.3, px+.3, py-.55, py+.55, g+.03, g+.55, 'metal', '#55595a', 'd')
            m.box(px-.33, px+.33, py-.58, py+.58, g+.56, g+1.0, 'paint', '#3f4446')
        for s in ((-.7, .7) if kind == 0 else (-.9,) if kind == 2 else ()):
            cx = px+(0 if kind == 0 else -.3); yy = py+s*(1 if kind == 0 else -.2)
            col = ('#6b7a6a', '#8a8d8f', '#7b5a4a')[i % 3]
            m.box(cx-.25, cx+.25, yy-.25, yy+.25, g+.4, g+.46, 'wood', col)
            m.box(cx-.25, cx-.19, yy-.25, yy+.25, g+.461, g+.92, 'wood', col)
            for dx in (-.2, .2):
                for dy in (-.2, .2):
                    m.box(cx+dx-.025, cx+dx+.025, yy+dy-.025, yy+dy+.025, g+.02, g+.399, 'wood', DARK, 'du')
        pot(m, x+.85, cy+(1.25 if i % 2 else -1.25), g+.033, i)

def front_garden(m, lod, P, skip=()):
    """Clipped shrubs under the front windows and a pot at some doors."""
    if lod: return
    gf = P['ground_front']; x = P['front'][1]
    greens = ('#4f6440', '#5d6e45', '#6d5c4e', '#47603f')
    for i, (a, b) in enumerate(sorted(P['fbays'])):
        a, b = max(a, P['Y'][0]), min(b, P['Y'][1]); n = 2+i % 2
        for j in range(n):
            y = a+(b-a)*(j+.5)/n+(.1 if (i+j) % 2 else -.1)
            shrub(m, x-.55-.06*((i+j) % 3), y, lerp(gf, y), .3+.07*((i*2+j) % 3), greens[(i+j) % 4])
    for i, y in enumerate(P['doors']):
        if i % 2 == 0: pot(m, P['front'][0]-.3, y+(.45 if i % 4 else -.45), lerp(gf, y)+.3, i+1)

# ------------------------------------------------------------ garages
def garage(m, lod, G, C):
    """A long low garage in its own frame: s along the length, t across (doors at t = 0, the back at t = D). G: at (x,y) of the corner
    s=0,t=0 and yaw (row frame), L, D, rt (t of the ridge), zr, zf, zb (eaves front and back), ground (front pair, back pair),
    doors [(s, width)], cross (s, half width, ridge z, t side) a small gable on one long side, ends [(window?),(window?)]."""
    g = Mesh(); L, D, rt, zr, zf, zb = (G[k] for k in ('L', 'D', 'rt', 'zr', 'zf', 'zb'))
    (f0, f1), (b0, b1) = G['ground']
    fr = lambda s: f0+(f1-f0)*s/L
    holes = [(s-w/2, s+w/2, fr(s)+.02, fr(s)+2.22) for s, w in G['doors']]
    F = wall(g, (0, 0), (L, 0), min(f0, f1)-.6, zf-.03, C, lod, holes=holes)
    for i, (s, w) in enumerate(G['doors']):
        z = fr(s)+.02
        if lod:
            quad(F, s-w/2, s+w/2, z, z+2.2, .004, C['gdoor']); continue
        quad(F, s-w/2, s+w/2, z, z+2.2, -.1, C['gdoor'], 'paint')
        for x in (s-w/2, s+w/2):
            o = 1 if x > s else -1
            F.poly([(x, 0, z), (x, .1, z), (x, .1, z+2.2), (x, 0, z+2.2)][::o], 'paint', C['sash'])
        F.poly([(s-w/2, 0, z+2.2), (s-w/2, .1, z+2.2), (s+w/2, .1, z+2.2), (s+w/2, 0, z+2.2)], 'paint', C['sash'])
        for j in range(4):
            bar(F, s-w/2+.05, s+w/2-.05, z+.06+j*.55, z+.5+j*.55, -.1, -.075, shade(C['gdoor'], .97))
        for x0, x1 in ((s-w/2-.11, s-w/2), (s+w/2, s+w/2+.11)):
            bar(F, x0, x1, z, z+2.2, 0, .03, C['sash'])
        bar(F, s-w/2-.13, s+w/2+.13, z+2.2, z+2.34, 0, .045, C['sash'])
        bar(F, s-.09, s+.09, z+.9, z+.95, -.075, -.04, METAL, 'metal')
        lamp(F, s+w/2+.32, z+1.85)
    done(g, F)
    F = wall(g, (L, D), (0, D), min(b0, b1)-.6, zb-.03, C, lod)
    if not lod and G.get('back_kit', True):
        for i in range(max(1, int(L//6))):
            s = 2.0+i*5.3; z = lerp([(0, b1), (L, b0)], s)
            if zb-z > 1.5:
                bar(F, s, s+.45, z+.7, z+1.2, 0, .12, '#8f9491', 'metal')
                bar(F, s+.19, s+.25, z-.1, z+.699, 0, .06, '#7d8180', 'metal')
    done(g, F)
    for end, x in ((0, 0.), (1, L)):
        # walking outward-right: the end at s=0 looks to -s, the end at s=L to +s
        p0, p1 = ((0, D), (0, 0)) if end == 0 else ((L, 0), (L, D))
        S = (lambda t: D-t) if end == 0 else (lambda t: t)
        T = sorted([(S(0), zf-.06), (S(rt), zr-.06), (S(D), zb-.06)])
        gr = min(f0 if end == 0 else f1, b1 if end == 0 else b0)
        wins = []
        if G['ends'][end]:
            gg = (f0+b0)/2 if end == 0 else (f1+b1)/2
            wins = [(S(rt)-.42, S(rt)+.42, gg+1.0, gg+2.1)]
        F = wall(g, p0, p1, gr-.6, T, C, lod, wins=wins, k=3+end)
        done(g, F)
        if not lod:
            x_ = x-.3 if end == 0 else x+.3
            for t, z in ((-.3, zf-(zr-zf)/rt*.3), (D+.3, zb-(zr-zb)/(D-rt)*.3)):
                beam(g, (x_, t, z-.04), (x_, rt, zr-.04), .07, .17, C['trim'])
            for t, z in ((0, zf), (D, zb)):
                g.box(x-.09 if end else x-.035, x+.035 if end else x+.09, *sorted((t-.034 if t == 0 else t+.034, t+.09 if t == 0 else t-.09)), gr-.1, z-.14, 'paint', C['trim'], 'd')
    o = .3
    a, b = -.32, L+.32
    for t0, z0, t1, z1 in ((-o, zf-(zr-zf)/rt*o, rt, zr), (rt, zr, D+o, zb-(zr-zb)/(D-rt)*o)):
        slab(g, [(a, t0, z0+.03), (b, t0, z0+.03), (b, t1, z1+.03), (a, t1, z1+.03)], C['roof'], lod, edge=C['trim'])
    if not lod:
        beam(g, (a, rt, zr+.05), (b, rt, zr+.05), .24, .07, shade(C['roof'], .88), 'roof_asphalt')
        for t, z in ((-o-.06, zf-(zr-zf)/rt*o), (D+o+.06, zb-(zr-zb)/(D-rt)*o)):
            beam(g, (a, t+(-.015 if t < 0 else .015), z-.07), (b, t+(-.015 if t < 0 else .015), z-.07), .12, .11, C['trim'], 'metal')
        for s in (.18, L-.18):
            beam(g, (s, -.09, fr(s)+.1), (s, -.09, zf-.2), .08, .08, C['trim'], 'metal')
    if G.get('cross'):
        s, hw, cz, side = G['cross']
        ze = zf if side == 0 else zb
        ks = (zr-zf)/rt if side == 0 else (zr-zb)/(D-rt)
        te, sg = (0., 1) if side == 0 else (D, -1)
        tf = te-sg*.3; tv = te+sg*(cz-ze)/ks; tl = te-sg*.3
        lo = cz-hw*.55
        a_, b_ = (s, tf, cz+.04), (s, tv, cz+.04)
        for h in (-hw, hw):
            tw = te+sg*(lo-ze)/ks
            P = [a_, (s+h, tf, lo+.04), (s+h, tw, lo+.04), b_]
            if (h < 0) != (sg > 0): P = P[::-1]
            slab(g, P, C['roof'], lod, edge=C['trim'])
        p0, p1 = ((s-hw, te), (s+hw, te)) if side == 0 else ((s+hw, te), (s-hw, te))
        F = wall(g, (p0[0], p0[1]-sg*.03), (p1[0], p1[1]-sg*.03), ze-.3, [(0, max(ze-.25, lo-.02)), (hw, cz-.05), (2*hw, max(ze-.25, lo-.02))], C, lod)
        done(g, F)
    m.add(g, at=(*G['at'], 0), yaw=G['yaw'])

def turned(m, local, theta):
    """Row frame -> record space."""
    m.add(local, yaw=math.radians(theta))

# ------------------------------------------------------------ the lower gabled end pieces and the front fences
def roof4(m, P, C, lod):
    """slab() for corners given in either order."""
    a = sum(P[i][0]*P[(i+1) % len(P)][1]-P[(i+1) % len(P)][0]*P[i][1] for i in range(len(P)))
    slab(m, P if a > 0 else P[::-1], C['roof'], lod, edge=C['trim'])

def end_piece(m, lod, C, x, y, xr, zr, ze, g, bay=None):
    """A lower gabled piece on the end of a row: x = (x0,x1), y = (at the row, outer end), ridge at xr; bay = (x0,x1,depth) a small shed-
    roofed bay on its gable end."""
    (x0, x1), (ya, yb) = x, y; s = 1 if yb > ya else -1; lo, hi = sorted((ya, yb))
    sill = g+.95
    for p0, p1 in (((x0, hi), (x0, lo)), ((x1, lo), (x1, hi))):
        L = hi-lo
        done(m, wall(m, p0, p1, g-.7, ze, C, lod, wins=[(L/2-.55, L/2+.55, sill, g+2.3)], k=int(abs(p0[0])*3)))
    p0, p1 = ((x1, yb), (x0, yb)) if s > 0 else ((x0, yb), (x1, yb))
    S = (lambda v: x1-v) if s > 0 else (lambda v: v-x0)
    T = sorted([(S(x0), ze), (S(xr), zr-.05), (S(x1), ze)])
    c = S(xr)
    wins = [(c-.4, c+.4, ze+.75, ze+1.6)]
    if bay is None:
        wins += [(c-1.9, c-.9, sill, g+2.3), (c+.9, c+1.9, sill, g+2.3)]
    done(m, wall(m, p0, p1, g-.7, T, C, lod, wins=wins, k=7))
    Z = lambda v, e: zr-(zr-ze)*(v-xr)/(e-xr)
    for e in (x0, x1):
        o = e+(.28 if e > xr else -.28)
        roof4(m, [(o, ya, Z(o, e)), (o, yb+s*.3, Z(o, e)), (xr, yb+s*.3, zr), (xr, ya, zr)], C, lod)
        if not lod:
            beam(m, (o, yb+s*.3, Z(o, e)-.07), (xr, yb+s*.3, zr-.07), .07, .17, C['trim'])
    if bay:
        b0, b1, d = bay; yc = yb+s*d; z1, z0 = ze+.62, ze+.12
        p0, p1 = ((b1, yc), (b0, yc)) if s > 0 else ((b0, yc), (b1, yc))
        L = b1-b0
        done(m, wall(m, p0, p1, g-.7, z0, C, lod, groups=[[(L/2-.85, L/2-.05, sill, g+2.3), (L/2+.05, L/2+.85, sill, g+2.3)]], k=9))
        for bx, p, q in ((b0, max(yb, yc), min(yb, yc)), (b1, min(yb, yc), max(yb, yc))):
            T = [(0, z0 if p == yc else z1), (abs(d), z0 if q == yc else z1)]
            done(m, wall(m, (bx, p), (bx, q), g-.7, T, C, lod))
        o = yc+s*.2
        roof4(m, [(b0-.15, o, z0-.08), (b1+.15, o, z0-.08), (b1+.15, yb+s*.02, z1+.04), (b0-.15, yb+s*.02, z1+.04)], C, lod)

def front_fence(m, lod, C, x, runs, ground, low=None):
    """White lattice fences along the front gardens; runs = [(y0,y1)]; where low is given the garden stands on a timber retaining wall
    down to that level, with wooden steps in the gaps."""
    for a, b in runs:
        g = ground((a+b)/2)
        lattice(m, (x, a), (x, b), g+.02, .82, C['fence'], lod, 1.6)
        if low is not None:
            n = 1 if lod else max(1, round((g-low+.3)/.22))
            h = (g-low+.3)/n
            for j in range(n):
                m.box(x-.3-.012*(j % 2), x-.07, a, b, low-.3+h*j, low-.3+h*(j+1), 'wood', ('#6e5b48', '#675442')[j % 2], 'd' if j == 0 else 'd')
    if low is None or lod: return
    R = sorted(runs)
    for (_, a), (b, _) in zip(R, R[1:]):
        cy = (a+b)/2; g = ground(cy); n = max(1, round((g-low)/.19)); r = (g-low)/n
        for i in range(n):
            x0 = x-.3-.28*i
            m.box(x0-.28, x0+.001*i, cy-.6, cy+.6, low-.35, g-r*(i+1)+.04, 'wood', '#8a765e', 'd')
