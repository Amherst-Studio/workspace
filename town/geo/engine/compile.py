"""Records -> shells.   ./run.sh py engine/compile.py <id ..|--sample N|--cell i,j|--all> [--shard k/n] [--out dir] [-q] [--no-lidar]
Writes out/shells/<id>.npz: lod0 near shell, lod1 far shell, meta {name,kind:'shell',ground:0,id,origin,scheme,
pieces:[[kit,x,y,z,yaw,sx,sz]..],ring,front_n,style}.  Protected records are skipped.
records/roofs.json (public lidar fits) overrides a style's guessed roof and heights; --no-lidar ignores it.

============================ STYLE INTERFACE (styles/<name>.py) ============================
A style file defines ONE function:      def design(b, rng) -> dict
b    a Building (below): the record plus measured helpers.
rng  random.Random seeded by the record id. Use only this for choices (never `random` or time).
Coordinates are metres local to the record origin: x east, y north, z up, ground z=0. Rings are counter-clockwise;
the outside of edge i (ring[i] -> ring[i+1]) is on the right of the walk.
To use it, add the assessor STYLE name to styles/index.json: "STYLE": ["yours", "fallback", ..] (first file that exists wins).

------ what design() returns (only 'masses' is required) ------
scheme    int 0-11, index into lib/schemes.json: recolours the roles 'trim' 'sash' 'door' 'accent' on shell and pieces
wall      (slot, '#rrggbb')   default finish of every mass      roof (slot,'#rrggbb')
foundation (slot, '#rrggbb')  the band from -1.5 m up to b.found
masses    list of dicts, main mass first. Make them with b.mass(..) (heights solved for you). Keys:
            ring      outer line           z0      bottom of the walls (b.found)
            floors    [{'h','sill','use'}] ground up (walls.py)       eave   z0 + sum(h)
            roof      {'kind':'gable|hip|gambrel|saltbox|mansard|shed|flat','pitch','overhang', + any roofs.py k
                       such as axis, back, max_rise, parapet}
            walls     walls.py rules for every wall of this mass (slot/color default to `wall`)
            front     rules merged on top of `walls` for street facing walls only
            returns   True: the eave cornice turns the corner a little way across the gable ends
            frieze    True: flat trim board under the eave on eave walls (stops windows poking into the soffit);
                      'all': across the gable ends too, the Greek Revival and Italianate way
            holes     courtyard rings (flat roof only)
door      kit name of the main door ('door_panel'); compile picks the wall (porch first, else nearest the street)
door_near (x,y): optional, the main door goes on the wall through this point
door_at   0..1 or 'centre' along that wall (ignored when a surveyed porch decides)
back_door kit name or None
feature   None or {'window': kit[, 'mass': index]}: the one large window of the street front (living room)
garage    None or {'doors':1|2} garage door(s) at grade on a garage wing or one end of the street front
porch     how surveyed PORCH rings look: {'post':'post_turned','rail':'rail_straight'|None,'roof':(slot,colour),
          'pitch':12, 'frieze':kit|None}.  'add':(width,depth) also builds a porch over the door if the record has none.
stoop     kit of the door steps when there is no porch ('steps_stone_3' | 'steps_wood_3' | 'steps_wide_4')
canopy    None or kit placed over the main door ('entry_portico', 'entry_canopy'; only without a porch)
chimneys  [{'kit':'chimney_brick','at':0..1 along the ridge,'side':-1..1 across it}]
dormers   {'kit':'dormer_gable','count':n}  on the street slope (needs pitch >= 33 deg, skipped otherwise)
rooftop   [(kit, count)]  units scattered on flat roofs
extras    [{'kit':name,'edge':'front'|'side'|'back','z':0.0,'near':0..1}]  wall-foot/wall pieces; compile finds
          a place free of openings and porches, or drops it
downspouts True/False
pieces    extra raw [kit,x,y,z,yaw,sx,sz] rows          shell(m, lod): callable to add your own faces to the Mesh

------ Building b ------
b.rec b.id b.ring b.holes b.area b.year b.name b.use b.style        b.height (survey, may be None)  b.stories (None ok)
b.found          visible foundation height, 0.35-0.6 (change b.found BEFORE calling b.mass)
b.front_n        unit (x,y) pointing to the street        b.along  unit vector along the street front (left->right)
b.half_width     radius of the widest inscribed circle (half the roof span)
b.front_centre() point on the wall in the middle of the street side
b.front_width()  extent of the footprint along b.along
b.rear_edge(ring=None) / b.front_edge(ring=None) -> (i, p0, p1) longest edge facing back / street
b.side_edges(ring=None) -> [(i,p0,p1)..]
b.split(narrow=5.0) -> (main_ring, [(ring, outward_unit_vector, width, depth), ..]) additions narrower than `narrow`
b.garage_wing()  -> the addition that reads as an attached garage (>=3.2 m on the street side) or None
b.storeys(default)  number of storeys from the record, else from the height
b.mass(ring, stories, roof='gable', pitch=30, prange=(18,45), storey=(2.45,2.75,3.0), walls=None, front=None,
       overhang=0.3, frieze=True, sill=0.75, eave=None, ridge=None) -> mass dict. Survey height `ridge` (default
       b.height) fixes eave height and pitch within prange and storey (min, typical, max).
b.house_masses(stories, roof, pitch, prange, walls, front, **k) main mass + lower narrow additions, ready to return
compile.colour(rng, 'house') -> New England wall colour.
"""
import os, sys, json, math, zlib, random, time, importlib.util
import numpy as np
from shapely.geometry import Polygon, Point, LineString, box as sbox
from shapely.ops import unary_union, polylabel
from shapely.geometry.polygon import orient

G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [G + '/lib', G + '/engine']
import walls as W
import detail
import dormers
import period
import farm
import farmbuild
import stairs
from mesh import Mesh, save
from roofs import roof
import pavement

SCHEMES = json.load(open(G + '/lib/schemes.json'))
GLASS = W.GLASS
# wall colours, weighted: whites, creams, greys, muted blues and greens, barn red, a few yellows
COLOURS = dict(house=[('#eeece4', 16), ('#e6e1d0', 8), ('#d9cfb4', 6), ('#c3c6c4', 8), ('#9aa0a2', 7), ('#73797d', 3),
                      ('#8b9ea8', 7), ('#607688', 5), ('#9aa893', 5), ('#6f7f68', 3), ('#83342d', 6), ('#d8c27c', 4),
                      ('#b3a288', 4), ('#7b6a57', 2)])


def colour(rng, kind='house'):
    t = COLOURS[kind]
    return rng.choices([c for c, _ in t], [w for _, w in t])[0]


def clamp(x, a, b):
    return max(a, min(b, x))


def unit(v):
    v = np.array(v, float)
    L = np.linalg.norm(v)
    return v / L if L > 1e-9 else np.array([0., -1.])


def ccw(p):
    """Shapely polygon -> clean counter-clockwise ring."""
    p = orient(p.simplify(.08, preserve_topology=True), 1.0)
    return [(round(x, 3), round(y, 3)) for x, y in p.exterior.coords[:-1]]


def parts(g, least=.5):
    if g.is_empty:
        return []
    gs = getattr(g, 'geoms', [g])
    return sorted((q for q in gs if q.geom_type == 'Polygon' and q.area > least), key=lambda q: -q.area)


def edges(ring):
    """(i, p0, p1, length, outward unit normal)"""
    for i, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
        a, b = np.array(a, float), np.array(b, float)
        d = b - a
        L = float(np.linalg.norm(d))
        if L > 1e-6:
            yield i, a, b, L, np.array([d[1], -d[0]]) / L


def yaw_of(n):
    """Piece yaw so that its face (-Y) looks along n."""
    return math.atan2(n[0], -n[1])


class Building:
    def __init__(s, rec, rng):
        s.rec, s.id = rec, rec['id']
        s.poly = Polygon(rec['ring'])
        if not s.poly.is_valid:
            s.poly = parts(s.poly.buffer(0))[0]
        s.ring = ccw(s.poly)
        s.poly = Polygon(s.ring)
        s.holes = rec.get('holes') or []
        s.area = s.poly.area
        for k in ('year', 'name', 'use', 'style', 'height', 'stories'):
            setattr(s, k, rec.get(k))
        s.found = round(rng.uniform(.35, .6), 2)
        r = rec['ring']
        i = rec.get('front', 0) % len(r)
        a, b = np.array(r[i], float), np.array(r[(i + 1) % len(r)], float)
        d = unit(b - a)
        s.front_n = np.array([d[1], -d[0]])
        if not Polygon(r).exterior.is_ccw:
            s.front_n = -s.front_n
        s.along = np.array([-s.front_n[1], s.front_n[0]])
        c = polylabel(s.poly, .2)
        s.half_width = max(1.0, s.poly.exterior.distance(c))
        s.porches = s._outdoor(rec.get('porches'), s.poly)
        covered = unary_union([s.poly] + [Polygon(p) for p in s.porches])
        s.decks = s._outdoor(rec.get('decks'), covered)
        s.stairs = [q for q in (Polygon(p) for p in rec.get('stairs') or [] if len(p) > 2) if q.area > .3]
        s._split = {}

    def _outdoor(s, rings, minus):
        out = []
        for p in rings or []:
            if len(p) < 3:
                continue
            q = Polygon(p).buffer(0).difference(minus.buffer(.02, join_style=2))
            out += [ccw(x) for x in parts(q, 1.5)]
        return out

    # ---- measured helpers ----
    def front_centre(s):
        P = np.array(s.ring)
        u, v = P @ s.along, P @ s.front_n
        q = s.along * (u.min() + u.max()) / 2 + s.front_n * v.max()
        p = s.poly.exterior.interpolate(s.poly.exterior.project(Point(*q)))
        return (p.x, p.y)

    def front_width(s):
        u = np.array(s.ring) @ s.along
        return float(u.max() - u.min())

    def _facing(s, ring, d, least=.7):
        return [(L, i, a, b) for i, a, b, L, n in edges(ring or s.ring) if n @ d > least]

    def front_edge(s, ring=None):
        e = max(s._facing(ring, s.front_n) or s._facing(ring, s.front_n, -2), key=lambda t: t[0])
        return e[1], e[2], e[3]

    def rear_edge(s, ring=None):
        e = max(s._facing(ring, -s.front_n) or s._facing(ring, -s.front_n, -2), key=lambda t: t[0])
        return e[1], e[2], e[3]

    def side_edges(s, ring=None):
        return [(i, a, b) for i, a, b, L, n in edges(ring or s.ring) if abs(n @ s.front_n) < .5]

    def split(s, narrow=5.0):
        if narrow in s._split:
            return s._split[narrow]
        h = narrow / 2 - .03
        core = s.poly.buffer(-h, join_style=2).buffer(h, join_style=2).intersection(s.poly)
        out = (s.ring, [])
        if parts(core, 25):
            adds = [q for q in parts(s.poly.difference(core.buffer(.03, join_style=2)), 7)]
            adds = [a for a in adds if a.buffer(-.6).area > .5]
            if adds:
                main = parts(s.poly.difference(unary_union(adds).buffer(.01, join_style=2)))
                if main and main[0].area > .5 * s.area:
                    m = main[0]
                    lst = []
                    for a in adds + main[1:]:
                        if a.area < 7:
                            continue
                        ring = ccw(a)
                        away = unit(np.array(a.centroid.coords[0]) - np.array(m.centroid.coords[0]))
                        # snap "away" to the normal of the addition edge that faces it best
                        away = max((n for *_, n in edges(ring)), key=lambda n: n @ away)
                        P = np.array(ring)
                        u, v = P @ np.array([-away[1], away[0]]), P @ away
                        lst.append((ring, away, float(u.max() - u.min()), float(v.max() - v.min())))
                    out = (ccw(m), lst)
        s._split[narrow] = out
        return out

    def garage_wing(s):
        best = None
        for ring, away, w, d in s.split()[1]:
            P = np.array(ring) @ s.along
            fw = P.max() - P.min()
            if fw >= 3.2 and 18 <= Polygon(ring).area <= 75 and abs(away @ s.along) > .5:
                if best is None or fw > best[0]:
                    best = (fw, ring, away, w, d)
        return best[1:] if best else None

    def storeys(s, default=1):
        if s.stories:
            return float(s.stories)
        if s.height:
            return float(clamp(round((s.height - 1.5) / 2.8), 1, 3))
        return float(default)

    def mass(s, ring, stories, roof='gable', pitch=30, prange=(18, 45), storey=(2.45, 2.75, 3.0), walls=None,
             front=None, overhang=.3, frieze=True, sill=.75, eave=None, ridge=None, **roof_k):
        n = max(1, int(stories + .01))
        frac = stories - n
        knee = (.55 if frac < .6 else .95) if frac >= .4 else 0.
        ridge = ridge or s.height
        poly = Polygon(ring)
        half = max(1.0, poly.exterior.distance(polylabel(poly, .2)))
        rise = 0 if roof == 'flat' else half * math.tan(math.radians(pitch)) * (1 if roof != 'shed' else .6)
        lo_h, mid_h, hi_h = storey
        if eave is None:
            if ridge:
                while n > 1 and s.found + n * lo_h + knee > ridge - (0 if roof == 'flat' else .9):
                    n -= 1
                over = roof_k.get('parapet', .6) if roof == 'flat' else 0
                eave = clamp(ridge - rise - over, s.found + n * lo_h + knee, s.found + n * hi_h + knee)
                if roof not in ('flat', 'shed'):
                    pitch = clamp(math.degrees(math.atan(max(.1, ridge - eave) / half)), *prange)
            else:
                eave = s.found + n * mid_h + knee
        fh = (eave - s.found - knee) / n
        floors = [dict(h=fh, sill=min(sill, fh - 1.7), use='living') for _ in range(n)]
        if knee:
            floors[-1] = dict(floors[-1], h=fh + knee)
        return dict(ring=list(ring), floors=floors, z0=s.found, eave=eave, walls=dict(walls or {}),
                    front=dict(front or {}), frieze=frieze,
                    roof=dict(kind=roof, pitch=pitch, overhang=overhang, **roof_k))

    def house_masses(s, stories, roof='gable', pitch=30, prange=(18, 45), walls=None, front=None, **k):
        main_ring, adds = s.split()
        main = s.mass(main_ring, stories, roof, pitch, prange, walls=walls, front=front, **k)
        out = [main]
        garage = s.garage_wing()
        for ring, away, w, d in adds:
            is_garage = garage is not None and ring == garage[0]
            roomy = w >= 3.6 and Polygon(ring).area >= 16
            eave = clamp(min(s.found + 2.55, main['eave'] - .25), s.found + 2.25, s.found + 2.7)
            if roomy and roof in ('gable', 'gambrel', 'saltbox', 'hip'):
                a = s.mass(ring, 1, 'hip' if roof == 'hip' else 'gable', min(pitch, 30), (15, 35), walls=walls,
                           front=front, eave=eave, overhang=k.get('overhang', .3), ridge=None)
                a['roof']['axis'] = tuple(away)
            else:
                rise = max(.3, min(1.1, main['eave'] - .15 - eave))
                if main['eave'] - eave < .4:
                    eave = max(s.found + 2.2, main['eave'] - .55)
                    rise = max(.2, main['eave'] - eave - .1)
                a = s.mass(ring, 1, 'shed', 18, walls=walls, front=front, eave=eave, overhang=.2, frieze=False)
                a['roof'].update(back=tuple(away), max_rise=rise)
            a['garage_wing'] = is_garage
            out.append(a)
        return out


