"""Doors, docks and everything that stands outside the walls of the finished models at the malls -> out/doors.json. town/geo/run.sh py ../malls/doors.py
Doors and docks come from running the makers again (town/campus/doors.py does the same); a building without a finished model gets a door in the middle of its front (inferred).
`z` is the height of the sill in the heights of the terrain; only doors of finished models have it."""
import os, sys, json, math, re; os.environ['SITE'] = 'malls'; D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D + '/../downtown', D + '/../campus']
import dt; from dt import *; D = HERE
import cm
for k in ('KIND', 'BLD', 'IDS', 'HGT', 'X0', 'Y0', 'ROADS'): setattr(cm, k, getattr(dt, k))
cm.BUILD = {i: cm.Building(REC[i]) for i in IDS if i in REC}; cm.ALL = list(cm.BUILD.values())
import doors as T_
sys.path.insert(0, G + '/lib')
LEAF = {}
def sill(B, P, x, y, h):
    """Height of the sill, when the faces a maker draws for one door are the door alone, 1.9 to 3.4 m high. Porches and steps go down into the ground and come back as None: main() gives them the sill of the leaves beside them."""
    lo, hi = float(P[:, 2].min()), float(P[:, 2].max())
    if 1.9 <= hi - lo <= 3.4 and lo > -.35: LEAF.setdefault(B.id, []).append((x, y, B.z + lo)); return B.z + lo
