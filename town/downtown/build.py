"""Builds the makers in models/ -> out/models/<name>.npz and out/models/index.json, and checks them.
   [SITE=malls] town/geo/run.sh py ../downtown/build.py [name ...]
A maker has NAME, KIND ('prop' 600/60 triangles, 'large' 2500/250, 'wall' 600/60 and hangs on the plane y=0), lod0(m), lod1(m) and may have
SOLID: list of (x0,x1,y0,y1) the parts a person bumps into ([] = nothing); default: the whole outline
SKIRT: how far it reaches below z=0, so it may stand on that much of a slope; LIE: True when it lies on the slope instead of standing upright."""
import sys, os, glob, json, importlib.util
from concurrent.futures import ProcessPoolExecutor
D0 = os.path.dirname(os.path.abspath(__file__)); D = os.path.abspath(f'{D0}/../{os.environ.get("SITE", "downtown")}'); sys.path[:0] = [D0 + '/../geo/lib', D0 + '/models']           # SITE=malls builds town/malls/models with the same parts
import numpy as np, check as C
from mesh import Mesh, save, load
BUDGET = dict(prop=(600, 60), large=(2500, 250), wall=(600, 60)); C.BUDGET.update(BUDGET)
def module(p):
    s = importlib.util.spec_from_file_location('mk_' + os.path.basename(p)[:-3], p); k = importlib.util.module_from_spec(s); s.loader.exec_module(k); return k
def build(p):
    k = module(p); L = []
    for f in ('lod0', 'lod1'): m = Mesh(k.NAME); getattr(k, f)(m); L.append(m)
    P = np.array(L[0].v); lo, hi = P.min(0), P.max(0); solid = getattr(k, 'SOLID', None)
    if solid is None: solid = [(float(lo[0]), float(hi[0]), float(lo[1]), float(hi[1]))]
    meta = dict(name=k.NAME, kind=k.KIND, size=[round(float(v), 3) for v in hi - lo], lo=[round(float(v), 3) for v in lo], hi=[round(float(v), 3) for v in hi],
                solid=[[round(float(v), 3) for v in s] for s in solid], skirt=round(float(getattr(k, 'SKIRT', max(0, -lo[2]))), 3), lie=bool(getattr(k, 'LIE', False)), what=(k.__doc__ or '').strip().split('\n')[0])
    out = f'{D}/out/models/{k.NAME}.npz'; save(out, L, meta); _, bad, warn, T = C.check(out); return dict(meta, tris=T), bad, warn
if __name__ == '__main__':
    F = [f'{D}/models/{a}.py' for a in sys.argv[1:]] or sorted(p for p in glob.glob(D + '/models/*.py') if os.path.basename(p)[0] != '_')
    I = json.load(open(D + '/out/models/index.json')) if sys.argv[1:] and os.path.exists(D + '/out/models/index.json') else {}; fail = 0
    with ProcessPoolExecutor(4) as X:
        for m, bad, warn in X.map(build, F):
            n = m.pop('name'); I[n] = m; fail += bool(bad); print('FAIL' if bad else 'ok  ', n, m['tris'], m['size'], *['| ' + b for b in bad + warn])
    json.dump(dict(sorted(I.items())), open(D + '/out/models/index.json', 'w'), indent=0); print(len(F), 'built,', fail, 'failed'); sys.exit(fail > 0)