# ---------------------------------------------------------------- styles

_mods = {}


def style_module(name):
    if name not in _mods:
        path = f'{G}/styles/{name}.py'
        mod = None
        if os.path.exists(path):
            sp = importlib.util.spec_from_file_location('style_' + name, path)
            mod = importlib.util.module_from_spec(sp)
            sp.loader.exec_module(mod)
        _mods[name] = mod
    return _mods[name]


def outbuilding(b, rng):
    """Built-in: garages and sheds when no style file takes them."""
    garage = b.area >= 28 and b.half_width >= 1.7
    b.found = .12
    h = b.height
    m = b.mass(b.ring, 1, 'gable' if b.area < 400 else 'flat', 28, (12, 38), storey=(2.2, 2.5, 3.4),
               walls=dict(window=None, margin=.3, corner_boards=.1), frieze=False, overhang=.2, ridge=h)
    home = period.home_of(b.rec) or b.look                       # most garages are painted and roofed like their house
    look = home if b.look.rng('match').random() < .75 else b.look
    slot, wall = period.siding(look)
    return dict(scheme=period.paint(look, wall), masses=[m], wall=(slot, wall),
                roof=period.roofing(look), foundation=period.foundation(b.look), door=None if garage else 'door_panel',
                garage={'doors': 2} if garage else None, stoop=None, downspouts=False,
                porch={})


INDEX = json.load(open(G + '/styles/index.json')) if os.path.exists(G + '/styles/index.json') else {}


def looks_like(rec):
    """A house without a style in the record: what its measured roof and its neighbours' years suggest, None if nothing.
    From the houses with both: 86 % of the ranches have low eaves and a low pitch; low eaves with a steep roof are capes;
    high eaves are colonials, or farmhouses where the neighbours are older than 1905."""
    R = lidar(rec) if rec['kind'] == 'house' and not rec.get('style') and not rec.get('stories') else None
    if not R or R['kind'] not in ('gable', 'saltbox', 'hip') or not 55 < rec['area'] < 420:
        return None
    old = period.neighbours_year(rec) < 1905
    if R['eave'] >= 4.7:
        return 'farmhouse' if old and R['kind'] == 'gable' else 'colonial'
    if R['pitch'] >= 33:
        return 'farmhouse' if old and R['eave'] >= 3.7 else 'cape_cod'
    return 'ranch' if R['eave'] < 3.7 else None


def pick_style(rec):
    """-> (module name, design function)"""
    st = rec.get('style')
    names = []
    if rec['kind'] == 'outbuilding':
        names = INDEX.get('outbuilding', [])
    elif rec['kind'] == 'large':
        use = (rec.get('use') or '').lower()
        yr, sy = rec.get('year'), rec.get('stories')
        for rule in INDEX.get('large', []):
            if 'name' in rule and not any(n.lower() in (rec.get('name') or '').lower() for n in rule['name']):
                continue
            if 'max_height' in rule and (rec.get('height') or 0) > rule['max_height']:
                continue
            if 'style' in rule and st not in rule['style']:
                continue
            if 'use' in rule and not any(u.lower() in use for u in rule['use']):
                continue
            if 'before' in rule and not (yr and yr < rule['before']):
                continue
            if 'min_stories' in rule and not (sy and sy >= rule['min_stories']):
                continue
            names += rule['styles']
        names += INDEX.get('fallback_large', ['campus_brick'])
    else:
        names = INDEX.get('styles', {}).get(st, [])
    for n in names:
        if style_module(n):
            return n, style_module(n).design
    if rec['kind'] == 'outbuilding':
        return 'outbuilding', outbuilding
    n = looks_like(rec)
    if n and style_module(n):
        return n, style_module(n).design
    two = (rec.get('stories') or 0) >= 1.75 or (rec.get('height') or 0) >= 7.2
    n = 'colonial' if two else 'ranch'
    return n, style_module(n).design


# ---------------------------------------------------------------- walls

def wall_segments(masses):
    """Split every mass edge where another mass covers it. -> dicts(mass, p0, p1, n, turns, under)
    under = eave of the covering neighbour (None = open to the ground)."""
    polys = [Polygon(m['ring']) for m in masses]
    out = []
    for k, m in enumerate(masses):
        rings = [m['ring']] + [list(h) for h in m.get('holes', [])]
        for hole, ring in enumerate(rings):
            n_v = len(ring)
            E = list(edges(ring))
            for j, (i, a, b, L, n) in enumerate(E):
                prev, nxt = E[j - 1], E[(j + 1) % len(E)]
                turn = lambda e, f: math.atan2((e[2] - e[1])[0] * (f[2] - f[1])[1] - (e[2] - e[1])[1] * (f[2] - f[1])[0],
                                               (e[2] - e[1]) @ (f[2] - f[1]))
                t0, t1 = turn(prev, E[j]), turn(E[j], nxt)
                d = (b - a) / L
                if t0 > .3 and flush(masses, k, a, -d, n, m['eave']):      # no corner board in the middle of a wall
                    t0 = 0.
                if t1 > .3 and flush(masses, k, b, d, n, m['eave']):
                    t1 = 0.
                cuts = {0., L}
                for q, o in enumerate(masses):
                    if q != k:
                        for v in o['ring']:
                            r = np.array(v) - a
                            u = float(r @ d)
                            if .25 < u < L - .25 and abs(r @ n) < .35:
                                cuts.add(u)
                        # a block that pokes right through this wall has no corner on it: cut where its sides cross
                        for v, w in zip(o['ring'], list(o['ring'][1:]) + [o['ring'][0]]):
                            r, t = np.array(v) - a, np.array(w) - a
                            h0, h1 = float(r @ n) - .12, float(t @ n) - .12
                            if h0 * h1 < 0:
                                u = float((r + (t - r) * (h0 / (h0 - h1))) @ d)
                                if .25 < u < L - .25 and all(abs(u - c) > .06 for c in cuts):
                                    cuts.add(u)
                cuts = sorted(cuts)
                spans = []
                for u0, u1 in zip(cuts, cuts[1:]):
                    mid = a + d * (u0 + u1) / 2 + n * .12
                    under = [o['eave'] for q, o in enumerate(masses) if q != k and polys[q].contains(Point(*mid))]
                    u_ = max(under) if under else None
                    if spans and spans[-1][2] == u_:
                        spans[-1][1] = u1
                    else:
                        spans.append([u0, u1, u_])
                for u0, u1, under in spans:
                    out.append(dict(mass=k, p0=a + d * u0, p1=a + d * u1, n=n, L=u1 - u0, under=under, edge=i,
                                    turns=(t0 if u0 < 1e-6 else 0., t1 if u1 > L - 1e-6 else 0.), hole=hole > 0))
    return out


def seams(m, roofs, fin, lod=0):
    """One house is often measured as two or three roof parts. Where they meet at nearly the same height there is no
    eave and no rake: the board between them is shingled over instead of standing as a white line across the roof."""
    for i, R in enumerate(roofs):
        for q in R.get('boards') or []:
            n, met = q['n'], 0
            pts = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2) for a, b in zip(q['high'], q['high'][1:])]
            a, b = q['high'][0], q['high'][-1]
            pts += [tuple(u + (v - u) * t for u, v in zip(a, b)) for t in (.06, .94)] if len(q['high']) == 2 else []
            for x, y, z in pts:
                over = [r['z_at'](x + n[0] * k, y + n[1] * k) for j, r in enumerate(roofs) if j != i
                        for k in ((.08, .3) if q['sloped'] else (-.3, 0., .3))]
                met += any(v is not None and abs(v - z) < (.55 if q['sloped'] else .8) for v in over)
            if met >= max(1, len(pts) * .6):
                for k in range(*q['faces']):
                    f = m.f[k]
                    m.f[k] = None if lod and q['sloped'] else (f[0], fin[0], fin[1], f[3])
                q['met'] = True
    m.f[:] = [f for f in m.f if f is not None]             # far away the two halves simply touch


def shingle_step(m, first, away, wall, fin):
    """The low riser between a raised back slope and the ridge in front of it is flashed and shingled, not sided."""
    for k in range(first, len(m.f)):
        ix, slot, col, sm = m.f[k]
        if slot != wall[0] or col != wall[1]:
            continue
        P = np.array([m.v[i] for i in ix[:3]])
        n = np.cross(P[1] - P[0], P[2] - P[0])
        if n[:2] @ away > .9 * np.linalg.norm(n):
            m.f[k] = (ix, fin[0], fin[1], sm)


def ridge_joint(masses, M, R):
    """A raised back slope that starts at the ridge of its neighbour ends there: no overhang on that side."""
    away = -unit(np.array(R['back'], float))
    for _, a, c, L, n in edges(M['ring']):
        if n @ away > .9 and any(o is not M and Polygon(o['ring']).contains(Point(*((a + c) / 2 + n * .4)))
                                 and o['eave'] > M['eave'] - 3.2 for o in masses):
            return True
    return False


def wall_top(M, p):
    """Top of the wall under this mass's roof at a point of its outline (a shed's side walls rise with it)."""
    R = M['roof']
    if R.get('kind') != 'shed' or R.get('back') is None:
        return M['eave']
    up = -unit(np.array(R['back'], float))
    run = float(np.array(p) @ up - (np.array(M['ring']) @ up).min())
    return M['eave'] + min(max(run, 0) * math.tan(math.radians(R.get('pitch', 14))), R.get('max_rise', 3))


def flush(masses, k, p, d, n, eave):
    """Does another mass of nearly the same height carry this wall on in the same plane past its end p?"""
    q = p + d * .15
    here = wall_top(masses[k], p)
    for j, o in enumerate(masses):
        if j == k or min(abs(o['eave'] - eave), abs(wall_top(o, q) - here)) > .7:
            continue
        for _, a, b, L, m in edges(o['ring']):
            if m @ n > .995 and abs((a - p) @ n) < .05 and -.02 < (q - a) @ (b - a) / L < L + .02:
                return True
    return False


def cut_segment(seg, u0, u1):
    """Three (or fewer) pieces of a segment with [u0,u1] marked."""
    L, a = seg['L'], seg['p0']
    d = (seg['p1'] - a) / L
    out = []
    for x, y, mark in ((0, u0, False), (u0, u1, True), (u1, L, False)):
        if y - x > .05:
            out.append(dict(seg, p0=a + d * x, p1=a + d * y, L=y - x, mark=mark,
                            turns=(seg['turns'][0] if x < 1e-6 else 0., seg['turns'][1] if y > L - 1e-6 else 0.)))
    return out


def plan_garage(b, masses, segs, doors, rng):
    """Mark one street facing segment as the garage front."""
    front = [s for s in segs if s['under'] is None and not s['hole'] and s['n'] @ b.front_n > .7 and s['L'] >= 2.9]
    wing = [s for s in front if masses[s['mass']].get('garage_wing')]
    want = 5.8 if doors == 2 else 3.4
    if wing:
        s = max(wing, key=lambda s: s['L'])
        s['garage'] = True
        return segs
    mid = np.mean(np.array(b.ring) @ b.along)
    ends = [s for s in front if 2.9 <= s['L'] <= 8.0 and abs((s['p0'] + s['p1']) / 2 @ b.along - mid) > b.front_width() * .22]
    if ends and len(front) > 1:
        s = max(ends, key=lambda s: s['L'])
        s['garage'] = True
        return segs
    big = [s for s in front if s['L'] >= (want + 4.2 if b.rec['kind'] != 'outbuilding' else 2.9)]
    if not big:
        if b.rec['kind'] == 'outbuilding' and front:
            max(front, key=lambda s: s['L'])['garage'] = True
        return segs
    s = max(big, key=lambda s: s['L'])
    if b.rec['kind'] == 'outbuilding':
        s['garage'] = True
        return segs
    i = next(k for k, q in enumerate(segs) if q is s)
    left = rng.random() < .5
    pieces = cut_segment(s, 0, want) if left else cut_segment(s, s['L'] - want, s['L'])
    for p in pieces:
        p['garage'] = p['mark']
    return segs[:i] + pieces + segs[i + 1:]


