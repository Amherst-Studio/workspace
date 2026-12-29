"""Builds the farm buildings and long sheds that engine/farm.py finds: near shell, far shell, no kit pieces.
Shape (outline, eaves, ridge, roof parts) is measured; what a kind looks like is read (FARMS.md names the sources); which
variant, colour, open board, repair or lean-to one shed has is invented, from a fixed seed per id.
A wall is drawn in its own frame: x along the wall, -y outwards, z up from the record's datum. Details stand at least 6 mm
proud of what is behind them. Every detail that shows from afar has a cheap twin in the far shell with the same mean colour."""
import json, math, random, zlib
import numpy as np
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
from mesh import Mesh
from roofs import roof
import farm

GAP = '#2a2520'
CONC = '#9a958b'
STONE = '#87817a'
IRON = '#45464a'
BAY = 4.57                         # 15 feet, the bay of a tobacco shed


def mix(a, b, t):
    f = lambda h: [int(h[i:i + 2], 16) for i in (1, 3, 5)]
    return '#' + ''.join(f'{int(round(x + (y - x) * t)):02x}' for x, y in zip(f(a), f(b)))


def rnd(id_, purpose):
    return random.Random(zlib.crc32(f'{id_}:{purpose}'.encode()))


def draw(r, table):
    return r.choices([k for k, _ in table], [w for _, w in table])[0]


# ---------------------------------------------------------------- colours, (value, weight)
WOOD = [('#8a7f71', 9), ('#7d7265', 9), ('#968b7d', 7), ('#6f6459', 6), ('#857563', 6), ('#9c9489', 4), ('#5f564d', 3)]
RED = [('#5e302a', 6), ('#6b372d', 6), ('#583630', 4), ('#75473c', 4)]
SHED_WALL = [(c, w) for c, w in WOOD] + [(c, w * .7) for c, w in RED] + [('#5d6656', 1.5), ('#c9c4b8', 1)]
SHED_ROOF = [(('roof_seam', '#a9acab'), 8), (('roof_seam', '#8f9392'), 7), (('roof_seam', '#b9bbb8'), 5), (('roof_seam', '#5f7566'), 5),
             (('roof_asphalt', '#4c4a48'), 6), (('roof_asphalt', '#5d5650'), 4), (('roof_seam', '#7f6759'), 2.5),
             (('roof_seam', '#735044'), 1.2)]
METAL = [('#cfcdc4', 6), ('#b9b09c', 5), ('#dcdad3', 5), ('#8d9a8d', 3), ('#6c3a33', 3), ('#8f979c', 3), ('#a59a86', 3), ('#5f7566', 2)]
METAL_ROOF = [(('roof_seam', '#c3c5c3'), 7), (('roof_seam', '#9da1a1'), 6), (('roof_seam', '#5f7566'), 3), (('roof_seam', '#7f8488'), 3),
              (('roof_seam', '#74443b'), 1.5)]
BARN_WALL = [(c, w * 1.6) for c, w in RED] + [('#d6d2c6', 8), ('#c8c2b2', 5)] + [(c, w * .5) for c, w in WOOD]
ROLL = ['#b5622f', '#3f5f7f', '#4f6d55', '#74382f', '#d9d6cc', '#6b7075']

_skins = {}


def skin(rec, kind, walls, roofs, reach=260):
    """Wall and roof of one building, drawn by its seed, but never both the wall and never the roof of a near neighbour of
    its kind while there is a choice. Worked out in the order of the ids, so it comes out the same every time."""
    key = (rec['town'], kind)
    if key not in _skins:
        D = farm.district(rec)
        rows = sorted(i for i, k in D['all'].items() if k == kind)
        done = {}
        for i in rows:
            x, y = D['at'][i]
            near = sorted((math.dist((x, y), D['at'][j]), j) for j in done if math.dist((x, y), D['at'][j]) < reach)[:4]
            r = rnd(i, 'skin')
            best = None
            for _ in range(14):
                c = draw(r, walls), draw(r, roofs)
                bad = sum((c[0] == done[j][0]) + (c[1] == done[j][1]) for _, j in near)
                if best is None or bad < best[0]:
                    best = bad, c
                if not bad:
                    break
            done[i] = best[1]
        _skins[key] = done
    return _skins[key][rec['id']]


def leader(rec, kind, reach):
    """One id for a whole facility (rows of storage rooms, a nursery): they were bought together and look alike."""
    D = farm.district(rec)
    todo, seen = [rec['id']], {rec['id']}
    while todo:
        p = D['at'][todo.pop()]
        for j, k in D['all'].items():
            if k == kind and j not in seen and math.dist(p, D['at'][j]) < reach:
                seen.add(j)
                todo.append(j)
    return min(seen)


# ---------------------------------------------------------------- masses
def norm_ring(poly):
    import compile as C
    return C.ccw(poly)


def rectangle(rec):
    r = Polygon(rec['ring']).minimum_rotated_rectangle
    return norm_ring(r)


def long_axis(ring):
    a, b = max(zip(ring, ring[1:] + ring[:1]), key=lambda e: math.dist(*e))
    L = math.dist(a, b)
    return (b[0] - a[0]) / L, (b[1] - a[1]) / L


def heights(rec):
    D = farm.data()
    h, f = D['H'].get(rec['id'], {}), D['F'].get(rec['id']) or {}
    ridge = f.get('ridge') or h.get('ridge') or rec.get('height')
    return f.get('eave') or h.get('eave'), ridge, f


def masses(rec, kind, default):
    """Measured roof parts as blocks: ring, eave, ridge, roof kind, axis. One rectangle for a plain building."""
    eave, ridge, f = heights(rec)
    ring = rectangle(rec) if farm.shape(rec)['fill'] >= .95 else norm_ring(Polygon(rec['ring']).buffer(0))
    P = [p for p in f.get('parts') or [] if p['area'] >= 14]
    whole = Polygon(ring)
    two = sorted(P, key=lambda p: -p['area'])[:2]
    halves = len(two) == 2 and len(ring) == 4 and any(p['kind'] == 'shed' for p in two) and abs(two[0]['ridge'] - two[1]['ridge']) < 1
    if halves:                                              # two single slopes leaning together: one gable, fitted in halves
        P, f = [], dict(f, kind='gable', axis=None)
        eave, ridge = sum(p['eave'] for p in two) / 2, max(p['ridge'] for p in two)
    split = len(P) > 1 and (max(p['eave'] for p in P) - min(p['eave'] for p in P) > .7
                            or max(p['ridge'] for p in P) - min(p['ridge'] for p in P) > 1 or whole.area < .9 * _box(whole))
    out = []
    if split:
        left = whole
        for p in sorted(P, key=lambda p: -p['area']):
            got = _parts(Polygon(p['ring']).buffer(.35, join_style=2).intersection(left), 12)
            for q in got:
                q = q.simplify(.25)
                box = norm_ring(q.minimum_rotated_rectangle) if q.area > .93 * _box(q) else norm_ring(q)
                out.append(dict(ring=box, eave=p['eave'], ridge=p['ridge'], kind=p['kind'], axis=p.get('axis')))
            left = left.difference(unary_union(got).buffer(.3, join_style=2)) if got else left
        low = min(m['eave'] for m in out) if out else 3
        for q in _parts(left, 14):
            out.append(dict(ring=norm_ring(q.simplify(.25)), eave=max(2.3, low - .35), ridge=max(2.3, low - .35) + 1.1, kind='gable', axis=None))
    if not out:
        k = f.get('kind') or ('gable' if (ridge or 9) - (eave or 0) > 1.2 else 'flat')
        out = [dict(ring=ring, eave=eave or default[0], ridge=ridge or default[1], kind=k, axis=f.get('axis') if len(ring) > 4 else None)]
    used = []
    for m in out:
        W = min(_sides(m['ring']))
        m['eave'] = max(2.1, min(m['eave'], m['ridge'] - (.08 * W if m['kind'] != 'flat' else 0)))
        if m['kind'] in ('hip', 'saltbox', None) or m['kind'] == 'gambrel' and W < 7:
            m['kind'] = 'gable'
        while any(abs(m['eave'] - e) < .06 and Polygon(m['ring']).buffer(.8).intersects(q) for q, e in used):
            m['eave'] -= .07                                 # two overhangs in one plane would flicker
        used.append((Polygon(m['ring']), m['eave']))
        m['pitch'] = math.degrees(math.atan(max(.02, m['ridge'] - m['eave']) / (W if m['kind'] == 'shed' else W / 2)))
        m['roof'] = dict(kind=m['kind'], axis=m['axis'])
    return out


