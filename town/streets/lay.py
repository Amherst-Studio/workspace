"""Streets, sidewalks, curbs, driveways, aprons and front walks.   -> out/cache/lay.pkl       town/geo/run.sh py ../streets/lay.py       (some minutes, one process: every drive must know the ones before it)
What is taken from a record says so (src 'recorded'), what follows from type of street, houses and distance says 'inferred', a drive or walk of which nothing is known 'invented'."""
import time
from base import *
B = cached('base', make); Z = Scan(); H = B['homes']; RD = Tree(B['road']); BL = Tree([r[1] for r in B['rec']]); WA = Tree(B['water']); SITE = Tree(B['site']); PROT = Tree(B['prot']); DN = unary_union(DONE); UN = Tree([p for p in B['unpaved'] if p.area > 1])
R1 = [r for r in B['roads'] if r['type'] >= 1]; RT = shapely.STRtree([r['line'] for r in R1]); HT = shapely.STRtree([h['g'] for h in H]); R0 = [r for r in B['roads'] if r['type'] == 0]
def half(r, d): return float(np.interp(d, np.linspace(0, r['line'].length, len(r['w'])), r['w']))
def smooth(l, tol=.12, r=0):
    """A drawn line made calm: without shivers, corners rounded."""
    l = l.simplify(tol); c = list(l.coords)
    for _ in range(r):
        if len(c) < 3: break
        q = [c[0]]
        for a, b in zip(c, c[1:]): d = math.dist(a, b); k = min(.25, 1.2 / max(d, .01)) if d else .25; q += [(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k), (b[0] - (b[0] - a[0]) * k, b[1] - (b[1] - a[1]) * k)]
        c = q[:1] + q[2:-1] + [c[-1]]
    return LineString(c)
def bend(l, r=2.):
    """Corners of a line replaced by arcs of about r."""
    c = list(l.coords); out = [c[0]]
    for a, b, d in zip(c, c[1:], c[2:]):
        u, v = math.dist(a, b), math.dist(b, d); k = min(r, u * .48, v * .48)
        if k < .05: out.append(b); continue
        p = (b[0] + (a[0] - b[0]) * k / u, b[1] + (a[1] - b[1]) * k / u); q = (b[0] + (d[0] - b[0]) * k / v, b[1] + (d[1] - b[1]) * k / v); out += [((1 - t) ** 2 * p[0] + 2 * t * (1 - t) * b[0] + t * t * q[0], (1 - t) ** 2 * p[1] + 2 * t * (1 - t) * b[1] + t * t * q[1]) for t in np.linspace(0, 1, 6)]
    return LineString(out + [c[-1]])
def calm(g, r=.3, tol=.06):
    """The outline of a surveyed surface: teeth and notches under 2r gone, straight again."""
    return g.buffer(-r, join_style=2).buffer(2 * r, join_style=2, mitre_limit=2).buffer(-r, join_style=2, mitre_limit=2).simplify(tol)