def gable_end(M, s):
    """The wall under one of the roof's gables: square to the ridge."""
    axis = M['roof'].get('axis')
    if axis is None:
        i, a, c, L, n = max(edges(M['ring']), key=lambda e: e[3])
        axis = (c - a) / L
    return abs(float(s['n'] @ unit(np.array(axis, float)))) > .8


def garage_front(m, first, s, info, look, wall, lod):
    """Puts the doors of this house on the flat ones that facade drew from face `first` on."""
    door = period.garage_door(look, wall)
    m.f[first:] = [(f[0], f[1], door['color'], f[3]) if f[2] == 'sash' else f for f in m.f[first:] if f[2] != '#a8a8a2']
    if not lod:
        F = W.Wall(m, None, s['p0'], s['p1'])
        for o in info['openings']:
            if o['kind'] == 'garage':
                c, wide = (o['u0'] + o['u1']) / 2, o['u1'] - o['u0']              # walls.garage: 4.9 of 5.16 m, 2.45 of 2.71
                w, h = wide * (4.9 / 5.16 if wide > 4 else 2.45 / 2.71), (o['z1'] - o['z0']) * 2.1 / 2.3
                detail.garage_door(m, F, c - w / 2, c + w / 2, o['z0'], o['z0'] + h, W.PANE, door)


def plan_feature(b, D, masses, segs):
    """The living room gets the one large window of the street front; the rest of the front keeps the ordinary ones."""
    r = b.look.rng('feature')
    front = [s for s in segs if s['under'] is None and not s['hole'] and not s.get('garage') and s['n'] @ b.front_n > .7
             and s['L'] >= 3.0 and not masses[s['mass']].get('garage_wing') and s['mass'] == D['feature'].get('mass', s['mass'])]
    front.sort(key=lambda s: -s['L'])
    if not front:
        return segs
    s = front[0] if len(front) == 1 or front[0]['L'] > 1.3 * front[1]['L'] else r.choice(front[:2])
    wide = clamp(s['L'] * r.uniform(.34, .42), 3.0, 4.6)
    if s['L'] < wide + 2.6:
        if len(front) > 1 or not D.get('door'):              # another wall carries the door
            s['feature'] = D['feature']['window']
        return segs
    left = r.random() < .5
    cut = cut_segment(s, 0, wide) if left else cut_segment(s, s['L'] - wide, s['L'])
    for q in cut:
        if q.pop('mark'):
            q['feature'] = D['feature']['window']
        elif D.get('door') and q['L'] > 3.2:
            t = 1.15 / q['L']                                # the front door stands beside the living room
            D['door_at'] = t if left else 1 - t
    i = next(i for i, o in enumerate(segs) if o is s)
    return segs[:i] + cut + segs[i + 1:]


def rake_end(M, s):
    """A wall whose top follows a slope: the end under a gable, the side of a shed."""
    kind = M['roof'].get('kind')
    if kind == 'shed' and M['roof'].get('back') is not None:
        return abs(float(s['n'] @ unit(np.array(M['roof']['back'], float)))) < .5
    return kind in ('gable', 'gambrel', 'saltbox') and gable_end(M, s)


def deck_doors(plan, decks, house, door_seg, door_at, back_seg, kit):
    """A deck against a wall gets a door onto it; where no wall has room for one, the deck is left out."""
    kept, served = [], []
    for ring in decks:
        poly = Polygon(ring)
        if poly.distance(house) > 1.0:                           # free in the yard, not a landing
            kept.append(ring)
            continue
        if door_seg is not None and poly.distance(Point(*(door_seg['p0'] + (door_seg['p1'] - door_seg['p0']) * door_at))) < .5:
            kept.append(ring)
            continue
        cand = []
        for p in plan:
            s = p['s']
            if s['under'] is not None or s['hole'] or s.get('garage') or s is door_seg or s['L'] < 1.9 or any(p is o for o in served) \
                    or LineString([s['p0'], s['p1']]).distance(poly) > .6:
                continue
            d = (s['p1'] - s['p0']) / s['L']
            u = [float((np.array(c) - s['p0']) @ d) for c in ring]
            u0, u1 = max(0.0, min(u)), min(s['L'], max(u))
            if u1 - u0 >= 1.0:
                cand.append((p, (u0 + u1) / 2 / s['L'], u1 - u0))
        for p, at, span in sorted(cand, key=lambda c: (c[0]['s'] is not back_seg, -c[2])):
            s = p['s']
            rules = dict(p['rules'], door=kit, door_at=at)
            if rules.get('ground') == 'blank':                   # the style draws this floor itself: the door, no windows
                rules['ground'] = 'door'
            info = W.facade(Mesh(), [], s['p0'], s['p1'], p['z0'], p['floors'], rules, random.Random(p['seed']),
                            front=True, lod=1)
            door = next((o for o in info['openings'] if o['kind'] == 'door'), None)
            if door is None:
                continue
            q = s['p0'] + (s['p1'] - s['p0']) / s['L'] * (door['u0'] + door['u1']) / 2 + s['n'] * .3
            if poly.distance(Point(*q)) > .35:
                continue
            if back_seg is not None and s is not back_seg:          # the back door moves onto its deck
                for o in plan:
                    if o['s'] is back_seg and not any(o is q for q in served):
                        o['rules'] = {k: v for k, v in o['rules'].items() if k != 'door'}
                back_seg = None
            p.update(rules=rules, front=True)
            served.append(p)
            kept.append(ring)
            break
    return kept


def no_blank_front(s, rules, z0, floors, seed, front):
    """A street wall with room for a window must get one: fall back to smaller kits and drop the wainscot."""
    for change in ({}, dict(window='win_dh_1x1', win_size=None), dict(window='win_dh_1x1', win_size=None, base=None, margin=.3,
                   shutters=False, rhythm='even', blank=0)):
        r = dict(rules, **change)
        info = W.facade(Mesh(), [], s['p0'], s['p1'], z0, floors, r, random.Random(seed), front=front, lod=1)
        if info['openings']:
            return r
    return r


def door_room(b, s, z):
    """Has this wall a metre of its length where the yard is no higher than a sill at z?"""
    w = W.Wall(None, None, s['p0'], s['p1'])
    w.g = b.site.g
    k = max(0, int((s['L'] - 1.5) / .25))
    return any(w.ground(.2 + .25 * i, 1.3 + .25 * i) <= z + .06 for i in range(k + 1))


def door_fits(M, s, wall, name, raised):
    """Would a door really be built on this wall?"""
    rules = dict(slot=wall[0], color=wall[1], base=None)
    rules.update(M['walls'])
    rules.update(door=name, door_at=.5, turns=s['turns'], ground_at=s['g'], raise_door=raised)
    r = W.facade(Mesh(), [], s['p0'], s['p1'], M['z0'], [dict(f) for f in M['floors']], rules, random.Random(1),
                 front=True, lod=1)
    return any(o['kind'] == 'door' for o in r['openings'])


def pick_door(b, segs, masses, anywhere=False):
    best, score = None, -1e9
    porch = [Polygon(p) for p in b.porches]
    v0 = max(np.array(b.ring) @ b.front_n)
    for s in segs:
        if s['under'] is not None or s['hole'] or s.get('garage') or s['L'] < 1.9 \
                or not (anywhere or door_room(b, s, masses[s['mass']]['z0'])):
            continue
        line = LineString([s['p0'], s['p1']])
        near = [p for p in porch if p.distance(line) < .5]
        mid = (s['p0'] + s['p1']) / 2
        v = 4 * float(s['n'] @ b.front_n) + min(s['L'], 9) / 6 - (v0 - mid @ b.front_n) * .12 + (2.5 if near else 0)
        if v > score:
            best, score = s, v
    if best is None:
        return None, None
    line = LineString([best['p0'], best['p1']])
    near = [p for p in porch if p.distance(line) < .5]
    at = None
    if near:
        p = max(near, key=lambda p: p.area)
        d = (best['p1'] - best['p0']) / best['L']
        U = [float((np.array(c) - best['p0']) @ d) for c in p.exterior.coords]
        at = (clamp(min(U), 0, best['L']) + clamp(max(U), 0, best['L'])) / 2 / best['L']
    return best, at


# ---------------------------------------------------------------- outdoor structures

FLOOR = '#8d877c'
CONC = '#9a968d'


def flat_poly(m, ring, z, slot, col, down=False):
    pts = [(x, y, z) for x, y in ring]
    m.poly(pts[::-1] if down else pts, slot, col)


def skirt(m, ring, z0, z1, slot, col, skip=None, o=0.):
    for i, a, b, L, n in edges(ring):
        mid = (a + b) / 2
        if skip is not None and skip.distance(Point(*(mid + n * .1))) < .02:
            continue
        a2, b2 = a + n * o, b + n * o
        m.poly([(*a2, z0), (*b2, z0), (*b2, z1), (*a2, z1)], slot, col)


def post_box(m, x, y, z0, z1, h, slot='paint', col='trim'):
    if z1 - z0 > .05:
        m.box(x - h, x + h, y - h, y + h, z0, z1, slot, col, skip='ud')


def outdoor_points(ring, house, step, inset):
    """Post places along the open edges of a porch or deck."""
    pts = []
    c = Polygon(ring).representative_point()
    for i, a, b, L, n in edges(ring):
        if house.distance(Point(*((a + b) / 2))) < .25:
            continue
        d = (b - a) / L
        k = max(1, math.ceil((L - 2 * inset) / step))
        if L < 2 * inset + .1:
            continue
        for j in range(k + 1):
            p = a + d * (inset + (L - 2 * inset) * j / k) - n * inset
            if house.distance(Point(*p)) > .12 and all(np.hypot(*(p - q)) > .55 for q in pts):
                pts.append(p)
    return pts


def rails(pieces, ring, house, z, gaps, name):
    if not name:
        return
    for i, a, b, L, n in edges(ring):
        if L < .6 or house.distance(Point(*((a + b) / 2))) < .3:
            continue
        d = (b - a) / L
        a_, b_ = a - n * .1, b - n * .1
        k = max(1, round(L / 1.2))
        seg = L / k
        for j in range(k):
            p = a_ + d * seg * (j + .5)
            if any(np.hypot(*(p - g)) < .65 + seg / 2 for g in gaps) or house.distance(Point(*p)) < .15:
                continue
            pieces.append([name, round(float(p[0]), 3), round(float(p[1]), 3), round(z, 3),
                           round(math.atan2(d[1], d[0]), 5), round(seg / 1.2, 3), 1.0])


DEEP = -1.5          # how far porch walls, posts and steps reach below the datum, as the foundation does


# ---------------------------------------------------------------- compile

# ---------------------------------------------------------------- measured roofs (records/roofs.json)

_lidar = None
USE_LIDAR = True
DOOR = 2.46                     # the least wall height a door with its trim and frieze needs
TH = .12                        # roofs.py roof thickness: surface at the wall line = eave_z + TH


def lidar(rec):
    """The public-lidar roof of this record, or None (only confident fits are in the file)."""
    global _lidar
    if _lidar is None:
        p = G + '/records/roofs.json'
        _lidar = json.load(open(p)) if os.path.exists(p) else {}
    return _lidar.get(rec['id']) if USE_LIDAR else None


def lidar_hints(b, R):
    """Before the style runs: it sees the measured height, and a storey count the height cannot rule out."""
    b.height = R['ridge']
    wall = R['eave'] - .45
    if not b.stories or not b.stories * 2.15 <= wall + .35 <= b.stories * 3.3 + 1.6:
        b.stories = float(max(1, int(wall / 2.75 + .45)))


def lidar_floors(M, eave):
    """Stretch the style's floors to the measured wall height, adding or dropping storeys when they cannot fit."""
    old, z0 = M['floors'], M['z0']
    H = eave - z0
    n = len(old)
    if M.get('half'):                                       # raised ranch: lower level fixed, the upper takes the rest
        M['floors'], M['eave'] = [dict(old[0], h=M['half']), dict(old[-1], h=H - M['half'])], eave
        up = H - M['half']
        M['floors'][0].update(sill=1.05, small=.6)           # basement windows: short and high
        M['floors'][1].update(sill=max(.45, min(.75, up - 1.5)), small=.82 if up < 2.35 else 1)
        return
    knee = H - 3.35 * n                                     # a tall wall is a plain band under the eave before it is a storey
    if 0 < knee <= 1.2:
        M['floors'], M['eave'] = [dict(f, h=3.35 + (knee if i == n - 1 else 0)) for i, f in enumerate(old)], eave
        return
    if not (2.12 if n > 1 else 2.2) <= H / n <= 3.35:
        n = max(1, int(H / 2.75 + .5))
        while n > 1 and H / n < 2.3:
            n -= 1
        most = M.get('most') or n                           # the record's storeys, when the rest passes for a tall wall
        if n > most and H - 3.35 * most <= 1.4:
            new = [dict(old[min(i, len(old) - 1)], h=3.35 + (H - 3.35 * most if i == most - 1 else 0)) for i in range(most)]
            M['floors'], M['eave'] = new, eave
            return
    if n == len(old):
        k = H / sum(f['h'] for f in old)
        new = [dict(f, h=f['h'] * k) for f in old]
    else:
        new = [dict(old[min(i, len(old) - 1)], h=H / n) for i in range(n)]
    for f in new:
        if 'sill' in f:
            f['sill'] = max(.25, min(f['sill'], f['h'] - 1.7))
    M['floors'], M['eave'] = new, eave