def _parts(g, least):
    return [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area >= least]


def _box(poly):
    return poly.minimum_rotated_rectangle.area


def _sides(ring):
    c = list(Polygon(ring).minimum_rotated_rectangle.exterior.coords)
    return math.dist(c[0], c[1]), math.dist(c[1], c[2])


# ---------------------------------------------------------------- one building under construction
class Job:
    def __init__(s, rec, kind):
        import compile as C
        import stairs
        s.C, s.rec, s.id, s.kind = C, rec, rec['id'], kind
        s.b = C.Building(rec, random.Random(zlib.crc32(rec['id'].encode())))
        s.site = stairs.Site(s.b, Polygon(rec['ring']).buffer(0))
        s.g = s.site.g
        s.front_n = s.b.front_n

    def rnd(s, purpose):
        return rnd(s.id, purpose)

    def segs(s, M):
        out = []
        for q in s.C.wall_segments(M):
            if q['L'] < .25:
                continue
            m = M[q['mass']]
            if q['under'] is not None and m['eave'] - q['under'] < .3:
                q['skip'] = True                             # its wall is inside the neighbour; only a gable can show
            q['end'] = m['kind'] != 'flat' and s.C.gable_end(m, q)
            q['m'] = m
            d = (q['p1'] - q['p0']) / q['L']
            q['d'] = d
            out.append(q)
        for k, q in enumerate(out):
            q['no'] = k
        return out

    def ground(s, q, u0, u1, off=.25):
        """Highest ground in front of a stretch of wall."""
        k = max(2, int((u1 - u0) / 1.2) + 1)
        return max(s.g(*(q['p0'] + q['d'] * (u0 + (u1 - u0) * i / (k - 1)) + q['n'] * off)) for i in range(k))

    def fit(s, q, c, wd, h, least=1.9):
        """Sill and height of a door in this wall, or None where the ground stands too high against it."""
        g = max(s.ground(q, max(0, c - wd / 2), min(q['L'], c + wd / 2)), .02) + .04
        h = min(h, q['m']['eave'] - .25 - g)
        return (g, h) if h >= least else None

    def put(s, m, q, w):
        m.add(w, at=(float(q['p0'][0]), float(q['p0'][1]), 0.), yaw=math.atan2(q['d'][1], q['d'][0]))


def quad(w, x0, x1, z0, z1, y, slot, col):
    w.poly([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], slot, col)


def shell(J, m, M, S, wall, fin, found, z0, lod, over=.3, trim='#5c544a', omit=()):
    """Walls, foundation and roofs of all blocks. wall: (slot, colour) or a function of the segment. -> the roofs"""
    for q in S:
        if q.get('skip') or q['no'] in omit:
            continue
        slot, col = wall(q) if callable(wall) else wall
        a, c, e = q['p0'], q['p1'], q['m']['eave']
        lo = z0 if q['under'] is None else q['under'] - .12
        m.poly([(*a, lo), (*c, lo), (*c, e), (*a, e)], slot, col)
        if q['under'] is None:
            # Sink the downhill footing below the lowest ground along the wall.
            steps = max(1, math.ceil(q['L'] / .75))
            ground = min(J.g(*(a + (c - a) * (i / steps))) for i in range(steps + 1))
            bottom = min(-1.5, ground - .12)
            m.poly([(*a, bottom), (*c, bottom), (*c, z0), (*a, z0)], *found)
            J.C.bank(m, J.g, q, z0, e - .05, found, lod)
    out = []
    for k, M_ in enumerate(M):
        slot, col = wall(dict(m=M_, end=True, no=-1)) if callable(wall) else wall
        kw = dict(axis=M_['axis']) if M_.get('axis') is not None and M_['kind'] in ('gable', 'gambrel', 'shed') else {}
        if M_['kind'] == 'flat':
            kw = dict(parapet=.12)
        if M_['kind'] == 'shed':
            kw = dict(back=M_['back']) if M_.get('back') is not None else kw
        out.append(roof(m, M_['ring'], M_['kind'], M_['eave'], M_['pitch'], over if M_['kind'] != 'flat' else 0., fin[0], fin[1], slot, col,
                        lod=lod, trim=trim, max_rise=14, **kw))
    J.C.seams(m, out, fin, lod)
    return out


def top_at(R, q, u, off=-.08):
    p = q['p0'] + q['d'] * u + q['n'] * off
    return R[q['mass']]['z_at'](*p) if R[q['mass']].get('z_at') else None


# ---------------------------------------------------------------- doors
def leaf(w, x0, x1, z0, z1, slot, col, frame, brace, y=-.012, t=.05):
    """A plank door leaf standing on the wall: panel, frame boards, one brace (1 rising, -1 falling, 0 none, 2 cross)."""
    w.box(x0, x1, y - t, y, z0, z1, slot, col, skip='b')
    f, o = .13, y - t - .012
    for a, b in ((z0 + .03, z0 + .03 + f), (z1 - .03 - f, z1 - .03)):
        quad(w, x0 + .02, x1 - .02, a, b, o, 'wood', frame)
    a, b = z0 + .03 + f, z1 - .03 - f
    dirs = (1, -1) if brace == 2 else (brace,) if brace else ()
    for k, s in enumerate(dirs):
        l, r = (x0 + .04, x1 - .04) if s > 0 else (x1 - .04, x0 + .04)
        yy = o - .006 * k
        pts = [(l, yy, a), (l + s * .17, yy, a), (r, yy, b), (r - s * .17, yy, b)]
        w.poly(pts if s > 0 else pts[::-1], 'wood', frame)


def swing_doors(J, m, q, c, wd, h, slot, col, frame, brace, lod, ajar=None):
    """A pair of hinged doors, the way into a tobacco shed. ajar: angle by which one leaf stands open."""
    at = J.fit(q, c, wd, h)
    if not at:
        return 0.
    g, h = at
    w = Mesh()
    x0, x1 = c - wd / 2, c + wd / 2
    if lod:
        quad(w, x0, x1, g, g + h, -.03, 'wood', mix(col, GAP, .12 if not ajar else .5))
        J.put(m, q, w)
        return g + h
    quad(w, x0 - .02, x1 + .02, g, g + h, -.006, 'wood', GAP)
    for k, (a, b) in enumerate(((x0, c - .02), (c + .02, x1))):
        if ajar and k == ajar[0]:
            v = Mesh()
            l = b - a
            v.box(0, l, -.05, 0, g, g + h, slot, col)
            hinge, yaw = (a, -ajar[1]) if k == 0 else (b, math.pi + ajar[1])
            if k == 0:
                w.add(v, at=(hinge, -.03, 0), yaw=yaw)
            else:
                v = Mesh()
                v.box(-l, 0, -.05, 0, g, g + h, slot, col)
                w.add(v, at=(hinge, -.03, 0), yaw=ajar[1])
            continue
        leaf(w, a, b, g, g + h, slot, col, frame, brace * (1 if k == 0 else -1) if brace != 2 else 2)
        for z in (g + .32, g + h - .42):                     # strap hinges
            quad(w, *((a, a + .5) if k == 0 else (b - .5, b)), z, z + .06, -.086, 'metal', IRON)
    quad(w, x0 - .12, x1 + .12, g + h, g + h + .15, -.03, 'wood', frame)
    J.put(m, q, w)
    return g + h


