"""Doors, docks and everything that stands outside the walls of the finished models at the malls -> out/doors.json. town/geo/run.sh py ../malls/doors.py
Doors and docks come from running the makers again (town/campus/doors.py does the same); a building without a finished model gets a door in the middle of its front (inferred)."""
import os, sys, json, math, re; os.environ['SITE'] = 'malls'; D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D + '/../downtown', D + '/../campus']
import dt; from dt import *; D = HERE
import cm
for k in ('KIND', 'BLD', 'IDS', 'HGT', 'X0', 'Y0', 'ROADS'): setattr(cm, k, getattr(dt, k))
cm.BUILD = {i: cm.Building(REC[i]) for i in IDS if i in REC}; cm.ALL = list(cm.BUILD.values())
import doors as T_
sys.path.insert(0, G + '/lib')
def piers():
    """Loading doors: the makers hand them over as ready-made pieces."""
    out = {}; roofs = json.load(open(G + '/records/roofs.json')); os.chdir(G)
    for p, i in (('mountain_farms', 'ma-113143_900839'), ('hampshire_mall', 'ma-113698_901191'), ('route9_boxes', 'ma-113334_901587')):
        k = T_.module(f'landmarks/{p}.py'); b = dict(REC[i]); b['roof'] = roofs.get(i); m = T_.Mesh(i); got = []; k.build(b, 0, m, got); B = cm.BUILD[i]; ox, oy = b['origin']; out[i] = []
        for q in got:
            if q[0] != 'dock_door': continue
            if isinstance(q[1], (tuple, list)): (x, y, *_), yaw, u = q[1], q[2], q[3]; x, y = x + math.cos(yaw) * u, y + math.sin(yaw) * u
            else: x, y = q[1], q[2]
            (wx, wy), h = B.wall(ox + float(x), oy - float(y)); out[i].append((wx, wy, h, 3., 0))
    return out
def main():
    T_.BUILD, T_.ALL = cm.BUILD, cm.ALL; T_.FN = re.compile(T_.FN.pattern[:-2] + '|door_set)$'); at = os.getcwd(); doors = T_.traced(); docks = piers(); os.chdir(at); out = []
    for k, S in (('door', doors), ('dock', docks)):
        for i, L in S.items():
            got = []
            for x, y, h, w, z in sorted(L, key=lambda d: -d[3]):
                q = turn(x, y, h, 0, 1.2)
                if w > (26 if k == 'door' else 14) or any(math.hypot(x - a, y - b) < (3.5 if k == 'door' else 3) for a, b in got) or any(b.poly.contains(Point(q)) for b in cm.ALL): continue
                got.append((x, y)); out.append(dict(b=i, kind=k, x=round(x, 2), y=round(y, 2), h=round(h % 360, 1), w=round(min(w, 6), 2), src='model'))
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