def lidar_mass(M, p, low=2.1):
    """Give one mass the roof of one measured part."""
    old = M['roof']
    kind = p['kind'] if not M.get('holes') else 'flat'
    over = old.get('overhang', .3) or .3
    if old['kind'] == 'flat' and kind != 'flat' and M['walls'].get('cornice'):
        M['walls']['cornice'] = None                    # a flat roof's deep cornice would lie in the new fascia
    ridge = p['ridge']
    if kind == 'flat':
        eave = max(M['z0'] + low + .05, ridge - .05)
        lidar_floors(M, eave)
        M['roof'] = dict(kind='flat', pitch=0, overhang=over, parapet=min(old.get('parapet', .3), .4))
        M['frieze'] = False
        return
    eave = max(M['z0'] + low, p['eave'] - TH)
    if low > DOOR:                                          # lifted to keep its storeys: the roof goes up with the wall
        ridge += max(0, eave - (p['eave'] - TH))
    ridge = max(ridge, eave + .45)
    R = dict(kind=kind, pitch=p['pitch'], overhang=over, max_rise=14)
    if kind == 'shed':
        R.update(back=(-p['high'][0], -p['high'][1]), pitch=math.degrees(math.atan((ridge - eave) / _across(M['ring'], p['high']))))
    else:
        R['axis'] = tuple(p['axis'])
    if kind == 'saltbox':
        R.update(back=tuple(p['back']), frac=p['frac'])
    if kind == 'gambrel':
        R.update(lower_deg=p['lower'], upper_deg=p['upper'], **{'break': p['break']})
    # ask the roof builder how high this comes out and correct the slope, so the ridge lands where it was measured
    for _ in range(2):
        k = {n: v for n, v in R.items() if n not in ('kind', 'pitch', 'overhang')}
        got = roof(Mesh(), M['ring'], kind, eave, R['pitch'], over, **k)
        rise, want = got['ridge_z'] - eave - TH, ridge - eave - (0 if kind == 'shed' else TH / 2)
        if kind == 'flat' or rise < .1 or abs(rise - want) < .1:
            break
        key = 'upper_deg' if kind == 'gambrel' else 'pitch'
        R[key] = clamp(math.degrees(math.atan(math.tan(math.radians(R[key])) * clamp(want / rise, .5, 2.))), 5, 58)
        if kind == 'gambrel':
            R['pitch'] = R['upper_deg']
    lidar_floors(M, eave)
    M['roof'] = R


def _across(ring, d):
    u = np.array(ring) @ np.array(d, float)
    return max(1.0, float(u.max() - u.min()))


def front_room(b, deep=4.4):
    """Is there room for a porch and a longer flight of steps between the front wall and the pavement?"""
    ring, i = b.ring, b.rec.get('front') or 0
    p, q = np.array(ring[i % len(ring)], float), np.array(ring[(i + 1) % len(ring)], float)
    n = np.array(b.front_n, float) * deep
    return pavement.over(b.rec['origin'], [tuple(p), tuple(q), tuple(q + n), tuple(p + n)], .5) >= .2


def lidar_low(M, p, first):
    """Least wall height of a mass: its storeys when the measurement is within a hand's breadth of them, else a door."""
    if M.get('half'):
        return M['half'] + 1.95
    if len(M['floors']) == 2 and p['kind'] != 'flat' and p['eave'] >= 4.4:
        return 4.3
    return DOOR if first else 2.1


def lidar_apply(b, D, R):
    """The measured roof overrides the style's guess: kind, axis, pitch, eave, ridge, storeys and wings."""
    masses = D['masses']
    if b.rec['kind'] == 'house' and b.rec.get('stories'):
        for M in masses:
            M['most'] = math.ceil(b.rec['stories'])
    P = [(Polygon(p['ring']).buffer(.3, join_style=2), p) for p in R['parts']]
    # a low eave means a low foundation: sink the floor before squeezing the front door out of the wall
    near = [q for a, q in sorted(((Polygon(masses[0]['ring']).buffer(0).intersection(a).area, i)
                                  for i, (a, _) in enumerate(P)), reverse=True)][:1]
    old, room = b.found, 9
    if near and not any(M.get('half') for M in masses):
        q = P[near[0]][1]
        room = q['eave'] - TH - lidar_low(masses[0], q, True)
        tall = q['eave'] - TH - old
        if len(masses[0]['floors']) == 1 and tall > 3.2 and q['kind'] != 'flat' and b.rec['kind'] == 'house' and front_room(b):
            room = min(room, old + min(.75, tall - 2.9))    # one storey on a tall wall stands on a higher foundation
        elif room >= old:
            room = old
    if abs(room - old) > .005 and room < 9 and not D.get('shell'):
        b.found = round(max(.14, room), 3)
        for M in masses:
            if abs(M['z0'] - old) < .02:
                M['floors'][0]['h'] += M['z0'] - b.found
                M['z0'] = b.found
        for row in D.get('pieces') or []:
            if abs(row[3] - old) < .02:
                row[3] = b.found
    main_old = masses[0]['eave']
    out, done = [], {}
    for i, M in enumerate(masses):
        poly = Polygon(M['ring']).buffer(0)
        if poly.area < 12:
            out.append(M)
            continue
        hits = sorted(((poly.intersection(q).area, k) for k, (q, _) in enumerate(P)), reverse=True)
        area, k = hits[0]
        if area < .35 * poly.area:
            out.append(M)
            continue
        p = P[k][1]
        # two measured sections of clearly different height under one mass: cut it there
        cuts = [j for a, j in hits[1:] if a >= max(16, .2 * poly.area)
                and (abs(P[j][1]['eave'] - p['eave']) > .9 or abs(P[j][1]['ridge'] - p['ridge']) > 1.1)]
        if cuts and not D.get('shell') and not M.get('holes'):
            rest = poly
            pieces = []
            for j in cuts[:2]:
                g = parts(rest.intersection(Polygon(P[j][1]['ring']).buffer(.05, join_style=2)), 12)
                if not g:
                    continue
                left = parts(rest.difference(g[0].buffer(.01, join_style=2)), 12)
                if len(left) != 1 or left[0].area + g[0].area < .97 * rest.area:
                    continue                                # the cut would lose part of the footprint
                pieces.append((ccw(g[0]), P[j][1]))
                rest = left[0]
            for ring, q in [(ccw(rest), p)] + pieces:
                N = dict(M, ring=ring, floors=[dict(f) for f in M['floors']], walls=dict(M['walls']), front=dict(M['front']))
                lidar_mass(N, q, lidar_low(N, q, i == 0))
                out.append(N)
            continue
        lidar_mass(M, p, lidar_low(M, p, i == 0))
        out.append(M)
    # small or unmatched masses keep their place under the main eave
    delta = out[0]['eave'] - main_old
    for M in out[1:]:
        if M['roof'].get('max_rise') != 14 and M['roof']['kind'] != 'flat' and Polygon(M['ring']).area < 12:
            if delta < 0 or abs(M['eave'] - main_old) < .25:
                lidar_floors(M, max(M['z0'] + 2.1, M['eave'] + delta))
    # neighbours at exactly one height would lay their overhangs in the same plane and flicker
    used = []
    for M in out:
        poly = Polygon(M['ring']).buffer(.7)
        e = M['eave']
        while any(abs(e - f) < .05 and poly.intersects(q) for q, f in used):
            e -= .06
        if e != M['eave']:
            lidar_floors(M, e)
        used.append((Polygon(M['ring']).buffer(0), M['eave']))
    # a bay the measured walls have drawn away from would hang in the air
    keep = [out[0]]
    for M in out[1:]:
        q = Polygon(M['ring']).buffer(0)
        rest = unary_union([Polygon(o['ring']).buffer(.02) for o in out if o is not M])
        if q.area >= 12 or q.intersection(rest).area > .01:
            keep.append(M)
    out = keep
    D['masses'] = out

    main = out[0]
    if R.get('chimney'):
        kit = (D.get('chimneys') or [{}])[0].get('kit', 'chimney_brick')
        D['chimneys'] = [dict(kit=kit, xy=R['chimney'][:2])]
    pitch = main['roof'].get('pitch', 0)
    pieces = []
    for row in D.get('pieces') or []:
        if not row[0].startswith('dormer'):                # a measured roof has the measured dormers, not the style's guess
            pieces.append(row)
    if 'pieces' in D:
        D['pieces'][:] = pieces                             # in place: shell() closures append to this list
    if R.get('dormers'):
        D['lidar_dormers'] = R['dormers']
    D['dormers'] = None


# dormer kits (kit/dormer_*.py), local metres: half width, cheek height, roof slope, and the back end of the roof
DORMER = dict(dormer_gable=(.75, 1.42, 0., 3.04, 2.07), dormer_hip=(.75, 1.42, 0., 3.12, 2.13),
              dormer_shed=(1.8, 1.42, .22, 3.3, 2.24))


def seat_dormers(pieces, roofs):
    """A dormer's cheeks and roof must run back into the roof behind it. Where the measured roof falls away there, move
    the dormer down the slope until it sits, or leave it off: otherwise it hangs in the air with its underside showing."""
    def top(x, y):
        return max((z for z in (r['z_at'](x, y) for r in roofs) if z is not None), default=None)
    out = []
    for p in pieces:
        if p[0] not in DORMER:
            out.append(p)
            continue
        name, x, y, z, yaw, sx, sz = p
        hw, h, slope, back, ridge = DORMER[name]
        c, s = math.cos(yaw), math.sin(yaw)
        at = lambda u, v, t: (x + u * sx * c - (v - t) * s, y + u * sx * s + (v - t) * c)
        deep = (h + .15) / (math.tan(math.radians(35)) - slope)       # where the cheek's foot meets the roof it was cut for

        def sits(t, zz):
            tests = [(u, 0., -.15, .12, .65) for u in (-hw, 0, hw)]
            tests += [(u, deep / 2, -.15 + math.tan(math.radians(35)) * deep / 2, .25, None) for u in (-hw, hw)]
            tests += [(u, deep, h + slope * deep, .3, None) for u in (-hw, hw)]
            tests += [(0., back - .1, ridge, .35, None)]
            for u, v, dz, under, over in tests:
                r = top(*at(u, v, t))
                if r is None or r < zz + dz * sz - under or over is not None and r > zz + over:
                    return False
            return True

        for t in (0, .25, .5, .75, 1.0, 1.25, 1.5, 1.8):
            r = top(*at(0, 0, t))
            zz = z if t == 0 else None if r is None else r - .03
            if zz is not None and sits(t, zz):
                q = at(0, 0, t)
                out.append([name, round(q[0], 3), round(q[1], 3), round(zz, 3), yaw, sx, sz])
                break
    return out