def slide_door(J, m, q, c, wd, h, slot, col, frame, brace, lod, open_=0.):
    """A sliding door on its rail; open_: the share of the opening it leaves dark."""
    at = J.fit(q, c, wd, h)
    if not at:
        return 0.
    g, h = at
    w = Mesh()
    x0, x1 = c - wd / 2, c + wd / 2
    room = min(wd * open_, q['L'] - .2 - x1) if open_ else 0
    if lod:
        if room > .4:
            quad(w, x0, x0 + room, g, g + h, -.02, 'wood', GAP)
        quad(w, x0 + max(room, 0), x1 + max(room, 0), g, g + h, -.07, slot, col)
        J.put(m, q, w)
        return g + h
    if room > .4:
        quad(w, x0, x1, g, g + h, -.008, 'wood', GAP)
    leaf(w, x0 + max(room, 0), x1 + max(room, 0), g, g + h, slot, col, frame, brace, y=-.05)
    w.box(x0 - .1, min(q['L'] - .06, x1 + wd * .8), -.16, -.02, g + h + .02, g + h + .13, 'metal', IRON, skip='b')
    J.put(m, q, w)
    return g + h


def roll_door(J, w, q, c, wd, h, col, lod, frame='#e4e2da'):
    """A roll-up door: slats, side tracks and a drum box over it."""
    at = J.fit(q, c, wd, h)
    if not at:
        return 0.
    g, h = at
    x0, x1 = c - wd / 2, c + wd / 2
    quad(w, x0, x1, g, g + h, -.02, 'metal_panel', col)
    if not lod:
        quad(w, x0 - .1, x1 + .1, g + h, g + h + .16, -.035, 'paint', frame)
        for a in (x0 - .1, x1):
            quad(w, a, a + .1, g, g + h, -.035, 'paint', frame)
        k = max(2, int(h / .55))
        for i in range(1, k):                                # the shadow under every fourth slat
            z = g + h * i / k
            quad(w, x0, x1, z, z + .025, -.028, 'paint', mix(col, '#000000', .3))
    return g + h


def man_door(J, w, q, c, col, lod):
    if not J.fit(q, c, 1., 2.1, 2.09):
        return
    g = J.fit(q, c, 1., 2.1)[0]
    quad(w, c - .47, c + .47, g, g + 2.08, -.022, 'paint', col)
    if not lod:
        for a, b, z0, z1 in ((c - .56, c - .47, g, g + 2.17), (c + .47, c + .56, g, g + 2.17), (c - .47, c + .47, g + 2.08, g + 2.17)):
            quad(w, a, b, z0, z1, -.036, 'paint', '#dedbd2')
        w.box(c + .33, c + .4, -.07, -.022, g + 1.0, g + 1.06, 'metal', IRON, skip='b')


# ---------------------------------------------------------------- roofs
def slopes(M):
    """The two slopes of a plain gable: (point at the ridge end, direction along the ridge, outward run, length, run)."""
    ring = [np.array(p, float) for p in M['ring']]
    if len(ring) != 4 or M['kind'] != 'gable':
        return []
    ax = np.array(long_axis(M['ring']))
    c = sum(ring) / 4
    L, W = max(_sides(M['ring'])), min(_sides(M['ring']))
    n = np.array([-ax[1], ax[0]])
    return [(c - ax * L / 2, ax, n * s, L, W / 2) for s in (1, -1)]


def sheets(J, m, M, R, fin, share):
    """Single roofing sheets that were renewed or have rusted, lying 14 mm over the roof. Near shell only."""
    r = J.rnd('sheets')
    metal = fin[0] == 'roof_seam'
    tones = ['#8a5a43', '#7b5140', '#9b7a62', '#b7bab8'] if metal else ['#3f3e3d', '#6f675e', '#55524f']
    z = R[0].get('z_at')
    for o, ax, n, L, run in slopes(M):
        step = .9
        for i in range(int(L / step)):
            if r.random() > share:
                continue
            u = i * step
            a, b = r.choice([(.12, .5), (.5, .96), (.12, .96), (.3, .7)])
            col = mix(fin[1], r.choice(tones), r.uniform(.2, .55))
            pts = [o + ax * u + n * run * a, o + ax * u + n * run * b, o + ax * (u + step) + n * run * b, o + ax * (u + step) + n * run * a]
            P = [z(*p) for p in pts]
            if None in P:
                continue
            Q = [(float(p[0]), float(p[1]), h + .016) for p, h in zip(pts, P)]
            nx = np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[2], Q[0]))
            m.poly(Q if nx[2] > 0 else Q[::-1], fin[0], col)


def ridge_cap(J, m, M, R, fin, lod, wide=.55, high=.3):
    """The raised ventilator along the ridge of many tobacco sheds and cow barns."""
    if not slopes(M):
        return
    o, ax, n, L, run = slopes(M)[0]
    c = o
    top = R[0]['z_at'](*(o + ax * L / 2))
    if top is None:
        return
    t = math.tan(math.radians(M['pitch']))
    v = Mesh()
    x0, x1 = 1.2, L - 1.2
    e = top - t * wide + high                                # its own small eave
    for s in (1, -1):
        P = [(x0, 0, top + high + .02), (x0, -s * wide * 1.25, e - .1), (x1, -s * wide * 1.25, e - .1), (x1, 0, top + high + .02)]
        v.poly(P if s > 0 else P[::-1], fin[0], fin[1])
        if not lod:
            Q = [(x0, -s * wide, top - t * wide - .02), (x1, -s * wide, top - t * wide - .02), (x1, -s * wide, e), (x0, -s * wide, e)]
            v.poly(Q if s > 0 else Q[::-1], 'wood', GAP)
    for x, d in ((x0, -1), (x1, 1)):
        P = [(x, -wide, top - t * wide), (x, wide, top - t * wide), (x, wide, e), (x, 0, top + high), (x, -wide, e)]
        v.poly(P if d > 0 else P[::-1], 'wood', '#5c544a')
    m.add(v, at=(float(c[0]), float(c[1]), 0), yaw=math.atan2(ax[1], ax[0]))


# ---------------------------------------------------------------- a lean-to
def lean_place(J, S, chance, purpose='lean'):
    """Where a small lean-to fits: on a long wall away from the street, clear of walks, roads and other buildings."""
    if J.rec['town'] == 'amherst':
        return None  # retain only the surveyed structure and its eaves
    r = J.rnd(purpose)
    if r.random() > chance:
        return None
    side = [q for q in S if not q['end'] and q['under'] is None and not q.get('skip') and q['L'] > 14 and q['m']['eave'] > 3.6
            and float(q['n'] @ J.front_n) < .3]
    if not side:
        return None
    q = max(side, key=lambda q: q['L'])
    d, l = r.uniform(2.6, 3.8), BAY * r.choice([1, 2, 2, 3])
    l = min(l, q['L'] - 3)
    u = r.choice([.6, q['L'] - l - .6, (q['L'] - l) * r.uniform(.2, .8)])
    ring = [q['p0'] + q['d'] * a + q['n'] * o for a, o in ((u, .1), (u + l, .1), (u + l, d + .5), (u, d + .5))]
    if not J.site.clear([[tuple(p) for p in ring]], 1.) or farm.near_other(J.rec, ring, .8):
        return None
    gs = [J.g(*p) for p in ring]
    if max(gs) - min(gs) > .7:
        return None
    return dict(q=q, u0=u, u1=u + l, d=d, open=r.random() < .55, h=min(q['m']['eave'] - .5, r.uniform(3., 3.7)))


