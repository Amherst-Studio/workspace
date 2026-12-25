"""Builds the vehicles -> out/<name>.npz and out/index.json, writes their shape to specs.json, and checks them.   town/geo/run.sh py ../vehicles/build.py [name ...]"""
import sys, os, glob, json, importlib.util
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D + '/models', D + '/../geo/lib']
def module(p):
    s = importlib.util.spec_from_file_location('mk_' + os.path.basename(p)[:-3], p); k = importlib.util.module_from_spec(s); s.loader.exec_module(k); return k
check = module(D + '/check.py')                                                                                       # by file: town/geo/lib has a check.py too
if __name__ == '__main__':
    F = [f'{D}/models/{a}.py' for a in sys.argv[1:]] or sorted(p for p in glob.glob(D + '/models/*.py') if os.path.basename(p)[0] != '_'); ip = D + '/out/index.json'; sp = D + '/specs.json'; I = json.load(open(ip)) if os.path.exists(ip) else {}; fail = 0
    for p in F:
        k = module(p); V = k.vehicle(); V.meta['colors'] = [dict(name=n, accent=a, trim=t, age=2 if any(w in n for w in ('old', 'tired', 'unfinished', 'faded')) else 1) for n, a, t in k.COLORS]; V.meta['claim'] = k.CLAIM; out = f'{D}/out/{k.NAME}.npz'; m = V.save(out)
        S = json.load(open(sp)) if os.path.exists(sp) else {}; e = S.setdefault('vehicles', {}).setdefault(k.NAME, {}); e['shape'] = dict(triangles=m['tris'], length=m['size'][1], width=m['size'][0], height=m['size'][2], **V.shape, source=k.CLAIM['source'], parts=m['parts'], seat_points=m['seats'], **{q: m[q] for q in ('handholds', 'footpoints', 'doors', 'stand') if q in m}); open(sp, 'w').write(json.dumps(S, indent=1) + '\n')       # 'physics' beside it belongs to town/vehicles/physics and is written back as read
        bad = check.vehicle(out); fail += bool(bad); I[k.NAME] = dict(what=m['what'], kind=m['kind'], tris=m['tris'], size=m['size']); print('FAIL' if bad else 'ok  ', k.NAME, m['tris'], m['size'], *['\n     | ' + b for b in bad])
    json.dump(dict(sorted(I.items())), open(ip, 'w'), indent=1); sys.exit(fail > 0)