def compile_record(rec, want_info=False):
    what = farm.kind(rec)
    if what:                                                # a barn, a shed, a greenhouse: none of the house's rules below
        return farmbuild.compile_farm(rec, what)
    rng = random.Random(zlib.crc32(rec['id'].encode()))
    b = Building(rec, rng)
    name, design = pick_style(rec)
    R = lidar(rec) if name not in ('arena', 'barn') else None
    if R and name == 'raised_ranch' and max(R['parts'], key=lambda p: p['area'])['eave'] < 3.5:
        name, design = 'ranch', style_module('ranch').design    # measured with one level above ground
    b.parts = len(R['parts']) if R else 0                     # measured roof parts
    if R:
        lidar_hints(b, R)
    b.look = period.Look(b)
    D = design(b, rng)
    D['style_name'] = name
    if rec['kind'] == 'house' and D.get('extras'):
        D['extras'] = [e for e in D['extras'] if period.keeps(b.look, e['kit'])]
    if R:
        lidar_apply(b, D, R)
    masses = D['masses']
    if b.holes and len(masses) == 1 and masses[0]['roof']['kind'] == 'flat':
        masses[0]['holes'] = b.holes
    wall = D.get('wall', ('clapboard', '#dcdccf'))
    roof_fin = D.get('roof', ('roof_asphalt', '#4b4c52'))
    found = D.get('foundation', ('concrete', CONC))
    house = unary_union([Polygon(m['ring']) for m in masses]).buffer(0)

    segs = wall_segments(masses)
    if D.get('garage'):
        segs = plan_garage(b, masses, segs, D['garage']['doors'], rng)
    b.site = stairs.Site(b, house)
    plain_segs, plain_at = segs, D.get('door_at')
    if D.get('feature') and rec['kind'] == 'house':
        segs = plan_feature(b, D, masses, segs)
    free_segs = [s for s in segs if not s.get('feature')]
    door_seg, porch_at = pick_door(b, free_segs, masses) if D.get('door') else (None, None)
    if D.get('door') and len(free_segs) < len(segs):          # the large window must not drive the door off the street front
        first = pick_door(b, plain_segs, masses)
        street = lambda s: s is not None and s['n'] @ b.front_n > .7
        if street(first[0]) and not street(door_seg):
            for s in plain_segs:
                s.pop('feature', None)
            segs = free_segs = plain_segs
            D['door_at'], (door_seg, porch_at) = plain_at, first
    if D.get('door') and D.get('door_near'):   # the style built an entrance: the door goes on that wall, at that point
        q = np.array(D['door_near'], float)
        near = [s for s in free_segs if s['under'] is None and not s['hole'] and not s.get('garage') and s['L'] >= 1.9
                and LineString([s['p0'], s['p1']]).distance(Point(*q)) < .3 and door_room(b, s, masses[s['mass']]['z0'])]
        if near:
            door_seg = max(near, key=lambda s: s['L'])
            porch_at = clamp(float((q - door_seg['p0']) @ (door_seg['p1'] - door_seg['p0'])) / door_seg['L'] ** 2, 0, 1)
    raised = False
    if D.get('door'):
        ok = [s for s in free_segs if s['under'] is None and not s['hole'] and not s.get('garage') and s['L'] >= 1.9]
        for s in ok:
            s['g'] = b.site.g
        fits = lambda s, up: door_fits(masses[s['mass']], s, wall, D['door'], up)
        street = lambda s: s is not None and float(s['n'] @ b.front_n) > .7
        want = pick_door(b, free_segs, masses, anywhere=True)[0]
        none = door_seg is None or not fits(door_seg, False)
        if none or street(want) and not street(door_seg) and not door_room(b, want, masses[want['mass']]['z0']):
            # first the wall the house would use, then (only if it would have no door at all) any other
            order = [want] if want is not None else []
            if none:
                order += sorted((s for s in ok if s is not want), key=lambda s: (not street(s), -s['L']))
            for s in order:
                if any(s is o for o in ok) and (fits(s, False) or fits(s, True)):
                    raised = not fits(s, False)
                    door_seg, porch_at = s, None
                    break
    if raised and D.get('porch'):
        D['porch'] = dict(D['porch'], add=None)          # no new porch floor under the hill
    door_at = porch_at if porch_at is not None else D.get('door_at', .5)
    door_at = .5 if door_at == 'centre' else door_at
    back_seg = None
    if D.get('back_door'):
        c = [s for s in segs if s['under'] is None and not s['hole'] and s is not door_seg and not s.get('garage')
             and s['n'] @ b.front_n < -.6 and s['L'] >= 2.4 and door_room(b, s, masses[s['mass']]['z0'])]
        back_seg = max(c, key=lambda s: s['L']) if c else None

    decks = b.decks
    if not any(len(p) > 2 for p in rec.get('decks') or []):      # made up by the style: keep it off the walks
        decks = [q for q in (fit_outdoor(b, r, house) for r in decks) if q]

    plan = []                                   # one entry per facade call, shared by both lods
    for s in segs:
        M = masses[s['mass']]
        street = bool(s['n'] @ b.front_n > .7) and not s['hole']
        rules = dict(slot=wall[0], color=wall[1], base=None)
        rules.update(M['walls'])
        if street:
            rules.update(M['front'])
        rules['turns'] = s['turns']
        rules.pop('door', None)
        if s.get('feature'):
            rules.update(window=s['feature'], win_size=None, rhythm='even', bay=9., blank=0, shutters=False)
        z0, floors = M['z0'], [dict(f) for f in M['floors']]
        if s['under'] is not None:              # wall above a lower neighbour
            cut = s['under'] + .05
            if M['eave'] - cut < .3:
                continue
            z, keep = z0, []
            for f in floors:
                if z >= cut - .45:
                    keep.append(f)
                z += f['h']
            h = sum(f['h'] for f in keep)
            zlow = M['eave'] - h
            if keep and zlow - (s['under'] - .1) > .02:
                keep = [dict(h=zlow - (s['under'] - .1), use='blank')] + keep
            z0 = s['under'] - .1
            floors = keep or [dict(h=M['eave'] - z0, use='blank')]
            rules.update(corner_boards=None, belt=None, ground='same', shutters=rules.get('shutters'))
        ground_z = z0
        if s.get('garage'):
            z0 = .1
            d = (s['p1'] - s['p0']) / s['L']                     # on a slope the garage sits at its drive
            low = b.site.low([s['p0'] + d * u + s['n'] * .3 for u in (.3, s['L'] / 2, s['L'] - .3)])
            if z0 - low > stairs.STEP_UP:
                z0 = round(max(-1.35, low + .12), 3)
            w = W.Wall(None, None, s['p0'], s['p1'])
            w.g = b.site.g
            span = min(5.2, s['L'] - .6)                         # a drive needs only this much of the wall
            high = min(w.ground(.3 + u, .3 + u + span) for u in np.arange(0, max(.01, s['L'] - .6 - span) + .01, .4))
            if high > z0 + .15:                                  # uphill of the house: the drive is higher
                z0 = round(max(z0, min(high - .15, M['z0'] + floors[0]['h'] - 2.25)), 3)
            f0 = floors[0]
            floors = [dict(f0, h=f0['h'] + M['z0'] - z0, use='garage')] + floors[1:]
            rules.update(ground='garage', garages=D['garage']['doors'], margin=.3, shutters=False,
                         garage_door='', garage_door2='')      # no kit piece: detail.garage_door draws it
            ground_z = z0
        front = street
        if s is door_seg:
            rules.update(door=D['door'], door_at=door_at, raise_door=raised)
            front = True
        elif s is back_seg:
            rules.update(door=D['back_door'], door_at=.3 if rng.random() < .5 else .7)
            front = True
        roofed = M['roof']['kind'] != 'flat'
        high = M['roof']['kind'] == 'shed' and M['roof'].get('back') is not None and s['under'] is not None \
            and s['n'] @ unit(np.array(M['roof']['back'], float)) < -.5      # behind the ridge: its ends would peep out
        if M.get('frieze') and roofed and s['L'] > .8 and not high and (M['frieze'] == 'all' or not rake_end(M, s)):
            drop = M['roof'].get('overhang', .3) * math.tan(math.radians(M['roof'].get('pitch', 30))) * .45
            rules.setdefault('cornice', (.09, .17, 0, 'trim', min(.12, drop)))
        rules.update(ground_at=b.site.g, far_merge=rec['kind'] == 'house')
        seed = rng.getrandbits(32)
        if not street and not s.get('garage') and s['under'] is None and not s['hole'] and s['L'] >= 2.4 \
                and s is not back_seg and s is not door_seg and rules.get('window', 1) is not None \
                and M['roof']['kind'] in ('gable', 'gambrel', 'saltbox') and gable_end(M, s) \
                and not W.facade(Mesh(), [], s['p0'], s['p1'], z0, floors, rules, random.Random(seed), front=front,
                                 lod=1)['openings']:
            rules = dict(rules, blank=0)                         # an end wall is not left without a window
        if street and s['under'] is None and not s.get('garage') and s['L'] >= 2.4 and rules.get('window', 1) is not None:
            rules = no_blank_front(s, rules, z0, floors, seed, front)
        plan.append(dict(s=s, rules=rules, z0=z0, floors=floors, front=front, seed=seed, base=ground_z,
                         rake=M['roof']['kind'] != 'flat' and M.get('frieze') == 'all' and rake_end(M, s)))

    if rec['kind'] == 'house':
        decks = deck_doors(plan, decks, house, door_seg, door_at, back_seg, D.get('back_door') or 'door_half_glass')

    plain = rec['kind'] != 'large'
    shutter = period.shutter(b.look, wall[1])

    if rec['kind'] == 'house':
        outside_place(b, D, masses, house, plan, wall, [Polygon(q) for q in b.porches + list(decks)] + b.stairs)

    def build(lod, drop=0):
        """drop (far shell only): 1 no glass on non-front walls, 2 also no gable glass or porch underpinning"""
        m, pieces, infos = Mesh(b.id), [], []
        for p in plan:
            s = p['s']
            rules = p['rules']
            if drop and not p['front']:
                rules = dict(rules, window=None, door=None)
            if lod and plain:                    # a water table and a gable's frieze do not show from afar
                rules = dict(rules, base=None if rules.get('base') == WATER_TABLE else rules.get('base'),
                             cornice=None if p.get('rake') else rules.get('cornice'))
                if not p['front'] and s['L'] < 2.7:                    # nor the one window of a short return
                    rules['window'] = None
            first = len(m.f)
            info = W.facade(m, pieces, s['p0'], s['p1'], p['z0'], p['floors'], rules, random.Random(p['seed']),
                            front=p['front'], lod=lod)
            infos.append(info)
            if rules.get('shutters'):
                detail.shutters(m, first, shutter, False, lod)
            if s.get('garage'):
                garage_front(m, first, s, info, b.look, rules.get('color', wall[1]), lod)
            if s['under'] is None:              # foundation
                a, c = s['p0'], s['p1']
                m.poly([(*a, -1.5), (*c, -1.5), (*c, p['base']), (*a, p['base'])], found[0], found[1])
                bank(m, b.site.g, s, p['base'], masses[s['mass']]['eave'] - .05, found, lod)
        roofs = []
        for M in masses:
            R = dict(M['roof'])
            kind, pitch, over = R.pop('kind'), R.pop('pitch', 30), R.pop('overhang', .3)
            wcol = M['walls'].get('color', wall[1])
            joint = kind == 'shed' and R.get('back') is not None and ridge_joint(masses, M, R)
            if joint:
                R['high_over'] = .03
            first = len(m.f)
            if M.get('holes'):
                out = holed_flat(m, M, roof_fin, wall)
            else:
                out = roof(m, M['ring'], kind, M['eave'], pitch, over, roof_fin[0], roof_fin[1],
                           M['walls'].get('slot', wall[0]), wcol, lod=lod, **R)
                if joint:
                    shingle_step(m, first, -unit(np.array(R['back'], float)), (M['walls'].get('slot', wall[0]), wcol), roof_fin)
            roofs.append(out)
        seams(m, roofs, roof_fin, lod)
        if plain and not lod and period.gutters(b.look):
            detail.gutters(m, roofs)
        if not lod:
            for p in plan:
                s = p['s']
                M = masses[s['mass']]
                if M.get('returns') and roofs[s['mass']]['kind_used'] == 'gable' and s['under'] is None and not s['hole'] \
                        and s['L'] > 4 and rake_end(M, s):
                    F = W.Wall(None, None, s['p0'], s['p1'])
                    detail.returns(m, F, M['eave'], M['roof'].get('overhang', .3), roof_fin,
                                   [t > 1 for t in s['turns']])
        # gable windows
        gables = []
        for p in plan:
            s = p['s']
            M, R = masses[s['mass']], roofs[s['mass']]
            if R['kind_used'] not in ('gable', 'gambrel', 'saltbox') or s['L'] < 2.4 or s['hole'] or p['rules'].get('window', 1) is None:
                continue
            a, c = s['p0'], s['p1']
            d = c - a
            z = [R['z_at'](*(a + d * t - s['n'] * .06)) for t in (.08, .5, .92)]
            if None in z or z[1] - M['eave'] < 1.25 or z[1] < max(z[0], z[2]) + .5:
                continue
            if any(r is not R and (r['z_at'](*((a + c) / 2 + s['n'] * .12)) or -9) > M['eave'] + .45 for r in roofs):
                continue                                     # a wing's roof stands in front of it
            if any(o is not M and Polygon(o['ring']).contains(Point(*((a + c) / 2 + s['n'] * .3))) and o['eave'] > M['eave'] - 1
                   for o in masses):
                continue
            rules = dict(p['rules'])
            rules.pop('shutters', None)
            if drop >= 2 or drop and not p['front'] or abs(p.get('chimney', -9) - s['L'] / 2) < 1.6:
                continue
            W.gable_window(m, pieces, a, c, M['eave'], z[1] - .14, rules, lod=lod)
            gables.append(s)
            s['gable_window'] = True
        at = door_at
        for p, info in zip(plan, infos):
            if p['s'] is door_seg:
                for o in info['openings']:
                    if o['kind'] == 'door':
                        at = (o['u0'] + o['u1']) / 2 / door_seg['L']
                        break
        if not lod:
            b.site.reset()
        porch_geometry(m, pieces, b, D, masses, house, door_seg, at, lod, roof_fin, drop, plan, infos, decks)
        if D.get('shell'):
            D['shell'](m, lod)
        return m, pieces, infos, roofs

    far_first = build(1)
    if rec['kind'] == 'house' and cover(plan, masses, *far_first[2:]):
        far_first = build(1)
    near, pieces, infos, roofs = build(0)
    attach(near, pieces, b, D, masses, house, plan, infos, roofs, door_seg, back_seg, rng)
    far = Mesh(b.id)
    far_m, _, _, far_roofs = far_first
    budget = 350 if rec['kind'] != 'large' else 12000
    for drop in (1, 2):
        if far_m.tris <= budget and far_m.tris <= .4 * near.tris:
            break
        far_m = build(1, drop)[0]
    if D.get('pieces'):
        pieces += D['pieces']
    pieces = seat_dormers(pieces, roofs)                  # the style's guessed ones; the measured ones are all built
    log = []
    if D.get('lidar_dormers'):
        log = dormers.build(near, far_m, pieces, D['lidar_dormers'], R['parts'], masses, roofs, wall, roof_fin)
    if plain:
        furnish(near, far_m, pieces, b, masses, house, plan, infos, roofs, wall, D.get('lidar_dormers'))
    cores(far_m, pieces)
    cores(near, pieces)
    meta = dict(name=b.id, kind='shell', ground=0, id=b.id, origin=rec['origin'], scheme=int(D.get('scheme', 0)),
                pieces=pieces, ring=rec['ring'], front_n=[round(float(v), 4) for v in b.front_n], style=name,
                flights=b.site.flights, dormer_log=log)
    return near, far_m, meta