def lean_build(J, m, T, slot, col, fin, lod):
    q, d, l = T['q'], T['d'], T['u1'] - T['u0']
    w = Mesh()
    hi, lo = T['h'], T['h'] - d * .24
    e, y, o = .06, -d, .22
    P = [(-o, -.02, hi + e), (-o, y - o, lo - o * .24 + e), (l + o, y - o, lo - o * .24 + e), (l + o, -.02, hi + e)]
    w.poly(P, *fin)
    if not lod:
        w.poly([(x, yy, z - .06) for x, yy, z in P[::-1]], 'wood', '#4b443c')
        quad(w, -o, l + o, lo - o * .24 - .06, lo - o * .24 + e, y - o - .001, 'wood', '#5c544a')
    for x, s in ((0, -1), (l, 1)):
        Q = [(x, -.01, -.6), (x, y, -.6), (x, y, lo), (x, -.01, hi)]
        w.poly(Q if s < 0 else Q[::-1], slot, col)
        if T['open'] and not lod:
            i = x - s * .05
            Q = [(i, -.01, -.6), (i, y, -.6), (i, y, lo - .02), (i, -.01, hi - .02)]
            w.poly(Q[::-1] if s < 0 else Q, slot, mix(col, GAP, .55))
    if T['open']:
        quad(w, .06, l - .06, -.6, hi - .05, -.03, 'wood', GAP)
        if not lod:
            n = max(1, round(l / BAY))
            for i in range(n + 1):
                x = min(l - .195, max(.015, i * l / n))
                w.box(x, x + .18, y + .01, y + .19, -.6, lo - .02, 'wood', '#6f6459', skip='du')
            w.box(.0, l, y + .012, y + .16, lo - .3, lo - .03, 'wood', '#6f6459', skip='lru')
    else:
        quad(w, 0, l, -.6, lo, y, slot, col)
    v = Mesh()
    v.add(w, at=(T['u0'], 0, 0))
    J.put(m, q, v)


# ---------------------------------------------------------------- tobacco sheds
def tobacco(J):
    rec, r = J.rec, J.rnd('shed')
    (wood, fin) = skin(rec, 'tobacco', SHED_WALL, SHED_ROOF)
    M = masses(rec, 'tobacco', (5.2, 8.2))
    S = J.segs(M)
    old = wood not in ('#5d6656', '#c9c4b8') and r.random() < .75
    system = draw(r, [('top', 55), ('side', 33), ('flat', 9)])           # which way the boards are hinged
    every = r.choice([2, 2, 3])
    state = draw(r, [('open', 50), ('some', 38), ('shut', 12)])
    share = dict(open=.95, some=.55, shut=.1)[state]
    tilt = r.uniform(.2, .42)
    pairs = 2 if r.random() < .5 and min(_sides(M[0]['ring'])) > 8.6 else 1
    door_col = wood if r.random() < .6 else mix(wood, r.choice(['#6a3a33', '#5f564d', '#a59b8b']), .6)
    frame, brace = mix(wood, '#cfc6b6', .3 if old else .5) if r.random() < .5 else mix(wood, GAP, .25), r.choice([1, -1, 2, 1])
    ajar = (r.choice([0, 1]), math.radians(r.uniform(75, 150))) if r.random() < .22 else None
    if rec['town'] == 'amherst':
        ajar = None  # keep the exterior's collision boundary legible
    lean = lean_place(J, S, .13)
    found = ('wood', '#4a443d')                                          # boards end over concrete piers: a dark gap
    z0 = .16
    cap = r.random() < .3
    fins = r.random() * .1 if old else r.random() * .02
    horizontal = system == 'flat'
    slot = 'clapboard' if horizontal else 'board_batten'
    seed = r.getrandbits(30)

    def build(m, lod):
        R = shell(J, m, M, S, (slot, wood), fin, found, z0, lod, over=.22, trim='#5c544a')
        for q in S:
            if q.get('skip') or q['under'] is not None:
                continue
            rr = random.Random(seed + q['no'])
            e, L = q['m']['eave'], q['L']
            w = Mesh()
            if q['end']:
                if L >= 6:
                    h = min(3.9, e - .55)
                    n = pairs if L > 8.6 else 1
                    wd = min(3.2, (L - 1.6) / n - .5)
                    for k in range(n):
                        c = L / 2 if n == 1 else L / 2 + (k - .5) * (wd + .7)
                        swing_doors(J, m, q, c, wd, h, slot, door_col, frame, brace, lod, ajar if k == 0 and q is ends[0] else None)
                    z = top_at(R, q, L / 2)
                    if z and z - e > 1.9 and not lod:        # a vent high in the gable, and the girt across it
                        quad(w, L / 2 - .5, L / 2 + .5, e + .55, e + 1.35, -.008, 'wood', GAP)
                        for i in range(4):
                            quad(w, L / 2 - .5, L / 2 + .5, e + .6 + i * .19, e + .72 + i * .19, -.03, 'wood', frame)
                        quad(w, .1, L - .1, e - .06, e + .1, -.02, 'wood', mix(wood, GAP, .3))
            elif L >= 3:
                nb = max(1, round(L / BAY))
                bay = L / nb
                opened = [rr.random() < share for _ in range(nb)]
                zs = []
                for i in range(nb):
                    u0, u1 = i * bay + .12, (i + 1) * bay - .12
                    if lean and lean['q'] is q and u1 > lean['u0'] - .3 and u0 < lean['u1'] + .3:
                        opened[i] = False
                    g = J.ground(q, max(0, u0), min(L, u1))
                    zs.append((u0, u1, max(z0, g) + .32, e - .32))
                if lod:
                    i = 0
                    while i < nb:                             # neighbouring open bays are one darker field
                        j = i
                        while j < nb and opened[j] == opened[i]:
                            j += 1
                        if opened[i]:
                            quad(w, zs[i][0], zs[j - 1][1], max(z[2] for z in zs[i:j]), zs[i][3], -.03, slot,
                                 mix(wood, GAP, dict(top=.27, side=.42, flat=.2)[system]))
                        i = j
                else:
                    for (u0, u1, a, b), o in zip(zs, opened):
                        if b - a < 1.2:
                            continue
                        vents(w, rr, system, every, tilt, o, u0, u1, a, b, wood, old)
                    for i in range(nb + 1):                   # the piers
                        x = min(L - .3, max(0, i * bay - .15))
                        quad(w, x, x + .3, -1.2, z0 - .01, -.02, 'concrete', CONC)
            J.put(m, q, w)
        if cap:
            ridge_cap(J, m, M[0], R, fin, lod)
        if not lod and len(M) == 1:
            sheets(J, m, M[0], R, fin, fins)
        if lean:
            lean_build(J, m, lean, 'board_batten', mix(wood, '#8a7f71', .3), fin if r_lean else ('roof_seam', '#8f9392'), lod)
        return m
    ends = sorted((q for q in S if q['end'] and q['under'] is None), key=lambda q: -float(q['n'] @ J.front_n)) or [None]
    r_lean = J.rnd('leanroof').random() < .5
    return build


