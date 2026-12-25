"""Merge compiled shells and their near kit pieces into one npz on a grid, for one picture review.
./run.sh py engine/sheet.py out/tmp/x.npz id id id .. [--cols N] [--gap 6] [--shells dir] [--lod 0|1]
Every building is turned so that its street front faces south (-Y, the preview's `front` camera); the first id is
front row left. Missing shells are compiled first. --lod 1 takes the far shells without pieces.
Then: ./run.sh blender lib/preview.py out/shots/x.png --view three out/tmp/x.npz"""
import os, sys, json, math
import numpy as np

G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [G + '/lib', G + '/engine']
from mesh import load

SCHEMES = json.load(open(G + '/lib/schemes.json'))
KITS = {}


def kit(name):
    if name not in KITS:
        p = f'{G}/out/kit/{name}.npz'
        KITS[name] = load(p)[1][0] if os.path.exists(p) else None
    return KITS[name]


def main(argv):
    out = argv.pop(0)
    opt = dict(cols=0, gap=6.0, shells=G + '/out/shells', lod=0)
    ids = []
    while argv:
        a = argv.pop(0)
        if a.startswith('--'):
            opt[a[2:]] = type(opt[a[2:]])(argv.pop(0))
        else:
            ids.append(a)
    missing = [i for i in ids if not os.path.exists(f"{opt['shells']}/{i}.npz")]
    if missing:
        import compile as C
        C.main(missing + ['--out', opt['shells'], '-q'])
    items = []
    for i in ids:
        meta, lods = load(f"{opt['shells']}/{i}.npz")
        scheme = SCHEMES[meta['scheme'] % len(SCHEMES)]
        chunks = []

        def add(d, at=(0, 0, 0), yaw=0.0, sx=1.0, sz=1.0):
            c, s = math.cos(yaw), math.sin(yaw)
            R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], np.float32)
            pos = (d['pos'] * np.array([sx, 1, sz], np.float32)) @ R.T + np.array(at, np.float32)
            nrm = (d['nrm'] / np.array([sx, 1, sz], np.float32)) @ R.T
            nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
            cols = np.array([scheme.get(str(x), str(x)) for x in d['colors']])
            chunks.append((pos, nrm, d['uv'], d['slot'], cols[d['color']]))

        add(lods[min(opt['lod'], len(lods) - 1)])
        if opt['lod'] == 0:
            for name, x, y, z, yaw, sx, sz in meta['pieces']:
                d = kit(name)
                if d is None:
                    print('no kit', name)
                    continue
                add(d, (x, y, z), yaw, sx, sz)
        # turn the street front to -Y
        fx, fy = meta.get('front_n', [0, -1])
        a = -math.pi / 2 - math.atan2(fy, fx)
        c, s = math.cos(a), math.sin(a)
        R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], np.float32)
        P = np.concatenate([ch[0] for ch in chunks]) @ R.T
        N = np.concatenate([ch[1] for ch in chunks]) @ R.T
        items.append(dict(pos=P, nrm=N, uv=np.concatenate([ch[2] for ch in chunks]),
                          slot=np.concatenate([ch[3] for ch in chunks]), col=np.concatenate([ch[4] for ch in chunks])))
    cols = opt['cols'] or math.ceil(math.sqrt(len(items)))
    rows = [items[i:i + cols] for i in range(0, len(items), cols)]
    y = 0.0
    for row in rows:
        x = 0.0
        depth = 0.0
        for it in row:
            lo, hi = it['pos'].min(0), it['pos'].max(0)
            it['pos'] = it['pos'] + np.array([x - lo[0], y - lo[1], 0], np.float32)
            x += hi[0] - lo[0] + opt['gap']
            depth = max(depth, hi[1] - lo[1])
        for it in row:
            it['pos'][:, 0] -= (x - opt['gap']) / 2
        y += depth + opt['gap'] * 1.3
    cat = {k: np.concatenate([it[k] for it in items]) for k in ('pos', 'nrm', 'uv', 'slot', 'col')}
    colors, color = np.unique(cat['col'], return_inverse=True)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    meta = dict(name=os.path.basename(out)[:-4], kind='shell', ground=0, lods=1)
    np.savez_compressed(out, meta=np.array(json.dumps(meta)), pos0=cat['pos'].astype(np.float32), nrm0=cat['nrm'].astype(np.float32),
                        uv0=cat['uv'], slot0=cat['slot'], color0=color.astype(np.uint16), colors0=colors)
    print('saved', out, len(items), 'buildings', len(cat['pos']) // 3, 'triangles with pieces')


if __name__ == '__main__':
    main(sys.argv[1:])