def holed_flat(m, M, roof_fin, wall):
    """Flat roof with courtyards: trapezoid bands plus a parapet on every ring."""
    poly = Polygon(M['ring'], M['holes']).buffer(0)
    top = M['eave']
    ys = sorted({y for r in [M['ring']] + M['holes'] for _, y in r})
    x0, _, x1, _ = poly.bounds
    for a, c in zip(ys, ys[1:]):
        for q in parts(poly.intersection(sbox(x0 - 1, a, x1 + 1, c)), .02):
            flat_poly(m, ccw_raw(q), top + .05, roof_fin[0] if roof_fin[0] == 'roof_membrane' else 'roof_membrane', '#55565a')
    ph = M['roof'].get('parapet', .6)
    wf = (M['walls'].get('slot', wall[0]), M['walls'].get('color', wall[1]))
    for ring in [M['ring']] + M['holes']:
        ring = [np.array(q, float) for q in ring]
        E = list(edges(ring))
        inner = []                                  # the parapet's inner line, mitred at every corner
        for j, (i, a, c, L, n) in enumerate(E):
            n0 = E[j - 1][4]
            v = (n0 + n) / max(.3, 1 + float(n0 @ n))
            inner.append(a - v * .25)
        for j, (i, a, c, L, n) in enumerate(E):
            a2, c2 = inner[j], inner[(j + 1) % len(E)]
            m.poly([(*a, top), (*c, top), (*c, top + ph), (*a, top + ph)], *wf)
            m.poly([(*c2, top), (*a2, top), (*a2, top + ph), (*c2, top + ph)], *wf)
            m.poly([(*a2, top + ph), (*a, top + ph), (*c, top + ph), (*c2, top + ph)], 'concrete', CONC)
    return dict(kind_used='flat', ridge_z=top + ph, z_at=lambda x, y: top + .05)


PROUD = .097                    # how far a foundation wall stands out: past corner boards, belts and painted trim


def bank(m, g, s, base, top, finish, lod):
    """Where the yard stands higher than the foundation, a plain wall of the foundation's stuff up to the ground line,
    proud of the siding, so that no board or window is left in the earth."""
    a, c, n, L = s['p0'], s['p1'], s['n'], s['L']
    d = (c - a) / L
    k = max(1, int(math.ceil(L / .75)))
    U = [L * i / k for i in range(k + 1)]
    H = [max(g(*(a + d * u + n * o)) for o in (.05, .35)) for u in U]
    if max(H) <= base + (.04 if not lod else .35):
        return
    keep = [0, k]                                   # the ground line with no more points than it needs
    stack = [(0, k)]
    while stack:
        i, j = stack.pop()
        if j - i < 2:
            continue
        off = [H[q] - (H[i] + (H[j] - H[i]) * (U[q] - U[i]) / (U[j] - U[i])) for q in range(i + 1, j)]
        q = max(range(len(off)), key=lambda q: abs(off[q]))
        if abs(off[q]) > (.07 if not lod else .3) or any(o > .07 for o in off):
            q += i + 1
            keep.append(q)
            stack += [(i, q), (q, j)]
    keep = sorted(set(keep))
    T = [max(base, min(top, H[i] + .12)) for i in keep]
    U = [U[i] for i in keep]
    mitred = [abs(t) > 1e-3 and L > .4 for t in s['turns']]
    ext = [PROUD * clamp(math.tan(t / 2), -1.5, 1.5) if on else .006      # 6 mm past a cut end: two ends never coincide
           for t, on in zip(s['turns'], mitred)]
    P = lambda u, z, o: (*(a + d * u + n * o), z)
    last = len(U) - 1
    U_out = [U[0] - ext[0]] + U[1:-1] + [U[-1] + ext[1]]
    for i in range(last):
        if max(T[i], T[i + 1]) <= base + 1e-3:
            continue
        u0, u1, v0, v1, t0, t1 = U[i], U[i + 1], U_out[i], U_out[i + 1], T[i], T[i + 1]
        m.poly([P(v0, -1.5, PROUD), P(v1, -1.5, PROUD), P(v1, t1, PROUD), P(v0, t0, PROUD)], *finish)
        if lod:
            continue
        m.poly([P(v0, t0, PROUD), P(v1, t1, PROUD), P(u1, t1, 0), P(u0, t0, 0)], 'concrete', CONC)
        if i == 0 and not mitred[0]:
            m.poly([P(v0, -1.5, 0), P(v0, -1.5, PROUD), P(v0, t0, PROUD), P(v0, t0, 0)], *finish)
        if i == last - 1 and not mitred[1]:
            m.poly([P(v1, -1.5, PROUD), P(v1, -1.5, 0), P(v1, t1, 0), P(v1, t1, PROUD)], *finish)


def ccw_raw(q):
    q = orient(q, 1.0)
    return list(q.exterior.coords)[:-1]


def box_ring(at, out, width, depth, gap=0.0):
    """Rectangle of the ground in front of `at`, running `depth` metres along the outward normal."""
    out = unit(out)
    d = np.array([-out[1], out[0]])
    a, b = at + out * gap, at + out * (gap + depth)
    return [tuple(a - d * width / 2), tuple(a + d * width / 2), tuple(b + d * width / 2), tuple(b - d * width / 2)]


def door_steps(m, pieces, b, at, out, height, kit, lod):
    """Steps down from a door or porch edge, centred on `at`, to the yard under it (stairs.py)."""
    if not lod:
        b.site.access(m, pieces, at, out, height, stairs.style_of(kit))


def fit_outdoor(b, ring, house):
    """A porch or deck the style made up (the record has none), cut back until it stays 0.6 m clear of roads and
    walks; None when less than 1.2 m of depth would be left."""
    if pavement.over(b.rec['origin'], ring) >= .6:
        return ring
    for dep in (2.2, 2.0, 1.8, 1.6, 1.4, 1.2):
        cut = parts(Polygon(ring).intersection(house.buffer(dep, join_style=2)), 1.5)
        if cut:
            q = ccw(cut[0])
            if pavement.over(b.rec['origin'], q) >= .6:
                return q
    return None


def porch_skirt(m, pieces, b, D, ring, house, deep, top, lod):
    """What closes the space under a porch floor, the New England way: stone under old stone-founded houses and large
    buildings, framed lattice under Victorians, farmhouses and bungalows, painted boards under the rest."""
    found = D.get('foundation', ('concrete', CONC))
    pick = zlib.crc32(b.id.encode()) % 5
    name = D.get('style_name')
    if b.rec['kind'] == 'large' or found[0] == 'stone' and pick < 3:
        skirt(m, ring, deep, top, 'stone', '#8a857c' if found[0] != 'stone' else found[1], skip=house, o=-.06)
        return
    if not (name in ('victorian', 'farmhouse') and pick < 4 or b.style == 'Bungalow' or pick == 0):
        skirt(m, ring, deep, top, 'board_batten', 'trim', skip=house, o=-.06)
        return
    skirt(m, ring, deep, top, 'paint', '#8f918c', skip=house, o=-.09)       # the shade seen through the lattice
    if lod:
        return
    for i, a, c, L, n in edges(ring):
        if L < .5 or house.distance(Point(*((a + c) / 2 + n * .1))) < .02:
            continue
        d = (c - a) / L
        k = max(1, round(L / 1.6))
        for j in range(k):
            p = a + d * L * (j + .5) / k - n * .06
            low = b.site.low([p + d * L * t / k + n * .06 for t in (-.5, 0, .5)])
            h = top - low + .04
            if h > .12:
                pieces.append(['lattice_skirt', round(float(p[0]), 3), round(float(p[1]), 3), round(float(top - h), 3),
                               round(math.atan2(d[1], d[0]), 5), round(L / k / 1.2, 3), round(float(h) / .6, 3)])


WATER_TABLE = ('paint', 'trim', .16)
STAND = 1.25                    # depth of the landing under a small portico


def front_entrance(b, D, masses, house, door_seg, plan, infos, covered):
    """-> (wall frame, door opening, kind, highest point it may reach) for the front door, or None: under a porch, on a
    deck, or where a window or the eave leaves no room. A portico whose landing would not fit becomes a hood."""
    info = next((i for p, i in zip(plan, infos) if p['s'] is door_seg), None)
    o = next((o for o in info['openings'] if o['kind'] == 'door'), None) if info else None
    kind = period.entrance(b.look, D.get('style_name'))
    if o is None or kind is None:
        return None
    F = W.Wall(None, None, door_seg['p0'], door_seg['p1'])
    uc = (o['u0'] + o['u1']) / 2
    at = Point(*F.pt(uc, 0, .5)[:2])
    if any(q.distance(at) < .7 for q in covered):
        return None
    if kind == 'portico':
        w = o['u1'] - o['u0'] + .62
        ring = box_ring(np.array(F.pt(uc, 0)[:2]), F.n, w, STAND, .02)
        if not b.site.clear([ring]) or pavement.over(b.rec['origin'], ring) < .6:
            kind = 'hood'
    reach = dict(frame=.2, pediment=.2, hood=.24, shed=.24).get(kind, .32)
    a, c = o['u0'] - reach, o['u1'] + reach
    if a < .05 or c > F.L - .05 or any(q is not o and q['u0'] < c and q['u1'] > a and q['z0'] < o['z1'] for q in info['openings']):
        return None
    top = min([masses[door_seg['mass']]['eave'] - .24] + [q['z0'] - .08 for q in info['openings']
                                                          if q['z0'] >= o['z1'] and q['u0'] < c and q['u1'] > a])
    return F, o, kind, top


def porch_stand(m, b, house, q, n, z, entry, found):
    """The landing under a small portico, on the ground under it. -> its depth"""
    ring = ccw(Polygon(box_ring(q, n, entry[1]['u1'] - entry[1]['u0'] + .74, STAND)))
    stuff = found if found[0] in ('stone', 'brick') else ('concrete', '#b5b2a9')
    skirt(m, ring, min(-.2, b.site.low(ring) - .2), z - .02, *stuff, skip=house)
    flat_poly(m, ring, z - .02, 'concrete' if stuff[0] != 'stone' else 'stone', '#aeaba2')
    b.site.taken.append(Polygon(ring))
    return STAND