def vents(w, r, system, every, tilt, open_, u0, u1, a, b, wood, old):
    """One bay of hinged boards: a dark slot and the board standing off it; when shut only the cleats show."""
    dark = mix(wood, '#000000', .28)
    if system == 'flat':
        k = int((b - a) / .56)
        for i in range(k):
            z = a + (i + .5) * (b - a) / k
            if open_:
                quad(w, u0, u1, z - .13, z + .13, -.008, 'wood', GAP)
                o = tilt * .5 * r.uniform(.8, 1.1)
                w.poly([(u0, -.02 - o, z - .1), (u1, -.02 - o, z - .1), (u1, -.02, z + .14), (u0, -.02, z + .14)], 'wood', mix(wood, '#a59b8b', r.random() * .25))
        return
    step = .27 * every
    k = int((u1 - u0) / step)
    off = ((u1 - u0) - k * step) / 2
    o = tilt * r.uniform(.85, 1.15)                          # one cleat moves the whole bay
    for i in range(k):
        x = u0 + off + i * step + .02
        if not open_:
            if old and r.random() < .06:                     # a board gone
                quad(w, x, x + .24, a, b, -.008, 'wood', GAP)
            continue
        if old and r.random() < .05:
            quad(w, x, x + .25, a, b, -.008, 'wood', GAP)
            continue
        quad(w, x, x + .25, a, b, -.008, 'wood', GAP)
        c = mix(wood, r.choice(['#b0a594', '#4f473f', wood]), r.random() * .35)
        if system == 'top':
            t = o * r.uniform(.9, 1.08)
            w.poly([(x, -.03 - t, a + .03), (x + .25, -.03 - t, a + .03), (x + .25, -.03, b), (x, -.03, b)], 'wood', c)
        else:
            th = math.radians(r.uniform(28, 62) if open_ else 0)
            X, Y = x + .24 * math.cos(th), -.02 - .24 * math.sin(th)
            P = [(x, -.02, a), (X, Y, a), (X, Y, b), (x, -.02, b)]
            w.poly(P, 'wood', c)
            w.poly(P[::-1], 'wood', dark)
    if system == 'top':
        z = a + (b - a) * .3
        y = -.03 - o * (1 - (z - a) / (b - a)) - .05 if open_ else -.03
        quad(w, u0 + .05, u1 - .05, z, z + .11, y, 'wood', dark)


# ---------------------------------------------------------------- barns, sheds, halls
def timbered(M):
    """Steep roofs and gambrels are timber barns; low pitches are post-frame or steel."""
    big = max(M, key=lambda m: Polygon(m['ring']).area)
    return big['kind'] == 'gambrel' or big['pitch'] >= 26