# ------------------------------------------------------------ 1. the table of streets
def streets():
    """Every street in pieces of about 40 m, both sides: homes, sidewalk, strip, curb, and where each word comes from."""
    M = [m for m in load('massdot')]; ML = [LineString(pairs(m[7])) for m in M]; MT = shapely.STRtree(ML); S = load('survey'); O = load('osm')
    CL = [(LineString(pairs(l)), k) for k, l in S['walkline'] if k in ('BITUMINOUS', 'CONCRETE', 'BRICK')]; WP = Tree([poly(k[1]) for k in S['walk'] if k[0] in ('BITUMINOUS', 'CONCRETE', 'BRICK')]); OS = [(LineString(pairs(o[3])), {'asphalt': 'BITUMINOUS'}.get(o[1], 'CONCRETE' if o[1] and 'concrete' in o[1] else None)) for o in O if o[0] == 'walk']
    TG = [(LineString(pairs(o[3])), o[2]) for o in O if o[2]]; TT = shapely.STRtree([t[0] for t in TG]); known = Tree([l for l, _ in CL]); W = []
    for l, k in CL:
        if l.length < 1.5: continue
        q = [WP.g[i] for i in WP.t.query(l, 'intersects')]; w = 1.5
        if q:                                                                                                          # width: the surface divided by the line, to the usual sizes
            a = [p for t in np.linspace(.1, .9, 7) for p in [l.interpolate(t, normalized=True)]]; v = []
            for p in a:
                d = l.project(p); e, f = l.interpolate(max(0, d - .3)), l.interpolate(min(l.length, d + .3)); h = heading(e.x, e.y, f.x, f.y); c = unary_union(q).intersection(LineString([turn(p.x, p.y, h, -3, 0), turn(p.x, p.y, h, 3, 0)])); v += [x.length for x in lines(c) if x.distance(p) < .3]
            w = float(np.median(v)) if v else 1.5
        W.append([l, min((1.2, 1.5, 1.8, 2.1, 2.4, 3.0), key=lambda s: abs(s - w)), 'asphalt' if k == 'BITUMINOUS' else k.lower(), 'survey 2009'])
    for l, k in OS:                                                                                                    # sidewalks drawn since, and all of Hadley
        for q in lines(l.difference(known.union(l, 6.).buffer(5.)) if known.near(l, 6.) else l):
            if q.length > 6: W.append([q, 1.5, 'asphalt' if k == 'BITUMINOUS' else 'concrete' if k else None, 'OpenStreetMap'])
    WT = shapely.STRtree([w[0] for w in W]); rows = []
    for ri, r in enumerate(R1):
        l = r['line']; n = max(1, round(l.length / 40))
        for i in range(n):
            a, b = l.length * i / n, l.length * (i + 1) / n; q = substring(l, a, b); c = l.interpolate((a + b) / 2)
            if not q.intersects(ALLBOX) or DN.contains(c): continue
            e, f = l.interpolate(max(0, (a + b) / 2 - 2)), l.interpolate(min(l.length, (a + b) / 2 + 2)); h = heading(e.x, e.y, f.x, f.y); hw = half(r, (a + b) / 2)
            md = None; bd = 9.
            for j in MT.query(c, 'dwithin', 9.):
                d = ML[j].project(c); e, f = ML[j].interpolate(max(0, d - 2)), ML[j].interpolate(min(ML[j].length, d + 2)); t = (heading(e.x, e.y, f.x, f.y) - h) % 360
                if min(t % 180, 180 - t % 180) < 30 and ML[j].distance(c) < bd: bd = ML[j].distance(c); md = (M[j], abs(t - 180) < 90)
            tag = next((TG[j][1] for j in TT.query(c, 'dwithin', 4.)), None); homes = sum(1 for j in HT.query(q, 'dwithin', 45.)); dens = homes / (b - a) * 100; D_ = math.dist((c.x, c.y), CENTRE)
            for s in (1, -1):
                band = LineString([turn(*q.interpolate(t, normalized=True).coords[0], heading(*q.interpolate(max(0, t - .02), normalized=True).coords[0], *q.interpolate(min(1, t + .02), normalized=True).coords[0]), s * (hw + 3.6), 0) for t in np.linspace(.08, .92, 6)]).buffer(3.5, cap_style=2); have = [(W[j], W[j][0].intersection(band).length) for j in WT.query(band, 'intersects')]; have = [v for v in have if v[1] > 4]; cov = sum(v[1] for v in have) / (b - a) / .84
                mw = None if md is None else (md[0][5] if (s == 1) != md[1] else md[0][4]); mc = None if md is None or md[0][3] is None else md[0][3] in (3, 5) or md[0][3] == ((2 if s == 1 else 1) if not md[1] else (1 if s == 1 else 2))
                side = {1: 'right', -1: 'left'}[s]; row = dict(road=ri, a=a, b=b, s=s, h=hw, homes=dens, dist=D_, type=r['type'], name=r['name'])
                if cov > .45: v = max(have, key=lambda v: v[1])[0]; row.update(walk=v[1], mat=v[2], line=1, src='recorded: ' + v[3])
                elif mw and mw > 0: row.update(walk=min(2.4, max(1.2, round(mw * .3048 / .3) * .3)), mat=None, line=0, src='recorded: MassDOT')
                elif tag and any(v in ('both', side, 'yes') for k, v in tag.items() if k in ('sidewalk', 'sidewalk:both', 'sidewalk:' + side)): row.update(walk=1.5, mat=None, line=0, src='recorded: OpenStreetMap')
                elif md is not None and mw == 0 or (S and c.y < 11000 and WP.dist(c) < 400 and D_ < 9000 and r['name'] and md is not None): row.update(walk=0, mat=None, line=0, src='recorded: none')
                else: ok = dens > 9 and D_ < 3000 and r['type'] >= 1 and s == 1 and bool(r['name']); row.update(walk=1.5 if ok else 0, mat=None, line=0, src='inferred')
                row['mat'] = row['mat'] or ('concrete' if D_ < 1500 or r['type'] >= 3 else 'asphalt')
                if mc is None: k = row['walk'] > 0 or dens > 7; row['csrc'] = 'inferred'
                else: k = mc; row['csrc'] = 'recorded'
                row['curb'] = (None if not k else 'granite' if D_ < 1700 or r['type'] >= 3 or row['walk'] and row['mat'] == 'concrete' else 'berm' if r['type'] == 1 or row['mat'] == 'asphalt' else 'concrete'); rows.append(row)
    # single pieces that differ from both neighbours follow them
    by = {}
    for k, r in enumerate(rows): by.setdefault((r['road'], r['s']), []).append(r)
    for v in by.values():
        for p, q, n in zip(v, v[1:], v[2:]):
            if p['curb'] == n['curb'] != q['curb'] and q['csrc'] == 'inferred': q['curb'] = p['curb']
            if not q['line'] and p['walk'] and n['walk'] and not q['walk'] and q['src'] == 'inferred': q.update(walk=p['walk'], mat=p['mat'])
    return W, rows