def porch_geometry(m, pieces, b, D, masses, house, door_seg, door_at, lod, roof_fin, drop, plan, infos, decks):
    P = D.get('porch') or {}
    main = masses[0]
    z = b.found
    found = D.get('foundation', ('concrete', CONC))
    door_pt = None
    if door_seg is not None:
        door_pt = door_seg['p0'] + (door_seg['p1'] - door_seg['p0']) * door_at
    porches = [list(p) for p in b.porches]
    if not porches and P.get('add') and door_seg is not None:
        w, dep = P['add']
        d = (door_seg['p1'] - door_seg['p0']) / door_seg['L']
        w = min(w, door_seg['L'])
        c = door_seg['p0'] + d * clamp(door_at * door_seg['L'], w / 2, door_seg['L'] - w / 2)
        n = door_seg['n']
        porches = [ccw(Polygon([tuple(c - d * w / 2 + n * dep), tuple(c + d * w / 2 + n * dep),
                                tuple(c + d * w / 2), tuple(c - d * w / 2)]))]
    made_up = lambda key: not any(len(p) > 2 for p in b.rec.get(key) or [])
    if made_up('porches'):                           # no porch at all where even a shallow one would reach pavement
        porches = [q for q in (fit_outdoor(b, r, house) for r in porches) if q]
    all_porch = [Polygon(p) for p in porches]
    site = b.site
    dz = max(.12, z - .08)
    portico = door_seg is not None and D.get('canopy') == 'entry_portico'
    doors = []                                  # every door in the walls: (foot of the opening, outward, sill, main)
    for p, info in zip(plan, infos):
        s = p['s']
        for o in info['openings']:
            if o['kind'] == 'door':
                q = s['p0'] + (s['p1'] - s['p0']) / s['L'] * (o['u0'] + o['u1']) / 2
                doors.append((q, s['n'], o['z0'], s is door_seg, o['u1'] - o['u0']))
    entry = None
    if not lod and b.rec['kind'] == 'house' and door_seg is not None and not D.get('canopy'):
        entry = front_entrance(b, D, masses, house, door_seg, plan, infos, all_porch + [Polygon(p) for p in decks])
        D['entrance_built'] = entry and entry[2]
    if not lod:                                 # ways down first: rails and posts keep out of their way
        platforms = [(p, z) for p in porches] + [(p, dz) for p in decks]
        for s in b.stairs:                      # surveyed flights: straight down from whatever they serve
            c = s.centroid
            near = [(Polygon(p).distance(c), p, h) for p, h in platforms]
            near = min(near, key=lambda t: t[0], default=None)
            if near is None or near[0] > 2.5:
                continue
            ext = Polygon(near[1]).exterior
            q = np.array(ext.interpolate(ext.project(c)).coords[0])
            d = np.array(c.coords[0]) - q
            if Polygon(near[1]).contains(c):                    # surveyed inside the outline: it still goes out
                d = -d
            if np.linalg.norm(d) <= .05 or near[2] - site.g(*q) <= stairs.STEP_UP:
                continue
            f = site.plan(q, d, near[2], 'wood')
            if f and site.clear([f['ring']]) and all(Polygon(f['ring']).intersection(Polygon(p)).area < .2
                                                     for p, _ in platforms):
                site.build(m, pieces, f)
                site.tops.append(q)
        if b.rec['kind'] != 'house':            # large buildings draw their own entrances (largedress.py)
            doors = []
            if door_seg is not None and D.get('stoop') and not portico \
                    and not any(p.distance(Point(*door_pt)) < .6 for p in all_porch):
                site.access(m, pieces, door_pt, door_seg['n'], z, stairs.style_of(D['stoop']))
        for q, n, sill, front, wide in doors:
            on = next(((p, h) for p, h in platforms if Polygon(p).distance(Point(*(q + n * .3))) < .05), None)
            style = stairs.style_of(D.get('stoop'))
            if on:
                site.platform(m, pieces, on[0], on[1], q, n, 'wood' if style == 'stone' else style, wide)
            elif front and portico:
                continue
            elif front and entry and entry[2] == 'portico':
                site.access(m, pieces, q + n * porch_stand(m, b, house, q, n, sill, entry, found), n, sill, style, wide)
            else:
                site.access(m, pieces, q, n, sill, style if front else 'wood', wide)     # stone is for the front
    if entry:
        F, o, kind, top = entry
        F.m = m
        detail.entrance(m, F, o, kind, top, roof_fin, STAND)
    door_out = [door_pt + door_seg['n'] * k for k in (.5, 1.2, 1.9, 2.6)] if door_pt is not None else []
    for i, ring in enumerate(porches):
        poly = all_porch[i]
        pr = poly.representative_point()
        away = unit(np.array([pr.x, pr.y]) - np.array(house.exterior.interpolate(house.exterior.project(pr)).coords[0])
                    if hasattr(house, 'exterior') else b.front_n)
        deep = min(DEEP, site.low(ring) - .2)
        flat_poly(m, ring, z, 'wood', FLOOR)
        skirt(m, ring, z - .2, z, 'paint', 'trim', skip=house)
        if drop < 2:
            porch_skirt(m, pieces, b, D, ring, house, deep, z - .2, lod)
        eave = z + 2.35
        top_limit = main['eave'] - .02
        eave = min(eave, max(z + 2.1, top_limit - .2))
        rise = clamp(top_limit - eave, .12, .7)
        col = P.get('roof', roof_fin)
        roof(m, ring, 'shed', eave, P.get('pitch', 12), .15, col[0], col[1], 'paint', 'trim', back=tuple(away),
             max_rise=rise, lod=lod)
        flat_poly(m, ring, eave - .004, 'paint', 'trim', down=True)
        skirt(m, ring, eave - .2, eave - .004, 'paint', 'trim', skip=house, o=-.02)
        pts = [p for p in outdoor_points(ring, house, 2.7, .14)
               if not any(np.hypot(*(p - q)) < .75 for q in door_out + site.tops)]
        for p in pts:
            post_box(m, p[0], p[1], z, eave - .1, .04)
            if not lod:
                pieces.append([P.get('post', 'post_square'), round(float(p[0]), 3), round(float(p[1]), 3), z, 0.0, 1.0,
                               round((eave - .2 - z) / 2.4, 3)])
        if lod:
            continue
        if P.get('rail') and z > .3:
            rails(pieces, ring, house, z, site.tops, P['rail'])
        if P.get('frieze') and pts:
            for i_, a, c, L, n in edges(ring):
                if L < 1.2 or house.distance(Point(*((a + c) / 2))) < .3:
                    continue
                k = max(1, round((L - .3) / 1.2))
                d = (c - a) / L
                for j in range(k):
                    p = a + d * (.15 + (L - .3) * (j + .5) / k) - n * .14
                    pieces.append([P['frieze'], round(float(p[0]), 3), round(float(p[1]), 3), round(eave - .2, 3),
                                   round(math.atan2(d[1], d[0]), 5), round((L - .3) / k / 1.2, 3), 1.0])
    # decks
    for ring in decks:
        deep = min(DEEP, site.low(ring) - .2)
        flat_poly(m, ring, dz, 'wood', FLOOR)
        flat_poly(m, ring, dz - .18, 'wood', '#4a4640', down=True)
        skirt(m, ring, dz - .18, dz, 'wood', '#776f62', skip=house)
        for p in outdoor_points(ring, house, 2.6, .12):
            post_box(m, p[0], p[1], deep, dz - .18, .07, 'wood', '#776f62')
        if not lod and dz - site.low(ring) > .5:
            rails(pieces, ring, house, dz, site.tops, 'rail_straight')
    if lod and not portico:
        return
    # canopy or portico at the main door
    if door_seg is None or any(p.distance(Point(*door_pt)) < .6 for p in all_porch) \
            or any(Polygon(p).distance(Point(*door_pt)) < .5 for p in decks):
        return
    canopy = D.get('canopy')
    d = (door_seg['p1'] - door_seg['p0']) / door_seg['L']
    room = min(door_at, 1 - door_at) * door_seg['L']          # wall either side of the door
    n = door_seg['n']
    if canopy and room >= 2.45:
        reach = box_ring(door_pt, n, 4.9, 2.9 if canopy == 'entry_portico' else 2.45)
        if pavement.over(b.rec['origin'], reach) < .6:
            canopy = None
    if canopy and room >= 2.45:
        if canopy == 'entry_portico':                         # its granite platform sits on a plinth, steps in front
            q = [door_pt - d * 2.36, door_pt - d * 2.36 + n * 1.96, door_pt + d * 2.36 + n * 1.96, door_pt + d * 2.36]
            ring = ccw(Polygon(q))
            skirt(m, ring, min(DEEP, site.low(ring) - .2), z, 'stone', '#9d9a93', skip=house)
            flat_poly(m, ring, z - .004, 'stone', '#9d9a93')
            if not lod:
                pieces.append([canopy, *[round(float(v), 3) for v in door_pt], round(z, 3), round(yaw_of(n), 5), 1.0, 1.0])
                site.access(m, pieces, door_pt + n * 1.96, n, z, 'stone')
            return
        if not lod:
            pieces.append([canopy, *[round(float(v), 3) for v in door_pt], 0.0, round(yaw_of(n), 5), 1.0, 1.0])
            side = np.array([-n[1], n[0]])
            for k in (-2.15, 2.15):                           # footings under its posts where the yard falls away
                p = door_pt + n * 2.12 + side * k
                low = site.g(*p) - .15
                if low < -.2:
                    m.box(p[0] - .14, p[0] + .14, p[1] - .14, p[1] + .14, low, .02, 'concrete', CONC, skip='d')
    elif portico and not lod:                                 # no room for the portico: the door still needs steps
        site.access(m, pieces, door_pt, n, z, 'stone')


def hearth(stack):
    """Half the width of an outside chimney at its foot, with a hand's breadth to spare."""
    return stack['half'][0] + (.32 if stack['cap'] != 'chase' else 0) + .06


def outside_place(b, D, masses, house, plan, wall, busy):
    """Marks the end wall that carries the chimney on its outside, and keeps its windows off that stretch. Only where the
    style or the laser scan puts a single stack within 1.4 m of the end of the main roof and the yard is free there."""
    L = [c for c in D.get('chimneys') or [] if c.get('kit', 'chimney_brick') in ('chimney_brick', 'chimney_wide')]
    main = masses[0]
    if len(L) != 1 or len(D['chimneys']) != 1 or not period.outside(b.look) or main['roof']['kind'] not in ('gable', 'saltbox'):
        return
    ch, half = L[0], hearth(period.chimney(b.look, wall))
    P = np.array(main['ring'])
    for p in plan:
        s = p['s']
        if s['mass'] != 0 or s['under'] is not None or s['hole'] or s['L'] < 5 or s.get('garage') or p['rules'].get('door') \
                or not gable_end(main, s) or s['n'] @ b.front_n > .7:
            continue
        F = W.Wall(None, None, s['p0'], s['p1'])
        if ch.get('xy'):
            c = np.array(ch['xy'], float)
            if abs((c - F.p0) @ F.n) > 1.4:
                continue
            want = float((c - F.p0) @ F.d)
        else:
            t = P @ b.along
            if .12 < ch.get('at', .5) < .88 or (s['n'] @ b.along > 0) != (ch['at'] > .5):
                continue
            want = s['L'] / 2
        for du in sorted(np.arange(-1.5, 1.51, .25), key=abs):
            u = want + du
            if u - half < .5 or u + half > s['L'] - .5:
                continue
            pts = [np.array(F.pt(u + k, 0, .45)[:2]) for k in (-half, 0, half)]
            if any(house.contains(Point(*q)) for q in pts) or any(y.distance(Point(*q)) < .3 for y in busy for q in pts) \
                    or max(b.site.g(*q) for q in pts) > main['z0'] + .3:
                continue
            p['chimney'] = u
            p['rules'] = dict(p['rules'], keep_clear=[(u - half, u + half)])
            return


def cover(plan, masses, infos, roofs):
    """Keeps windows off the stretches of a wall that a lower wing's roof covers. -> anything changed?"""
    changed = False
    for p, info in zip(plan, infos):
        s, keep = p['s'], []
        if s['hole'] or s.get('garage'):
            continue
        d = (s['p1'] - s['p0']) / s['L']
        for o in info['openings']:
            if o['kind'] != 'window':
                continue
            zs = [r['z_at'](*(s['p0'] + d * u + s['n'] * .12)) for i, r in enumerate(roofs) if i != s['mass']
                  for u in (o['u0'] + .1, (o['u0'] + o['u1']) / 2, o['u1'] - .1)]
            top = max((z for z in zs if z is not None and z > o['z0'] + .04), default=None)
            if top is not None:
                keep.append((o['u0'] + .02, o['u1'] - .02, o['z0'] + .02, o['z1'] - .02))
        if keep:
            p['rules'] = dict(p['rules'], keep_clear=list(p['rules'].get('keep_clear') or []) + keep)
            changed = True
    return changed


def furnish(near, far, pieces, b, masses, house, plan, infos, roofs, wall, lidar_dormers=None):
    """Chimneys drawn by period in place of the kit's one, vents on the back slope, louvres in blank gables and cellar
    windows (detail.py). Kit rows of brick chimneys leave `pieces`; the metal flue stays a piece."""
    look, main, R = b.look, masses[0], roofs[0]
    yard = [Polygon(p) for p in b.porches + b.decks] + b.stairs + b.site.taken
    foot = [np.array(q[1:3], float) for q in pieces if not q[0].startswith(('win_', 'gable', 'chimney', 'sconce'))]
    stack = period.chimney(look, wall)
    rows = [q for q in pieces if q[0] in ('chimney_brick', 'chimney_wide')]
    pieces[:] = [q for q in pieces if q not in rows]
    tall = [np.array(q[1:3], float) for q in pieces if q[0].startswith(('chimney', 'dormer', 'skylight'))]
    tall += [np.array(q[:2], float) for q in (lidar_dormers or [])]
    def clear_of(c):
        """Two feet above every roof within ten feet, the rule of the building codes."""
        zs = [r['z_at'](c[0] + d * math.cos(t), c[1] + d * math.sin(t)) for r in roofs for d in (0, 1., 2., 3.)
              for t in np.arange(8) * math.pi / 4]
        return max((v for v in zs if v is not None), default=-9) + .6

    for q in rows:
        c, z, ax = np.array(q[1:3], float), q[3], np.array([math.cos(q[4]), math.sin(q[4])])
        top = z + 1.6 * q[6]
        at = next(((p['s'], p['chimney']) for p in plan if p.get('chimney')), None) if len(rows) == 1 else None
        if at:
            s, u = at
            F = W.Wall(None, None, s['p0'], s['p1'])
            half = hearth(stack)
            low = min(b.site.g(*F.pt(u + k, 0, .4)[:2]) for k in (-half, 0, half)) - .25
            top = max(top, (R['z_at'](*F.pt(u, 0, -.3)[:2]) or top - .8) + .75, clear_of(F.pt(u, 0, 0)))
            for m, lod in ((near, 0), (far, 1)):
                detail.outside_chimney(m, F, u, low, b.found + 2.1, top, stack, lod)
            tall.append(np.array(F.pt(u, 0, 0)[:2]))
        else:
            top = max(top, clear_of(c))
            detail.chimney(near, c, ax, z, top, stack, 0)
            detail.chimney(far, c, ax, z, top, stack, 1)
            tall.append(c)
    if b.rec['kind'] != 'house':
        return
    if R['kind_used'] in ('gable', 'hip', 'saltbox', 'gambrel') and main['roof'].get('axis') is not None or R['kind_used'] == 'gable':
        i, a, c, L, n = max(edges(main['ring']), key=lambda e: e[3])
        ax = unit(np.array(main['roof']['axis'], float)) if main['roof'].get('axis') is not None else (c - a) / L
        back = np.array([-ax[1], ax[0]])
        back = back if back @ b.front_n < 0 else -back
        detail.roof_vents(near, look, main['ring'], ax, back, roofs, tall)
    kind = 'triangle' if look.rng('louvre').random() < .5 else 'box'
    for p, info in zip(plan, infos):
        s = p['s']
        M, Rr = masses[s['mass']], roofs[s['mass']]
        if s['hole'] or s['L'] < 2.4:
            continue
        F = W.Wall(near, None, s['p0'], s['p1'])
        F.g = b.site.g
        if s['under'] is None and not s.get('garage'):
            clear = lambda q: not any(y.distance(Point(*q)) < .2 for y in yard) and not any(math.hypot(q[0] - f[0], q[1] - f[1]) < .9 for f in foot)
            detail.cellar_windows(near, F, p['base'], info['openings'], clear, period.cellar(look))
        if Rr['kind_used'] == 'gable' and gable_end(M, s) and not s.get('gable_window') and not p.get('chimney'):
            zp = Rr['z_at'](*F.pt(s['L'] / 2, 0, -.06)[:2])
            room = (zp or 0) - .14 - M['eave']
            if room >= .75 and not any(r is not Rr and (r['z_at'](*F.pt(s['L'] / 2, 0, .1)[:2]) or -9) > M['eave'] + .1 for r in roofs):
                detail.gable_vent(near, F, s['L'] / 2, M['eave'], room, s['L'] / 2, kind if room < 1.9 else 'box')


def cores(m, pieces):
    """Thin solids inside chimney pieces so they do not vanish with the pieces."""
    for k, x, y, z, yaw, sx, sz in pieces:
        if k.startswith('chimney'):
            h = dict(chimney_brick=(.2, 1.5), chimney_wide=(.3, 1.5), chimney_metal=(.1, 1.0)).get(k, (.15, 1.0))
            col = ('metal', '#8b9094') if k == 'chimney_metal' else ('brick', '#8f4a3b')
            m.box(x - h[0], x + h[0], y - h[0], y + h[0], z - .4, z + h[1] * sz, col[0], col[1], skip='d')