def barn(J):
    rec, r = J.rec, J.rnd('barn')
    M = masses(rec, 'barn', (3.6, 7.))
    if all(m['kind'] == 'flat' for m in M) or not timbered(M):
        return hall(J)
    S = J.segs(M)
    wood, fin = skin(rec, 'barn', BARN_WALL, SHED_ROOF)
    white = wood in ('#d6d2c6', '#c8c2b2')
    frame = '#dcd8cc' if not white else r.choice(['#5e302a', '#5d6656', '#8f8a7e'])
    slot = 'clapboard' if white and r.random() < .5 else 'board_batten'
    base = round(r.uniform(.45, .9), 2)
    found = ('stone', STONE) if r.random() < .75 else ('concrete', CONC)
    col, brace = r.choice([wood, mix(wood, frame, .85), mix(wood, '#4a443d', .5)]), r.choice([1, 2, 2, -1])
    lean = lean_place(J, S, .22)
    seed = r.getrandbits(30)
    cap = r.random() < .25

    def build(m, lod):
        R = shell(J, m, M, S, (slot, wood), fin, found, base, lod, over=.35, trim=frame if white or wood in dict(RED) else '#5c544a')
        for q in S:
            if q.get('skip') or q['under'] is not None or q['L'] < 3.4:
                continue
            rr = random.Random(seed + q['no'])
            e, L = q['m']['eave'], q['L']
            w = Mesh()
            if q['end']:
                h = min(3.5, e - .35)
                wd = min(3.6, L - 1.4)
                c = L * rr.choice([.5, .5, .36, .64]) if L > 8 else L / 2
                t = slide_door(J, m, q, c, wd, h, slot, col, frame, brace, lod, rr.choice([0, 0, 0, .4]))
                z = top_at(R, q, L / 2)
                if z and z - max(e, t) > 2.5:                 # the hay door, and the beam its tackle hung from
                    a = max(e, t) + .45
                    if lod:
                        quad(w, L / 2 - .7, L / 2 + .7, a, a + 1.6, -.03, slot, mix(col, GAP, .2))
                    else:
                        leaf(w, L / 2 - .72, L / 2 - .01, a, a + 1.65, slot, col, frame, brace if brace != 2 else 1)
                        leaf(w, L / 2 + .01, L / 2 + .72, a, a + 1.65, slot, col, frame, -1)
                        if z - a - 1.65 > .55:
                            w.box(L / 2 - .09, L / 2 + .09, -1.0, 0, z - .42, z - .24, 'wood', '#5c544a', skip='b')
            else:
                n = int(L // 16)
                spans = []
                for k in range(n):
                    if rr.random() < .7 and not (lean and lean['q'] is q):
                        c = L * (k + .5) / n
                        slide_door(J, m, q, c, 3., min(3., e - .4), slot, col, frame, brace, lod, rr.choice([0, 0, .5]))
                        spans.append((c - 2, c + 4.6))
                if not lod:                                   # plank hatches low in the wall, for air and dung
                    for k in range(int(L // 4)):
                        c = (k + .5) * L / int(L // 4)
                        a = max(base, J.ground(q, c - .5, c + .5)) + .5
                        if a + 1 < e - .2 and all(c + .6 < s or c - .6 > t for s, t in spans) and rr.random() < .55 \
                                and not (lean and lean['q'] is q and lean['u0'] - .8 < c < lean['u1'] + .8):
                            leaf(w, c - .42, c + .42, a, a + .85, slot, mix(wood, GAP, .18), frame, 0, t=.03)
            if not lod:
                for x in (0, L - .15):
                    quad(w, x, x + .15, base, e - .12, -.018, 'wood', frame if white or wood in dict(RED) else mix(wood, GAP, .2))
            J.put(m, q, w)
        if cap and len(M) == 1:
            ridge_cap(J, m, M[0], R, fin, lod)
        if not lod and len(M) == 1:
            sheets(J, m, M[0], R, fin, .03)
        if lean:
            lean_build(J, m, lean, 'board_batten', wood, fin, lod)
        return m
    return build


def shed(J):
    """An equipment shed: one long side stands open between its posts, the yard side as far as the records tell."""
    rec, r = J.rec, J.rnd('eshed')
    M = masses(rec, 'shed', (3.4, 4.8))
    S = J.segs(M)
    wall, fin = skin(rec, 'shed', METAL + [(c, w * .5) for c, w in WOOD + RED], METAL_ROOF)
    slot = 'board_batten' if wall in dict(WOOD + RED) else 'metal_panel'
    side = [q for q in S if q['under'] is None and not q.get('skip') and q['L'] >= 9 and (not q['end'] or M[0]['kind'] == 'flat')]
    if not side or r.random() < .2:
        return hall(J)
    longest = max(q['L'] for q in side)
    side = [q for q in side if q['L'] > .8 * longest]
    yard = farm.towards_others(rec)
    face = max(side, key=lambda q: float(q['n'] @ yard))
    nb = max(2, round(face['L'] / r.uniform(3.9, 4.9)))
    closed = {k for k in range(nb) if r.random() < .16}
    if len(closed) > nb // 2:
        closed = set()
    inner, post = mix(wall, GAP, .45), '#6f6459'

    def build(m, lod):
        z0 = .12
        shell(J, m, M, S, (slot, wall), fin, ('concrete', CONC), z0, lod, over=.35, trim=mix(wall, '#ffffff', .25), omit=(face['no'],))
        L, e = face['L'], face['m']['eave']
        w = Mesh()
        head = e - .42
        quad(w, 0, L, head, e, 0, slot, wall)
        bay = L / nb
        if lod:
            quad(w, 0, L, -.6, head, 0, 'wood', mix(GAP, wall, .12))
            for k in closed:
                quad(w, k * bay, (k + 1) * bay, 0, head, -.03, slot, mix(wall, GAP, .1))
            J.put(m, face, w)
            return m
        depth = min(_sides(face['m']['ring'])) - .24
        # the room behind: back, two sides, ceiling, facing in
        w.poly([(.1, depth, -.6), (L - .1, depth, -.6), (L - .1, depth, e - .05), (.1, depth, e - .05)], slot, inner)
        w.poly([(.12, 0, -.6), (.12, depth, -.6), (.12, depth, e - .05), (.12, 0, e - .05)], slot, inner)
        w.poly([(L - .12, depth, -.6), (L - .12, 0, -.6), (L - .12, 0, e - .05), (L - .12, depth, e - .05)], slot, inner)
        w.poly([(.1, depth, e - .06), (L - .1, depth, e - .06), (L - .1, 0, e - .06), (.1, 0, e - .06)], 'wood', mix(GAP, '#6f6459', .3))
        w.poly([(0, .02, head), (0, .02, e - .06), (L, .02, e - .06), (L, .02, head)], 'wood', inner)
        w.poly([(0, 0, head), (0, .02, head), (L, .02, head), (L, 0, head)], 'wood', inner)
        for k in range(nb + 1):
            x = min(L - .235, max(.015, k * bay - .11))
            w.box(x, x + .22, -.012, .2, -.6, head - .002, 'wood', post, skip='du')
            if 0 < k < nb:                                    # knee braces
                for s in (1, -1):
                    c = x + .11
                    P = [(c + s * .08, .06, head - .95), (c + s * .2, .06, head - .95), (c + s * .95, .06, head - .01), (c + s * .8, .06, head - .01)]
                    w.poly(P if s > 0 else P[::-1], 'wood', post)
        for k in closed:
            g = max(J.ground(face, k * bay + .2, (k + 1) * bay - .2), 0) + .04
            quad(w, k * bay + .1, (k + 1) * bay - .1, g, head, -.03, slot, mix(wall, '#ffffff', .08))
            w.poly([((k + 1) * bay - .1, .0, g), (k * bay + .1, .0, g), (k * bay + .1, .0, head), ((k + 1) * bay - .1, .0, head)], slot, inner)
            w.box(k * bay, (k + 1) * bay + .4 if k < nb - 1 else L, -.13, -.036, head + .01, head + .1, 'metal', IRON, skip='b')
        J.put(m, face, w)
        return m
    return build


def hall(J):
    """Steel or post-frame: ribbed metal, a darker band at the foot, roll-up doors; a cow barn has open sides with a curtain."""
    rec, r = J.rec, J.rnd('hall')
    M = masses(rec, 'hall', (4.4, 7.))
    S = J.segs(M)
    wall, fin = skin(rec, J.kind, METAL, METAL_ROOF)
    farmland = any(w in (rec.get('use') or '').lower() for w in farm.FARM)
    low = max(M, key=lambda m: Polygon(m['ring']).area)['eave'] < 4.4
    cows = farmland and low and r.random() < .6
    band = mix(wall, r.choice(['#5b3a33', '#4b5a50', '#4c5157']), .8)
    banded = r.random() < .5 and not cows
    light = r.random() < .45
    door = r.choice(['#e2e0d8', '#e2e0d8', mix(wall, '#000000', .25), '#74382f', '#5f7566'])
    cap = cows or r.random() < .3
    seed = r.getrandbits(30)
    edge = mix(wall, '#ffffff', .35)
    curtain = r.choice(['#d9dad4', '#c9d2cf', '#e6e4db'])

    def build(m, lod):
        z0 = .2
        R = shell(J, m, M, S, ('metal_panel', wall), fin, ('concrete', CONC), z0, lod, over=.3, trim=edge)
        for q in S:
            if q.get('skip') or q['under'] is not None or q['L'] < 3:
                continue
            rr = random.Random(seed + q['no'])
            e, L = q['m']['eave'], q['L']
            w = Mesh()
            taken = []
            if q['end'] or L < 14:
                if L > 5:
                    h = min(4.1, e - .5)
                    n = 2 if L > 17 and rr.random() < .5 else 1
                    wd = min(4.2, L / n - 1.6)
                    for k in range(n):
                        c = L * (k + .5) / n
                        roll_door(J, w, q, c, wd, h, door, lod)
                        taken.append((c - wd / 2 - .2, c + wd / 2 + .2))
                    c = L - 1.1
                    if taken[-1][1] < c - .7:
                        man_door(J, w, q, c, mix(door, '#000000', .1), lod)
                        taken.append((c - .6, c + .6))
            elif cows and e < 4.6:
                a = max(1.1, J.ground(q, 0, L) + 1.)
                b = e - .3
                if b - a > .7:                                # the open side: dark, with the curtain rolled part way
                    t = b - (b - a) * rr.choice([.15, .3, .55, .9])
                    quad(w, .5, L - .5, a, t, -.012, 'wood', GAP)
                    quad(w, .5, L - .5, t, b, -.02, 'paint', curtain)
                    if not lod:
                        for k in range(1, int(L // 3.6) + 1):
                            x = L * k / (int(L // 3.6) + 1)
                            quad(w, x - .07, x + .07, a, b, -.03, 'wood', '#8f8676')
                        w.box(.4, L - .4, -.09, -.026, t - .06, t + .06, 'paint', mix(curtain, '#000000', .12), skip='b')
            else:
                n = int(L // 12)
                for k in range(n):
                    c = L * (k + .5) / n
                    if rr.random() < (.55 if float(q['n'] @ J.front_n) > -.3 else .25):
                        wd = rr.choice([3., 3.6, 3.6])
                        roll_door(J, w, q, c, wd, min(3.7, e - .6), door, lod)
                        taken.append((c - wd / 2 - .2, c + wd / 2 + .2))
                    elif rr.random() < .3:
                        man_door(J, w, q, c, mix(door, '#000000', .1), lod)
                        taken.append((c - .6, c + .6))
                if light and e > 3.9:                         # a strip of clear sheets under the eaves
                    quad(w, .4, L - .4, e - .36 - .5, e - .36, -.02, 'paint', '#d7ddd6')
            if banded:
                x = 0.
                for a, b in sorted(taken) + [(L, L)]:
                    if a - x > .1:
                        g = J.ground(q, x, a)
                        if g < z0 + .6:
                            quad(w, x, a, z0, z0 + .95, -.012, 'metal_panel', band)
                    x = max(x, b)
            if not lod:
                for x in (0, L - .12):
                    quad(w, x, x + .12, z0, e - .1, -.018, 'paint', edge)
            J.put(m, q, w)
        if cap and len(M) == 1:
            ridge_cap(J, m, M[0], R, fin, lod, .45, .22)
        return m
    return build


def storage(J):
    """Rented storage rooms: a door every three metres down both sides. One facility has one colour."""
    rec = J.rec
    r = rnd(leader(rec, 'storage', 130), 'storage')
    M = masses(rec, 'storage', (3.1, 3.3))
    S = J.segs(M)
    wall, door = r.choice(['#d9d5c9', '#c9c2b0', '#dcdbd6']), r.choice(ROLL[:4])
    edge = r.choice([door, '#e8e6df', '#6b7075'])
    fin = ('roof_seam', r.choice(['#b9bcba', '#a5a9a8']))
    for m_ in M:
        m_.update(kind='gable', roof=dict(kind='gable', axis=None), pitch=2.6 if len(m_['ring']) == 4 else 1.5) if len(m_['ring']) == 4 else None

    def build(m, lod):
        z0 = .1
        shell(J, m, M, S, ('metal_panel', wall), fin, ('concrete', CONC), z0, lod, over=.08, trim=edge)
        for q in S:
            if q.get('skip') or q['under'] is not None:
                continue
            e, L = q['m']['eave'], q['L']
            w = Mesh()
            if L > 14:
                n = int((L - .4) // 3.05)
                pad = (L - n * 3.05) / 2
                if lod:                                       # doors and piers as one field per three rooms
                    for i in range(0, n, 3):
                        k = min(3, n - i)
                        x = pad + i * 3.05
                        g = max(J.ground(q, x, x + k * 3.05), .02) + .03
                        if e - .3 - g < 1.2:
                            continue
                        quad(w, x + .2, x + k * 3.05 - .2, g, min(g + 2.15, e - .3), -.02, 'metal_panel', mix(door, wall, .1))
                else:
                    for i in range(n):
                        c = pad + (i + .5) * 3.05
                        g = max(J.ground(q, c - 1.3, c + 1.3), .02) + .03
                        h = min(2.15, e - .32 - g)
                        if h < 1.2:
                            continue
                        quad(w, c - 1.3, c + 1.3, g, g + h, -.02, 'metal_panel', door)
                        for t in (.34, .67):
                            quad(w, c - 1.3, c + 1.3, g + h * t, g + h * t + .03, -.028, 'paint', mix(door, '#000000', .3))
                        quad(w, c - .1, c + .1, g + .08, g + .2, -.034, 'metal', '#c9cac8')
            if not lod:
                quad(w, 0, L, e - .24, e - .03, -.02, 'paint', edge)
            J.put(m, q, w)
        return m
    return build


# ---------------------------------------------------------------- greenhouses
def film_tunnel(v, profile, x0, x1, z, tint, lod):
    """Amherst single spans. Opaque film suggests the crop shade and frame underneath."""
    radius, up = -profile[1][0], profile[1][1]
    arch = profile[1:-1]
    film = mix('#516862', tint, .22)
    ends = mix(film, '#3d4942', .50)
    hoop, frame, sill = '#3e504f', '#263537', '#443c32'
    shade = '#344640'

    # Wind outward along the crown. Use shared edges for film and strapping
    # so the dark bands stay on the surface even at grazing angles.
    def section(x, sag):
        return [(x, y, z(x) + h - sag * (1 - (y / radius) ** 2)) for y, h in arch]

    def strip(a, b, colour, smooth):
        for i in range(len(a) - 1):
            v.poly([a[i], b[i], b[i + 1], a[i + 1]], 'paint', colour, smooth)

    bays = max(2, round((x1 - x0) / 1.85))
    if lod:
        strip(section(x0, 0), section(x1, 0), mix(film, hoop, .07), True)
    else:
        pitch = (x1 - x0) / bays
        for i in range(bays + 1):
            x = x0 + pitch * i
            left, right = max(x0, x - .055), min(x1, x + .055)
            strip(section(left, 0), section(right, 0), hoop, True)
            if i < bays:
                mid = section(x + pitch / 2, .045)
                strip(section(right, 0), mid, film, True)
                strip(mid, section(x + pitch - .055, 0), film, True)

    # Roll-up sides over a dark mesh skirt, anchored by a timber base.
    for s in (-1, 1):
        def side(a, b, low, high, colour, offset=0.):
            y = s * (radius + offset)
            q = [(a, y, z(a) + low), (b, y, z(b) + low), (b, y, z(b) + high), (a, y, z(a) + high)]
            v.poly(q if s < 0 else q[::-1], 'paint', colour)

        side(x0, x1, -.5, up, shade)
        if not lod:
            side(x0, x1, -.5, .25, sill, .025)
            side(x0, x1, up - .19, up, film, .04)
            side(x0, x1, up - .25, up - .19, frame, .04)
            for i in range(bays + 1):
                x = x0 + (x1 - x0) * i / bays
                side(max(x0, x - .045), min(x1, x + .045), .25, up - .25, '#697472', .02)

    # Both gables have closed double doors, a screened louvre and a curved rim.
    for x, s in ((x0, -1), (x1, 1)):
        face = Mesh()

        def panel(a, b, low, high, offset, colour):
            quad(face, a, b, low, high, -offset, 'paint', colour)

        contour = [(-radius, -.5)] + arch + [(radius, -.5)]
        face.poly([(y, 0, h) for y, h in reversed(contour)], 'paint', ends)
        dw, h = min(1.25, radius * .32), 2.15
        panel(-dw, dw, 0, h, .024, '#354443')
        if not lod:
            panel(-radius, radius, -.5, .23, .012, sill)
            panel(-radius, radius, up - .13, up, .012, frame)
            for (a, ha), (b, hb) in zip(arch, arch[1:]):
                face.poly([(a * .974, -.026, ha - .10), (b * .974, -.026, hb - .10),
                           (b, -.026, hb), (a, -.026, ha)], 'paint', frame)
            for sign in (-1, 1):
                p = radius * .65
                roof = next(ha + (hb - ha) * (p - a) / (b - a)
                            for (a, ha), (b, hb) in zip(arch, arch[1:]) if a <= p <= b)
                for pos, top in ((dw, h + .15), (p, roof - .08), (radius - .06, up)):
                    panel(sign * pos - .055, sign * pos + .055, .22, top, .04, frame)
                centre = sign * dw / 2
                panel(centre - dw / 2 + .07, centre + dw / 2 - .07, .27, h - .10, .04, '#526866')
            panel(-.05, .05, 0, h, .05, frame)
            panel(-dw, dw, .92, 1.02, .055, frame)
            panel(-dw - .25, dw + .25, h, h + .15, .056, frame)
            panel(-.7, .7, h + .32, h + .94, .03, '#202a29')
            for i in range(3):
                low = h + .40 + .16 * i
                panel(-.65, .65, low, low + .065, .05, '#657370')
        v.add(face, at=(x, 0, z(x)), yaw=s * math.pi / 2)


def greenhouse(J):
    rec = J.rec
    ring = rectangle(rec)
    eave, ridge, f = heights(rec)
    lead = rnd(leader(rec, 'greenhouse', 45), 'glass')
    L, W = max(_sides(ring)), min(_sides(ring))
    farmland = any(w in (rec.get('use') or '').lower() for w in farm.FARM)
    white = farmland and (f.get('kind') == 'gable' and (eave or 0) > 2.5 and W > 7.5)       # an arched store under white sheet
    glazed = rec['town'] != 'amherst' and not white and lead.random() < .22
    n = 1 if W <= 12.5 else max(2, round(W / 7.3))
    r = J.rnd('glass')
    film = '#e3e3dd' if white else lead.choice(['#cfd6d3', '#c5cecb', '#d6dad5'])
    film = mix(film, '#8f9a8c', r.random() * .28)                                           # grime and what grows inside
    frame = '#e9e9e4' if glazed else '#a3a8a6'
    ax = np.array(long_axis(ring))
    c = np.array(Polygon(ring).centroid.coords[0])
    nrm = np.array([-ax[1], ax[0]])
    g = J.g
    H = min(ridge or 3.6, 5.2) if (ridge or 3.6) >= 2.2 else 2.6
    bay = W / n
    H = min(H, bay * .62 + .6)
    foot = r.choice(['#6f6a5e', '#8a7f71'])
    end_col = r.choice(['#d9d8d0', film, film])
    door_ends = r.random()

    def profile(k):
        """(y, z, normal y, normal z) from one foot over the top to the other."""
        if glazed:
            e = H - bay / 2 * .5
            return [(-bay / 2, 0.), (-bay / 2, e), (0, H), (bay / 2, e), (bay / 2, 0.)]
        up = min(1.1, H * .3)                                 # upright legs, then an arch
        out = [(-bay / 2, 0.)]
        for i in range(k + 1):
            t = math.pi * i / k
            out.append((-math.cos(t) * bay / 2, up + (H - up) * math.sin(t) ** .85))
        return out + [(bay / 2, 0.)]

    def build(m, lod):
        k = 6 if lod else 10
        for b in range(n):
            y0 = -W / 2 + bay * (b + .5)
            o = c + nrm * y0
            base = [max(g(*(o + ax * x + nrm * y)) for y in (-bay / 2, 0, bay / 2)) for x in (-L / 2, 0, L / 2)]
            low = min(base)
            z = lambda x: base[0] + (base[2] - base[0]) * (x + L / 2) / L       # it follows the field
            P = profile(k)
            v = Mesh()
            x0, x1 = -L / 2 + .02, L / 2 - .02
            if rec['town'] == 'amherst':
                film_tunnel(v, P, x0, x1, z, film, lod)
                m.add(v, at=(float(o[0]), float(o[1]), 0), yaw=math.atan2(ax[1], ax[0]))
                continue
            for i, ((ya, za), (yb, zb)) in enumerate(zip(P, P[1:])):
                if math.hypot(yb - ya, zb - za) < .02:
                    continue
                side = i in (0, len(P) - 2)
                if side and n > 1 and 0 < b + (1 if i else 0) < n:
                    continue                                  # open between the arches
                v.poly([(x0, yb, zb + z(x0)), (x0, ya, za + z(x0)), (x1, ya, za + z(x1)), (x1, yb, zb + z(x1))], 'paint', film, not glazed and not side)
            for x, s in ((x0, -1), (x1, 1)):
                Q = [(x, y, zz + z(x)) for y, zz in P]
                v.poly(Q if s < 0 else Q[::-1], 'paint', end_col)
            if not lod:
                ribs(v, P, x0, x1, z, frame, 1.0 if glazed else 1.5 if L < 40 else 1.9, glazed)
                for s in (-1, 1):                             # the foot board
                    if n > 1 and 0 < b + (s + 1) / 2 < n:
                        continue
                    y = s * (bay / 2 + .03)
                    Q = [(x0, y, z(x0) - .5), (x1, y, z(x1) - .5), (x1, y, z(x1) + .3), (x0, y, z(x0) + .3)]
                    v.poly(Q if s < 0 else Q[::-1], 'wood', foot)
                if not glazed:
                    for s in (-1, 1):                         # the rolled-up side curtain
                        if n > 1 and 0 < b + (s + 1) / 2 < n:
                            continue
                        y = s * (bay / 2 + .05)
                        Q = [(x0, y, z(x0) + .82), (x1, y, z(x1) + .82), (x1, y, z(x1) + .95), (x0, y, z(x0) + .95)]
                        v.poly(Q if s < 0 else Q[::-1], 'paint', mix(film, '#ffffff', .4))
            for x, s in ((x0, -1), (x1, 1)):
                if (s > 0) and door_ends < .35:
                    continue
                w = Mesh()
                zz = z(x) + .03
                dw = min(1.25, bay * .16)
                h = min(2.1, H - .5)
                if white:
                    dw, h = min(1.8, bay * .22), min(3., H - .9)
                    quad(w, -dw, dw, zz, zz + h, -.03, 'wood', GAP if r_open else mix(film, '#6f6a5e', .5))
                elif lod:
                    quad(w, -dw, dw, zz, zz + h, -.03, 'paint', mix(film, '#7b8480', .4))
                else:
                    for a in (-dw, .02):
                        quad(w, a, a + dw - .02, zz, zz + h, -.03, 'paint', mix(film, '#7b8480', .35))
                        for p, q in ((a, a + .07), (a + dw - .09, a + dw - .02)):
                            quad(w, p, q, zz, zz + h, -.04, 'paint', frame)
                        for t in (0, .48, .96):
                            quad(w, a, a + dw - .02, zz + h * t, zz + h * t + .07, -.046, 'paint', frame)
                    e = H * .72
                    if h + .25 < e:
                        half = bay / 2 * .55
                        quad(w, -half, half, zz + h + .12, zz + h + .19, -.02, 'paint', frame)
                if not lod:
                    fan = min(.55, bay * .08)
                    zt = zz + h + .3
                    if zt + 2 * fan < zz + H - .35:
                        quad(w, -fan, fan, zt, zt + 2 * fan, -.03, 'metal', '#6d7372')
                v.add(w, at=(x, 0, 0), yaw=-math.pi / 2 if s < 0 else math.pi / 2)
            m.add(v, at=(float(o[0]), float(o[1]), 0), yaw=math.atan2(ax[1], ax[0]))
        return m
    r_open = J.rnd('open').random() < .6
    return build


def ribs(v, P, x0, x1, z, col, step, glazed):
    """The frame showing through the skin: a narrow band over every hoop, purlins along."""
    k = max(2, int(round((x1 - x0) / step)))
    for i in range(k + 1):
        x = x0 + (x1 - x0) * i / k
        a, b = max(x0, x - .03), min(x1, x + .03)
        for j, ((ya, za), (yb, zb)) in enumerate(zip(P, P[1:])):
            l = math.hypot(yb - ya, zb - za)
            if l < .02:
                continue
            ny, nz = -(zb - za) / l * .022, (yb - ya) / l * .022
            v.poly([(a, yb + ny, zb + nz + z(a)), (a, ya + ny, za + nz + z(a)), (b, ya + ny, za + nz + z(b)), (b, yb + ny, zb + nz + z(b))], 'paint', col)


# ---------------------------------------------------------------- round ones
def bin_(J):
    """Grain bins, water tanks, a salt dome: a drum and a cone."""
    rec, kind = J.rec, J.kind
    eave, ridge, _ = heights(rec)
    c = Polygon(rec['ring']).centroid
    rad = math.sqrt(rec['area'] / math.pi)
    ridge = ridge or 8.
    eave = min(eave or ridge * .8, ridge - rad * .2)
    if kind == 'bin':
        eave = max(eave, ridge - rad * .62)                   # a grain bin's roof has 30 degrees
    if kind == 'tank':
        eave = max(eave, ridge - rad * .3)
    col = dict(bin=('metal_panel', '#b3b7b6'), tank=('paint', '#6f9784'), dome=('concrete', '#a9a59b'))[kind]
    top = dict(bin=('roof_seam', '#b9bcba'), tank=('paint', '#7aa08d'), dome=('roof_asphalt', '#55504a'))[kind]

    def build(m, lod):
        n = 12 if lod else 24
        P = (float(c.x), float(c.y))
        m.lathe([(rad, -1.2), (rad, eave)], n, P, *col)
        m.lathe([(rad + .08, eave - .01), (rad * .1, ridge - .25)], n, P, *top)
        m.lathe([(rad * .1, ridge - .25), (rad * .1, ridge), (0, ridge + .04)], 6 if lod else 12, P, 'metal', '#8b9092')
        if lod:
            return m
        if kind == 'bin':
            for i in range(1, int(eave // 1.12) + 1):         # the rings are bolted sheet by sheet
                zz = i * 1.12
                if zz < eave - .15:
                    m.lathe([(rad + .02, zz), (rad + .02, zz + .06)], n, P, 'metal', '#8f9493')
        g = max(J.g(P[0] - rad, P[1]), 0)
        w = Mesh()
        u = J.front_n
        for s in (-.22, .18):                                 # the ladder
            w.box(s, s + .04, -.2, -.16, g + .3, eave, 'metal', '#8f9493', skip='bdu')
        for i in range(int((eave - g - .5) / .6)):
            quad(w, -.2, .2, g + .6 + i * .6, g + .64 + i * .6, -.19, 'metal', '#8f9493')
        quad(w, -.5, .5, g + .1, g + 2.0, -.09, 'paint', mix(col[1], '#000000', .22)) if kind != 'tank' else None
        yaw = math.atan2(u[1], u[0]) + math.pi / 2
        m.add(w, at=(P[0] + u[0] * (rad + .02), P[1] + u[1] * (rad + .02), 0), yaw=yaw)
        return m
    return build


BUILD = dict(tobacco=tobacco, barn=barn, shed=shed, hall=hall, storage=storage, greenhouse=greenhouse, bin=bin_, tank=bin_, dome=bin_)


def compile_farm(rec, kind):
    J = Job(rec, kind)
    build = BUILD[kind](J)
    near, far = build(Mesh(J.id), 0), build(Mesh(J.id), 1)
    meta = dict(name=J.id, kind='shell', ground=0, id=J.id, origin=rec['origin'], scheme=0, pieces=[], ring=rec['ring'],
                front_n=[round(float(v), 4) for v in J.front_n], style='farm_' + kind, flights=[], dormer_log=[])
    return near, far, meta
