"""Finds every door people use and writes out/doors.json. town/geo/run.sh py ../campus/doors.py
Three sources: 'model' the finished model draws a door there (its maker is run again in memory and the faces it draws for doors are
collected), 'path' a surveyed footpath ends at that wall, 'front' neither is known, middle of the front wall (inferred)."""
import re, os
from cm import *
sys.path[:0] = [G + '/lib', G + '/engine']
from collections import defaultdict
from kit import module
from mesh import Mesh
import terrain
FN = re.compile(r'^(door|doors|doorway|entrance|main_door|front_door|entry|porch|portal|vestibule|double_door|glass_doors)$'); keep = []; first = Mesh.poly
# Read from the makers whose doors are drawn without a door helper: the walls named there, middle of the leaves.
HAND = {'toa-10709': [(-1076.2, 121.8, 2.1), (-1055.2, 119.0, 1.7)], 'toa-15029': [(-1093.5, 2.4, 4.2), (-1072.5, 13.5, 4.2), (-1104.0, 31.0, 2.3)], 'toa-10700': [(-918.0, 203.0, 6.0), (-899.0, 238.5, 6.0)]}
def isdoor(o): return isinstance(o, dict) and (bool(o.get('door')) or o.get('kind') == 'door') and o.get('kind') != 'dock' or isinstance(o, (tuple, list)) and any(isinstance(v, str) and v == 'door' for v in o)
def poly(s, pts, slot, color, smooth=False):
    f = sys._getframe(1); hit = None
    while f and f.f_code.co_name != 'build':
        if 'landmarks' in f.f_code.co_filename:
            if FN.match(f.f_code.co_name): hit = id(f); keep.append(f); break
            o = next((f.f_locals[v] for v in ('o', 'op', 'w', 'h', 'q', 'c') if isdoor(f.f_locals.get(v))), None)
            if o is not None: hit = id(o); keep.append(o); break
        f = f.f_back
    r = first(s, pts, slot, color, smooth)
    if hit: q = s.f[-1]; s.f[-1] = (q[0], q[1], q[2] + f'|D{hit}', q[3])
    return r
def traced():
    os.chdir(G); Mesh.poly = poly; out = {}; roofs = json.load(open(G + '/records/roofs.json'))
    def around(o, ring): B = next(b for b in ALL if list(b.r['origin']) == list(o)); z = B.z - (B.meta().get('seat') or 0); return lambda x, y: float(ground(o[0] + float(x), o[1] - float(y))) - z
    terrain.around = around
    for p in sorted(os.listdir(G + '/landmarks')):
        if not p.endswith('.py') or 'IDS' not in open(f'{G}/landmarks/{p}').read(): continue
        try: k = module('landmarks/' + p)
        except Exception as e: print('skipped', p, repr(e)); continue
        for i in getattr(k, 'IDS', []):
            if i not in BUILD: continue
            B = BUILD[i]; b = dict(REC[i]); b['roof'] = roofs.get(i); m = Mesh(i); k.build(b, 0, m, []); C = defaultdict(list); ox, oy = B.r['origin']; out[i] = []
            for f in m.f:
                if '|D' in f[2]: C[f[2].split('|D')[1]].append(np.array([m.v[j] for j in f[0]]))
            for P in C.values():
                P = np.concatenate(P); lo, hi = P.min(0), P.max(0); up = P[(P[:, 2] - lo[2]) < 4]; x, y = ox + (lo[0] + hi[0]) / 2, oy - (lo[1] + hi[1]) / 2; (wx, wy), h = B.wall(x, y); u = np.array(vec(h + 90)); s = up[:, 0] * u[0] - up[:, 1] * u[1]; w = float(np.ptp(s)); z = B.z + float(lo[2])
                if hi[2] - lo[2] < 1.7 or w < .75: continue
                out[i].append((wx, wy, h, w, z))
    return out
def find():
    TR = traced(); out = []
    for B in ALL:
        if B.id == HUB.id:          # drawn round its court: the street end and the court end
            for x, y, w in ((8, 24, 4), (-8, 40, 3), (38, 30, 3)): (wx, wy), h = B.wall(B.r['origin'][0] + x, B.r['origin'][1] - y); out.append(dict(b=B.id, x=wx, y=wy, h=h, w=w, src='front', sill=0))
            continue
        L = [(*B.wall(x, y), w, None) for x, y, w in HAND.get(B.id, [])]; L = [(p[0], p[1], h, w, z) for p, h, w, z in L] + TR.get(B.id, []); got = []
        for x, y, h, w, z in sorted(L, key=lambda d: -d[3]):
            q = turn(x, y, h, 0, 1.2); e = 0 if z is None else z - float(ground(*q))
            if not -.9 < e < 3.2 or w > 11 or any(math.hypot(x - g['x'], y - g['y']) < 4.5 for g in got): continue
            if any(b.poly.contains(Point(q)) for b in ALL): continue
            got.append(dict(b=B.id, x=x, y=y, h=h, w=min(w, 6), src='model', sill=e))
        ends = []; near = B.poly.buffer(3)
        for p in OSM['paths']:
            l = LineString(p)
            if not l.intersects(near): continue
            c = [Point(p[k]) for k, n in ((0, 1), (-1, -2)) if near.contains(Point(p[k])) and B.poly.exterior.distance(Point(p[k])) < 3 and not B.poly.contains(Point(p[n]))] + parts(l.intersection(B.poly.exterior), 'Point')
            for q in c:
                (wx, wy), h = B.wall(q.x, q.y); 
                # only a path that comes towards the wall, not one that grazes it
                s = l.project(q); r = [l.interpolate(max(0, s - 3)), l.interpolate(min(l.length, s + 3))]; f = max(r, key=lambda a: B.poly.distance(a)); v = vec(h); L_ = math.hypot(f.x - q.x, f.y - q.y)
                if L_ > .5 and ((f.x - q.x) * v[0] + (f.y - q.y) * v[1]) / L_ > .6: ends.append((wx, wy, h))
        for x, y, h in ends:
            if any(math.hypot(x - g['x'], y - g['y']) < 6 for g in got) or any(b.poly.contains(Point(turn(x, y, h, 0, 1.2))) for b in ALL): continue
            got.append(dict(b=B.id, x=x, y=y, h=h, w=1.9, src='path', sill=0))
        if not got and B.poly.area > 90:
            (ax, ay), (bx, by) = B.front; (wx, wy), h = B.wall((ax + bx) / 2, (ay + by) / 2)
            if not any(b.poly.contains(Point(turn(wx, wy, h, 0, 1.2))) for b in ALL): got.append(dict(b=B.id, x=wx, y=wy, h=h, w=1.9, src='front', sill=0))
        wide = max([g['w'] for g in got], default=0)
        for g in got: g['main'] = g['src'] != 'model' or g['w'] >= min(1.7, wide - .1); g.update(x=round(g['x'], 2), y=round(g['y'], 2), h=round(g['h'], 1), w=round(g['w'], 2), sill=round(g['sill'], 2)); out.append(g)
    return out
if __name__ == '__main__':
    L = find(); [d.setdefault('main', True) for d in L]; json.dump(L, open(D + '/out/doors.json', 'w'), indent=0); from collections import Counter; print(len(L), Counter((d['src'], d['main']) for d in L)); print(sorted((d['sill'], d['b']) for d in L if abs(d['sill']) > .35))