def attach(m, pieces, b, D, masses, house, plan, infos, roofs, door_seg, back_seg, rng):
    """Chimneys, dormers, rooftop units, wall-foot extras, downspouts."""
    main, R = masses[0], roofs[0]
    P = np.array(main['ring'])
    # ridge axis of the main mass: longest edge direction
    i, a, c, L, n = max(edges(main['ring']), key=lambda e: e[3])
    ax = (c - a) / L
    if ax @ b.along < 0:
        ax = -ax
    ay = np.array([-ax[1], ax[0]])
    u, v = P @ ax, P @ ay
    mpoly = Polygon(main['ring'])
    for ch in D.get('chimneys') or []:
        uu = u.min() + (u.max() - u.min()) * ch.get('at', .5)
        uu = clamp(uu, u.min() + .7, u.max() - .7)
        vv = (v.min() + v.max()) / 2 + ch.get('side', 0) * (v.max() - v.min()) / 2
        p = ax * uu + ay * vv
        if ch.get('xy'):                                    # seen by the lidar
            p = np.array(ch['xy'], float)
        elif not mpoly.contains(Point(*p)):
            p = np.array(mpoly.representative_point().coords[0])
        if any(q[0].startswith('chimney') and math.hypot(q[1] - p[0], q[2] - p[1]) < 1.6 for q in pieces):
            continue
        z = R['z_at'](*p)
        if ch.get('xy'):
            z = max((v for v in (r['z_at'](*p) for r in roofs) if v is not None), default=None)
        if z is not None:
            top = max(R['ridge_z'] + .45 - z, 1.6) if ch.get('kit', 'chimney_brick') != 'chimney_metal' else 1.3
            sz = clamp(top / 1.6, .85, 1.7)
            pieces.append([ch.get('kit', 'chimney_brick'), round(float(p[0]), 3), round(float(p[1]), 3), round(z, 3),
                           round(math.atan2(ax[1], ax[0]), 5), 1.0, round(sz, 3)])
    dm = D.get('dormers')
    if dm and main['roof']['kind'] in ('gable', 'hip', 'saltbox') and main['roof'].get('pitch', 0) >= 33:
        fs = [p for p in plan if p['s']['mass'] == 0 and p['s']['n'] @ b.front_n > .7 and p['s']['L'] >= 6]
        if fs:
            s = max(fs, key=lambda p: p['s']['L'])['s']
            d = (s['p1'] - s['p0']) / s['L']
            k = min(dm.get('count', 2), int((s['L'] - 1.5) / 2.6))
            for j in range(max(0, k)):
                q = s['p0'] + d * s['L'] * (j + 1) / (k + 1) if k > 1 else s['p0'] + d * s['L'] / 2
                q = q - s['n'] * .7
                z = R['z_at'](*q)
                if z is not None and z + 1.9 < R['ridge_z'] + .25:
                    pieces.append([dm.get('kit', 'dormer_gable'), round(float(q[0]), 3), round(float(q[1]), 3), round(z - .03, 3),
                                   round(yaw_of(s['n']), 5), 1.0, 1.0])
    for mi, (M, Rr) in enumerate(zip(masses, roofs)):
        if M['roof']['kind'] != 'flat' or not D.get('rooftop'):
            continue
        poly = Polygon(M['ring'], M.get('holes') or [])
        inner = poly.buffer(-3.2)
        if inner.is_empty:
            continue
        x0, y0, x1, y1 = inner.bounds
        used = []
        for kit, count in D['rooftop']:
            for _ in range(count):
                for _try in range(30):
                    p = np.array([rng.uniform(x0, x1), rng.uniform(y0, y1)])
                    if inner.contains(Point(*p)) and all(np.hypot(*(p - q)) > 6 for q in used):
                        used.append(p)
                        z = Rr['z_at'](*p)
                        if z is not None:
                            pieces.append([kit, round(float(p[0]), 3), round(float(p[1]), 3), round(z, 3),
                                           round(math.atan2(ax[1], ax[0]), 5), 1.0, 1.0])
                        break

    # wall pieces: keep clear of openings, porches, decks, stairs and each other
    block = [Polygon(p) for p in b.porches + b.decks] + b.stairs + b.site.taken
    taken = []
    for k, x, y, z, *_ in pieces:
        if k.startswith(('steps', 'entry')):
            block.append(Point(x, y).buffer(.9 if k.startswith('steps') else 2.6))

    def free(p, info, u0, u1, z0, z1, pt):
        if any(o['u0'] < u1 + .05 and o['u1'] > u0 - .05 and o['z0'] < z1 and o['z1'] > z0 for o in info['openings']):
            return False
        if any(q.distance(Point(*pt)) < .45 for q in block):
            return False
        return all(np.hypot(*(pt - q)) > .8 for q in taken)

    ground = [(p, i) for p, i in zip(plan, infos) if p['s']['under'] is None and not p['s']['hole'] and p['s']['L'] > 1.5]
    z0_of = {id(p['s']): p['z0'] for p, _ in ground}
    decked = [Polygon(p) for p in b.porches + b.decks]
    stepped = [(row[1], row[2]) for row in pieces + (D.get('pieces') or []) if row[0].startswith('steps')]
    for e in D.get('extras') or []:
        kit = e['kit']
        info_k = W.kit(kit)
        half = info_k['half'] if info_k else .3
        kz = e.get('z', 0.0)
        lo_z, hi_z = kz + (info_k['z0'] if info_k else 0), kz + (info_k['z1'] if info_k else 1)
        if kit == 'electric_meter':
            lo_z = 1.4
        reach = dict(bulkhead_door=1.0, ac_condenser=.45).get(kit, .3)      # where it meets the yard
        want = dict(front=b.front_n, back=-b.front_n, side=b.along * (1 if rng.random() < .5 else -1))[e.get('edge', 'side')]
        cand = sorted(ground, key=lambda t: (-round(float(t[0]['s']['n'] @ want), 1), -t[0]['s']['L']))
        placed = False
        for p, info in cand:
            s = p['s']
            if s['n'] @ want < -.3 or s['L'] < 2 * half + .6:
                continue
            d = (s['p1'] - s['p0']) / s['L']
            near = e.get('near', .2)
            for t in sorted(np.linspace(0, 1, 33), key=lambda t: abs(t - near)):
                uu = half + .25 + (s['L'] - 2 * half - .5) * t
                pt = s['p0'] + d * uu + s['n'] * .35
                q = s['p0'] + d * uu
                g = b.site.g(*(q + s['n'] * reach))
                if house.contains(Point(*pt)) or not free(p, info, uu - half, uu + half, lo_z + g, hi_z + g, pt):
                    continue
                foot = dict(bulkhead_door=(.75, 1.7), ac_condenser=(.48, .92)).get(kit)
                if foot:                                     # clear of the steps, and seated on the ground
                    w, deep = foot
                    ring = [tuple(q + d * i * w + s['n'] * j) for i, j in ((-1, .02), (-1, deep), (1, deep), (1, .02))]
                    wide = Polygon(ring).buffer(.2, join_style=2)
                    if any(wide.intersection(t).area > .02 for t in b.site.taken + decked) \
                            or any(wide.distance(Point(*p)) < .55 for p in stepped):
                        continue
                    under = [b.site.g(*(q + d * i * w + s['n'] * j)) for i in (-1, 0, 1) for j in (.05, deep / 2, deep)]
                    lo, high = min(under), max(under)
                    if high - lo > .45 or high > z0_of[id(s)] + .9:     # too steep, or the wall here is all in the yard
                        continue
                    g = high - .03                           # top of the slope under it; a footing carries the rest
                    low = lo - .15
                    if g - lo > .03:
                        for e, f in zip(ring, ring[1:]):
                            m.poly([(*e, low), (*f, low), (*f, g + .02), (*e, g + .02)], 'concrete', CONC)
                if kit.startswith(('dock_', 'door_', 'service_', 'barn_')):
                    across = [b.site.g(*(q + d * u + s['n'] * .12)) for u in (-half, 0, half)]
                    if max(across) - min(across) > .4:       # a door needs a level sill
                        continue
                    g = max(across)
                taken.append(pt)
                pieces.append([kit, round(float(q[0]), 3), round(float(q[1]), 3), round(kz + g, 3), round(yaw_of(s['n']), 5), 1.0, 1.0])
                placed = True
                break
            if placed:
                break
    if D.get('downspouts', True):
        count = 0
        for p, info in sorted(ground, key=lambda t: -t[0]['s']['L']):
            s = p['s']
            M = masses[s['mass']]
            if count >= 2 or s['L'] < 4 or M['roof']['kind'] != 'gable' and M['roof']['kind'] != 'hip':
                continue
            d = (s['p1'] - s['p0']) / s['L']
            mid = (s['p0'] + s['p1']) / 2 - s['n'] * .1
            za = roofs[s['mass']]['z_at'](*mid)
            if za is None or za - M['eave'] > .7:        # gable end, no gutter
                continue
            end = count % 2
            uu = .22 if end == 0 else s['L'] - .22
            if s['turns'][end] <= .3 or not free(p, info, uu - .05, uu + .05, .3, M['eave'], s['p0'] + d * uu + s['n'] * .15):
                continue
            q = s['p0'] + d * uu + s['n'] * .02
            kit, nom = ('downspout_1st', 2.6) if M['eave'] < 3.9 else ('downspout_2st', 5.2)
            g = min(0.0, b.site.g(*(q + s['n'] * .1)))
            pieces.append([kit, round(float(q[0]), 3), round(float(q[1]), 3), round(g, 3), round(yaw_of(s['n']), 5), 1.0,
                           round((M['eave'] - .15 - g) / nom, 3)])
            count += 1
    if door_seg is not None:                              # porch lamp beside the door
        for p, info in zip(plan, infos):
            if p['s'] is not door_seg:
                continue
            doors = [o for o in info['openings'] if o['kind'] == 'door']
            if doors:
                o = doors[0]
                d = (door_seg['p1'] - door_seg['p0']) / door_seg['L']
                wide = .14 + (.2 if D.get('entrance_built') in ('frame', 'pediment') else 0)
                for uu in (o['u1'] + wide, o['u0'] - wide):
                    if .1 < uu < door_seg['L'] - .1 and not any(
                            q is not o and q['u0'] < uu + .08 and q['u1'] > uu - .08 and q['z0'] < o['z0'] + 2.0 and q['z1'] > o['z0'] + 1.6
                            for q in info['openings']):
                        q = door_seg['p0'] + d * uu
                        pieces.append(['sconce', round(float(q[0]), 3), round(float(q[1]), 3), round(o['z0'] + 1.65, 3),
                                       round(yaw_of(door_seg['n']), 5), 1.0, 1.0])
                        break


# ---------------------------------------------------------------- command line

def compile_to(rec, outdir):
    t = time.time()
    near, far, meta = compile_record(rec)
    path = f'{outdir}/{rec["id"]}.npz'
    save(path, [near, far], meta)
    return dict(id=rec['id'], style=meta['style'], kind=rec['kind'], lod0=near.tris, lod1=far.tris,
                pieces=len(meta['pieces']), ms=1000 * (time.time() - t), path=path)


def main(argv):
    recs = json.load(open(G + '/records/buildings.json'))
    outdir = G + '/out/shells'
    quiet = False
    shard = None
    chosen = []
    args = list(argv)
    by = {r['id']: r for r in recs}
    while args:
        a = args.pop(0)
        if a == '--out':
            outdir = os.path.abspath(args.pop(0))
        elif a == '--no-lidar':
            global USE_LIDAR
            USE_LIDAR = False
        elif a == '-q':
            quiet = True
        elif a == '--shard':
            shard = tuple(map(int, args.pop(0).split('/')))
        elif a == '--all':
            chosen += recs
        elif a == '--sample':
            n = int(args.pop(0))
            pool = [r for r in recs if not r['protected']]
            random.Random(1).shuffle(pool)
            chosen += pool[:n]
        elif a == '--cell':
            i, j = map(int, args.pop(0).split(','))
            chosen += [r for r in recs if (math.floor(r['origin'][0] / 144), math.floor(r['origin'][1] / 144)) == (i, j)]
        else:
            chosen.append(by[a])
    chosen = [r for r in chosen if not r['protected']]
    period.index(recs)
    if shard:
        chosen = chosen[shard[0]::shard[1]]
    done, failed = [], []
    t0 = time.time()
    for r in chosen:
        try:
            done.append(compile_to(r, outdir))
        except Exception as e:
            failed.append((r['id'], repr(e)))
            if len(failed) < 6:
                import traceback
                traceback.print_exc()
    if not quiet and len(done) <= 80:
        for d in done:
            print(f"{d['id']:>22} {d['kind']:<11} {d['style']:<13} lod0 {d['lod0']:>6} lod1 {d['lod1']:>5} pieces {d['pieces']:>4} {d['ms']:6.0f} ms")
    if done:
        ms = np.array([d['ms'] for d in done])
        h = [d for d in done if d['kind'] == 'house']
        print(f'{len(done)} shells, {len(failed)} failed, {time.time() - t0:.1f} s total; ms per building median {np.median(ms):.0f} max {ms.max():.0f}')
        if h:
            print(f"houses: lod0 max {max(d['lod0'] for d in h)} ({sum(d['lod0'] > 1500 for d in h)} over 1500), "
                  f"lod1 max {max(d['lod1'] for d in h)} ({sum(d['lod1'] > 350 for d in h)} over 350), "
                  f"lod1>40% {sum(d['lod1'] > .4 * d['lod0'] for d in done)} of {len(done)}")
    for f in failed[:20]:
        print('FAILED', *f)
    return done, failed


if __name__ == '__main__':
    sys.exit(bool(main(sys.argv[1:])[1]))