ALLBOX = box(-8800, -5700, 4600, 11800)
def sidewalks(W, rows):
    """Clean bands along the lines; where only the width is on record, a band beside the road behind a grass strip."""
    out = []; hard = lambda g: unary_union([RD.union(g, .3).buffer(.12), BL.union(g, .5).buffer(.25), WA.union(g, .5), PROT.union(g, 1.2).buffer(1.05), DN])
    for l, w, m, src in W:
        if DN.contains(l) or not any(True for _ in RT.query(l, 'dwithin', 16.)): continue                              # beside streets; paths across open land stay as the game has them
        r = R1[RT.query_nearest(l.interpolate(.5, normalized=True))[0]]; near = l.interpolate(.5, normalized=True); m = m or ('concrete' if math.dist((near.x, near.y), CENTRE) < 1500 or r['type'] >= 3 else 'asphalt')
        out.append([smooth(l, .2, 2), w, m, 'recorded', src])
    have = Tree([o[0] for o in out]); by = {}
    for r in rows:
        if r['walk'] and not r['line']: by.setdefault((r['road'], r['s'], r['walk'], r['mat'], r['src']), []).append((r['a'], r['b'], r['h']))
    for (ri, s, w, m, src), v in by.items():
        v.sort(); runs = []
        for a, b, h in v:
            if runs and a - runs[-1][1] < 1: runs[-1][1] = b; runs[-1][2] = max(h, runs[-1][2])
            else: runs.append([a, b, h])
        for a, b, h in runs:
            q = substring(R1[ri]['line'], a, b); strip = 1.4 if R1[ri]['type'] < 3 else 1.8; l = q.simplify(.1).offset_curve(-s * (h + strip + w / 2), join_style=1)
            for p in lines(l):
                if p.is_empty or p.length < 8: continue
                p = p.difference(have.union(p, 4.).buffer(4.)) if have.hit(p, 4.) else p
                for u in lines(p.difference(RD.union(p, 1).buffer(.9 + w / 2))):
                    if u.length > 10: out.append([smooth(u, .15, 1), w, m, 'recorded' if src[:8] == 'recorded' else 'inferred', src])
    res = []
    for l, w, m, k, src in out:
        g = l.buffer(w / 2, cap_style=2, join_style=1, quad_segs=6); e = []
        for c in (l.coords[0], l.coords[-1]):                                                                          # ends meet the next line, or the road
            p = Point(c); d = RD.dist(p); 
            if .05 < d < 2.6 and l.length > 3: q = nearest_points(p, RD.near(p, 3)[0] if len(RD.near(p, 3)) == 1 else RD.union(p, 3))[1]; e.append(LineString([p, (p.x + (q.x - p.x) * (d + .3) / d, p.y + (q.y - p.y) * (d + .3) / d)]).buffer(w / 2, cap_style=2))
            e.append(p.buffer(w / 2, quad_segs=6))
        g = unary_union([g] + e).difference(hard(g)).buffer(-.1).buffer(.1)
        for p in parts(g):
            if p.area > 2.5: res.append((p, m, k, l, w, src))
    t = shapely.STRtree([r[0] for r in res]); o = []                                                                   # no ground is paved twice
    for a, r in enumerate(res):
        q = [res[j][0] for j in t.query(r[0], 'intersects') if j < a]; g = r[0].difference(unary_union(q)).buffer(-.05).buffer(.05) if q else r[0]; o += [(p, *r[1:]) for p in parts(g) if p.area > .6]
    return o
if __name__ == '__main__':
    t = time.time(); f = D + '/out/cache/street.pkl'; os.path.exists(f) and os.remove(f); W, rows = cached('rows', streets); print('rows', len(rows), f'{time.time() - t:.0f} s'); SW = cached('street', lambda: (rows, sidewalks(W, rows)))[1]
    from collections import Counter; L = lambda k: {a: round(b / 1000, 1) for a, b in Counter({}).items()}
    c = Counter(); [c.update({(r['src'], r['curb']): (r['b'] - r['a']) / 1000}) for r in rows]; print({k: round(v, 1) for k, v in c.items()}); c = Counter(); [c.update({(m, k): l.length / 1000}) for p, m, k, l, w, s in SW]; print({k: round(v, 1) for k, v in c.items()}, f'{time.time() - t:.0f} s')
