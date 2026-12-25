"""One-off houses: houses/<file>.py -> out/houses/<name>.npz, checked.   town/geo/run.sh py ../lake/one_offs.py houses/<file>.py [more]
A file has IDS (ids in out/buildings.json it builds) or NAME and RING (a house without a record: its front, toward the lake, is -Y), and
    def build(b, lod, m, pieces): b = the record (ring, roof, ...); draw into Mesh m; x east, y north, z up, z = 0 at the ground by the house;
                                  lod 0 near, 1 far; pieces.append((kit name, x, y, z, yaw, sx, sz)) at lod 0 only: windows, doors, chimneys of town/geo/out/kit
SCHEME = number of the colours of trim, sash, door and accent on the pieces (town/geo/lib/schemes.json). Passes at 14,000 and 1,500 triangles, pieces counted in the near one."""
import importlib.util, json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); G = D + '/../geo'; sys.path[:0] = [G + '/lib', G + '/engine', D]
import numpy as np, check as C; from mesh import Mesh, save, load
LIMIT = (14000, 1500); C.BUDGET['landmark'] = LIMIT; _t = {}
def kit(n):
    if n not in _t: _t[n] = len(load(f'{G}/out/kit/{n}.npz')[1][0]['pos']) // 3
    return _t[n]
def finish(name, b, draw, out, extra=None):
    """Both levels, pieces checked and counted, file written. -> list of faults"""
    L, P = [], []
    for lod in (0, 1):
        m = Mesh(name); q = []; draw(b, lod, m, q); L.append(m)
        if lod == 0: P = [[str(a[0]), *map(float, a[1:])] for a in q]
    bad = [f'no such kit piece {a[0]}' for a in P if not os.path.exists(f'{G}/out/kit/{a[0]}.npz')] + [f'a piece needs 7 values: {a}' for a in P if len(a) != 7]
    if bad: return bad, (0, 0), 0
    save(out, L, dict(name=name, kind='landmark', ground=0, id=name, origin=b.get('origin'), ring=b['ring'], **{**dict(scheme=0, pieces=P), **(extra or {})})); _, B, w, T = C.check(out); near = T[0] + sum(kit(a[0]) for a in P)
    if near > LIMIT[0]: B.append(f'{near} near triangles with its pieces, limit {LIMIT[0]}')
    v = np.array(L[0].v); r = np.array(b['ring']); lo, hi = v.min(0), v.max(0)
    far = 11 if b['id'].startswith('shore') else 7; (B.append(f'reaches more than {far} m outside its ring') if (lo[:2] < r.min(0) - far).any() or (hi[:2] > r.max(0) + far).any() else None)
    return bad + B, (near, T[1]), len(P)
FIXED = {}
def main(files):
    R = {r['id']: r for r in json.load(open(D + '/out/buildings.json'))}; fail = 0
    for f in files:
        s = importlib.util.spec_from_file_location('ho_' + os.path.basename(f)[:-3], f if os.path.isabs(f) else D + '/' + f); k = importlib.util.module_from_spec(s); s.loader.exec_module(k)
        for n in getattr(k, 'IDS', None) or [k.NAME]:
            b = R.get(n) or getattr(k, 'REC', {}).get(n) or dict(id=n, ring=k.RING, origin=None, height=None, roof=None); bad, T, np_ = finish(n, b, k.build, f'{D}/out/houses/{n}.npz', dict(scheme=getattr(k, 'SCHEME', 0))); bad = [x for x in bad if not (x.startswith('lod1') and T[1] < 100)]; fail += bool(bad); FIXED.update({n: b}) if b.get('level') else None; print('FAIL' if bad else 'ok  ', n, 'triangles', T, 'pieces', np_, *['| ' + str(x) for x in bad])
    return fail
if __name__ == '__main__': sys.exit(main(sys.argv[1:]) > 0)