def settled(i, x, y, z):
    L = LEAF.get(i, [])
    if z is not None or not L: return z
    n = min(L, key=lambda q: math.hypot(q[0] - x, q[1] - y)); return n[2] if math.hypot(n[0] - x, n[1] - y) < 3.5 else sorted(q[2] for q in L)[len(L) // 2]
def piers():
    """Loading doors of the mall: its maker hands them over as ready-made pieces."""
    i = 'ma-113698_901191'; out = {i: []}; roofs = json.load(open(G + '/records/roofs.json')); os.chdir(G)
    k = T_.module('landmarks/hampshire_mall.py'); b = dict(REC[i]); b['roof'] = roofs.get(i); m = T_.Mesh(i); got = []; k.build(b, 0, m, got); B = cm.BUILD[i]; ox, oy = b['origin']
    for q in got:
        if q[0] != 'dock_door': continue
        if isinstance(q[1], (tuple, list)): (x, y, *_), yaw, u = q[1], q[2], q[3]; x, y = x + math.cos(yaw) * u, y + math.sin(yaw) * u
        else: x, y = q[1], q[2]
        (wx, wy), h = B.wall(ox + float(x), oy - float(y)); out[i].append((wx, wy, h, 3., 0))
    return out
def farms():
    """Mountain Farms: its maker draws every pair of leaves with `leaves` and every back door with `back(..., dock)`."""
    i = 'ma-113143_900839'; from collections import defaultdict; C = defaultdict(list); keep = {}
    def poly(s, pts, slot, color, smooth=False):
        f = sys._getframe(1); r = T_.first(s, pts, slot, color, smooth)
        while f and f.f_code.co_name != 'build':
            n = f.f_code.co_name
            if n in ('leaves', 'back') and 'mountain_farms' in f.f_code.co_filename: k = id(f); keep[k] = (f, 'door' if n == 'leaves' else 'dock' if f.f_locals.get('dock') else 'small'); q = s.f[-1]; s.f[-1] = (q[0], q[1], q[2] + f'|D{k}', q[3]); break
            f = f.f_back
        return r
    os.chdir(G); T_.Mesh.poly = poly; k = T_.module('landmarks/cloud_mountain_farms.py'); b = dict(REC[i]); b['roof'] = json.load(open(G + '/records/roofs.json')).get(i); m = T_.Mesh(i); k.build(b, 0, m, []); T_.Mesh.poly = T_.first; B = cm.BUILD[i]; ox, oy = b['origin']; out = dict(door=[], dock=[], small=[])
    for f in m.f:
        if '|D' in f[2]: C[int(f[2].split('|D')[1])] += [m.v[j] for j in f[0]]
    for t, P in C.items():
        P = np.array(P); lo, hi = P.min(0), P.max(0); (wx, wy), h = B.wall(ox + (lo[0] + hi[0]) / 2, oy - (lo[1] + hi[1]) / 2); u = np.array(vec(h + 90)); w = float(np.ptp(P[:, 0] * u[0] - P[:, 1] * u[1])); K = keep[t][1]; out[K].append((wx, wy, h, 3. if K == 'dock' else w, B.z + float(lo[2]) - (.03 if K == 'door' else 0)))
    return out
def depot():
    """The hardware store: door places as its maker names them, in the frame of the building (turned by 9 degrees)."""
    i = 'ma-113334_901587'; B = cm.BUILD[i]; ox, oy = B.r['origin']; c, s = math.cos(math.radians(9)), math.sin(math.radians(9))
    def at(u, v, w):
        x, y = ox + u * c - v * s, oy - (u * s + v * c); h = 171 if v < -30 else B.wall(x, y)[1]     # the outline takes in the canopies, so go out along the front to its edge
        while v < -30 and B.poly.contains(Point(x, y)): x, y = turn(x, y, h, 0, .1)
        return (*B.wall(x, y)[0], h, w, B.z + .02)
    return [at(-19.85, -34.3, 3.9), at(-13.35, -34.3, 3.9), at(55.2, -34.3, 4.8)], [at(-61.6, 42.3 - x, 3.) for x in (2.7, 7.3, 11.6)] + [at(-37.6, 42.3, 4.)]
_src = open(D + '/../campus/doors.py').read(); _a = _src.index('def traced():'); _b = _src.index('def find():'); T_.sill = sill
exec(compile(_src[_a:_b].replace('z = B.z + float(lo[2])', 'z = sill(B, P, wx, wy, h)'), 'traced', 'exec'), T_.__dict__); TRACED = T_.__dict__['traced']       # as the campus does it, but with the sill read more closely
def main():
    T_.BUILD, T_.ALL, T_.sill = cm.BUILD, cm.ALL, sill; T_.FN = re.compile(T_.FN.pattern[:-2] + '|door_set)$'); at = os.getcwd(); doors = TRACED(); docks = piers(); F = farms(); d, k = depot(); doors.update({'ma-113143_900839': F['door'] + F['small'], 'ma-113334_901587': d}); docks.update({'ma-113143_900839': F['dock'], 'ma-113334_901587': k}); os.chdir(at); out = []
    for k, S in (('door', doors), ('dock', docks)):
        for i, L in S.items():
            got = []
            for x, y, h, w, z in sorted(L, key=lambda d: -d[3]):
                q = turn(x, y, h, 0, 1.2)
                if w > (26 if k == 'door' else 14) or any(math.hypot(x - a, y - b) < (3.5 if k == 'door' else 3) for a, b in got) or any(b.poly.contains(Point(q)) for b in cm.ALL): continue
                got.append((x, y)); out.append(dict(b=i, kind=k, x=round(x, 2), y=round(y, 2), h=round(h % 360, 1), w=round(min(w, 6), 2), src='model', **(dict(z=round(settled(i, x, y, z), 3)) if k == 'door' and settled(i, x, y, z) is not None else {})))
    from mesh import load; held = []
    for B in cm.ALL:
        if B.model:
            p = load(B.model)[1][0]['pos'].reshape(-1, 3, 3); ox, oy = B.r['origin']; X, Y = ox + p[:, :, 0], oy - p[:, :, 1]; Zz = B.z + p[:, :, 2] - ground(X, Y); m = (Zz.min(1) < 2.1) & (Zz.max(1) > .22); cx, cy = X.mean(1), Y.mean(1); pts = shapely.points(cx, cy); m &= shapely.distance(B.poly, pts) > .05
            H = [MultiP(X[k], Y[k]) for k in np.flatnonzero(m)]; g = shapely.union_all([h.buffer(.06, quad_segs=1) for h in H]) if H else None
            for q in (getattr(g, 'geoms', [g]) if g is not None else []): held.append(dict(b=B.id, p=[[round(a, 2) for a in c] for c in q.convex_hull.exterior.coords] if q.area < 12 else [[round(a, 2) for a in c] for c in q.exterior.coords]))
        if not any(d['b'] == B.id and d['kind'] == 'door' for d in out) and B.poly.area > 60:
            b = dt.BUILD[B.id]; (ax, ay), (bx, by) = b.front; (wx, wy), h = B.wall((ax + bx) / 2, (ay + by) / 2); out.append(dict(b=B.id, kind='door', x=round(wx, 2), y=round(wy, 2), h=round(h % 360, 1), w=1.9, src='front'))
    json.dump(dict(doors=out, held=held), open(D + '/out/doors.json', 'w')); from collections import Counter; print(Counter((d['b'][-6:], d['kind'], d['src']) for d in out)); print(Counter(h['b'][-6:] for h in held), len(held))
def MultiP(x, y): return shapely.convex_hull(shapely.multipoints(np.column_stack([x, y])))
if __name__ == '__main__': main()
