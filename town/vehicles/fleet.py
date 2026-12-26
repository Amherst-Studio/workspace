"""Packs the cars of the town's traffic into one file for the game: out/<name>.npz -> <game>/Assets/StreamingAssets/Cars18/fleet.bytes.
   python town/vehicles/fleet.py <game folder or file> [folder with the npz files]
File: 'C18F', length of a JSON text and the text (palette, paints, one entry per car), then per car and level the meshes shell, glass and wheel:
vertex count, index count, lowest corner and size of the box (6 floats), positions 3 x uint16, normals 2 x int16 (octahedral), palette cell uint8, pad uint8, then uint16 indices.
Game space: x right, y up, z ahead; the middle of the body's length at z = 0. In the near shell and glass the triangles stand in the order body, then each piece (doors, steering wheel), so that a piece can be drawn by itself."""
import sys, os, json, struct
import numpy as np
D = os.path.dirname(os.path.abspath(__file__))
CARS = ['sedan', 'wagon', 'hatchback', 'pickup', 'muscle', 'suv', 'van', 'taxi', 'police']                                        # the order is the game's body number: Cars18.cs
CONTRAST = {'muscle', 'van'}                                                                                                     # second colour stands out from the paint; elsewhere it is the paint
OWN = {'taxi', 'police'}                                                                                                         # painted as the model says, not in the town's colours
PAINTS = ['#ede9de', '#1d3c3d', '#365a80', '#98968f', '#171c22', '#76272a', '#b1b3b2', '#2a3446', '#51565c', '#eee9de', '#773636', '#353c44']
SURFACE = dict(carpaint=(.42, 1., .87), paint=(0., 1., .55), chrome=(.96, 1., .92), metal=(.72, .95, .68), plastic=(0., .9, .42), rubber=(0., .85, .28), fabric=(0., .8, .14), lamp=(.1, 1., .9), glass=(0., 1., .9))
DEEP = {'#1c1d1f': (0., .12, .04), '#1f2022': (0., .12, .04)}                                                                     # wheel arches and underside: no sky in there, so nothing to shine with
FIXED = [('paint',), ('second',), ('contrast',)]                                                                                 # cells 0, 1, 2 are filled in per paint; the last three are lamps
LAST = ['brake', 'head', 'tail']                                                                                                 # cells n-3, n-2, n-1
def rgb(h): return [int(h[i:i + 2], 16) for i in (1, 3, 5)]
def octa(n):
    n = n / np.maximum(np.abs(n).sum(1), 1e-9)[:, None]; x, y = n[:, 0].copy(), n[:, 1].copy(); b = n[:, 2] < 0; sx, sy = np.where(x >= 0, 1., -1.), np.where(y >= 0, 1., -1.); X, Y = np.where(b, (1 - np.abs(y)) * sx, x), np.where(b, (1 - np.abs(x)) * sy, y); return np.round(np.c_[X, Y] * 32767).astype(np.int16)
def pack(P, N, c):
    """P (t, 3, 3), N (t, 3, 3) in game space, c (t): palette cells -> bytes. Same corners are shared, order of the triangles is kept."""
    if not len(P): P, N, c = np.zeros((1, 3, 3)), np.tile([0., 1., 0.], (1, 3, 1)), np.zeros(1, int)
    g = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); r = (g * N.sum(1)).sum(1) < 0; P, N = P.copy(), N.copy(); P[r] = P[r][:, ::-1]; N[r] = N[r][:, ::-1]
    p, n = P.reshape(-1, 3), N.reshape(-1, 3); lo = p.min(0); s = np.maximum(p.max(0) - lo, 1e-6); q = np.round((p - lo) / s * 65535).astype(np.uint16); K = np.c_[np.round(p / .0002).astype(np.int64), np.round(n * 40).astype(np.int64), np.repeat(c, 3)]
    _, first, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); o = np.argsort(first); back = np.empty(len(o), int); back[o] = np.arange(len(o)); first = first[o]; ids = back[inv.ravel()]
    if len(first) > 65535: raise SystemExit(f'{len(first)} corners in one mesh, 65,535 is the most')
    V = np.zeros(len(first), dtype=[('p', '<u2', 3), ('n', '<i2', 2), ('c', 'u1'), ('z', 'u1')]); V['p'] = q[first]; V['n'] = octa(n[first]); V['c'] = np.repeat(c, 3)[first]
    return struct.pack('<ii6f', len(first), len(ids), *lo, *s) + V.tobytes() + ids.astype('<u2').tobytes(), len(first)
def load(path):
    z = np.load(path, allow_pickle=False); m = json.loads(str(z['meta'])); return z, m
def main(dst, src):
    cells, look = {}, []; body = []; blob = b''; own = []
    def cell(slot, color, lamp, name):
        if color == 'accent': return 0
        if color == 'trim': return 2 if name in CONTRAST else 1
        k = lamp.get(color) if slot == 'lamp' else None
        if k in LAST: return -3 + LAST.index(k)
        key = (slot, color)
        if key not in cells: cells[key] = len(FIXED) + len(cells)
        return cells[key]
    made = []
    for name in CARS:
        z, m = load(f'{src}/{name}.npz'); parts = list(m['parts']); lamp = m['lamp_colors']; box = m['collision']; lo, hi = np.min([b['lo'] for b in box], 0), np.max([b['hi'] for b in box], 0); mid = (lo[1] + hi[1]) / 2; G = lambda p: [round(float(p[0]), 4), round(float(p[2]), 4), round(float(p[1] - mid), 4)]; way = lambda p: [round(float(p[0]), 4), round(float(p[2]), 4), round(float(p[1]), 4)]
        W = {w['part']: w for w in m['wheels']}; f, r = W['wheel_fr'], W['wheel_rr']; hinge = list(dict.fromkeys(d['part'] for d in m['doors'])) + [m['steering']['part']]; levels = []
        for L in (0, 1, 2):
            P, N, w, s, c = z[f'pos{L}'].astype(float).reshape(-1, 3, 3), z[f'nrm{L}'].astype(float).reshape(-1, 3, 3), z[f'part{L}'][::3], z[f'slot{L}'][::3], z[f'color{L}'][::3]; cols = z[f'colors{L}'].tolist(); sl = [m['slots'][i] for i in s]; k = np.array([cell(a, cols[b], lamp, name) for a, b in zip(sl, c)]); glass = np.array([a == 'glass' for a in sl]); wheel = np.isin(w, [parts.index(q) for q in W])
            P = P[:, :, [0, 2, 1]]; N = N[:, :, [0, 2, 1]]; one = w == parts.index('wheel_fr'); T = P[one] - np.array(f['centre'])[[0, 2, 1]]; P = P - [0, 0, mid]; order = []
            for q in [None] + (hinge if L == 0 else []): i = np.where((~wheel & ~np.isin(w, [parts.index(h) for h in hinge]) if L == 0 else ~wheel) if q is None else w == parts.index(q))[0]; order.append(i)
            sh = [i[~glass[i]] for i in order]; gl = [i[glass[i]] for i in order]; levels.append((P, N, k, np.concatenate(sh), np.concatenate(gl), T, N[one], k[one], [len(i) * 3 for i in sh], [len(i) * 3 for i in gl]))
        hands = [h for h in m['handholds'] if h['seat'] == 'driver']; feet = [h for h in m['footpoints'] if h['seat'] == 'driver']; seat = {q['name']: G(q['point']) for q in m['seats']}; st = m['steering']; lamps = lambda k: [G(q['point']) for q in m['lamps'] if q['kind'] == k and q['point'][0] > 0]; top_ = lambda q: [e for e in q if e[1] > max(a[1] for a in q) - .10]; spot = lambda k: (np.mean(top_(lamps(k)), 0).round(3).tolist() if lamps(k) else [0, 0, 0])
        roof = float(z['pos0'][:, 2][np.abs(z['pos0'][:, 0]) < .3].max()); top = z['pos0'][(np.abs(z['pos0'][:, 0] - m['seats'][0]['point'][0]) < .12) & (np.abs(z['pos0'][:, 1] - m['seats'][0]['point'][1]) < .15)][:, 2]
        D_ = [dict(part=q, seat=next((d['seat'] for d in m['doors'] if d['part'] == q), ''), pivot=G(m['parts'][q]['pivot']), axis=way(m['parts'][q]['axis']), open=m['parts'][q]['lim'][1], kind=m['parts'][q]['kind'], shell=levels[0][8][i + 1], glass=levels[0][9][i + 1]) for i, q in enumerate(hinge)]; flash = [dict(kind=q['kind'], at=G(q['point'])) for q in m['lamps'] if 'flash' in q]
        body.append(dict(name=name, width=round(float(hi[0]), 4), length=round(float(hi[1] - lo[1]) / 2, 4), height=round(float(hi[2]), 3), radius=f['radius'], tread=f['width'], track=round(abs(f['centre'][0]), 4), front=round(f['centre'][1] - mid, 4), back=round(r['centre'][1] - mid, 4), own=name in OWN, bodyIndices=levels[0][8][0], glassIndices=levels[0][9][0], pieces=D_, flash=flash,
            seat=seat['driver'], passenger=seat.get('front', seat['driver']), wheel=G(st['pivot']), wheelAxis=way(st['axis']), wheelSize=round(float(np.linalg.norm(np.array(hands[0]['point']) - st['pivot'])), 3), floor=round(min(q['point'][2] for q in feet), 3), roofInside=round(float(top[top > m['seats'][0]['point'][2] + .5].min()), 3), stand=G(m['stand']['left']), head=spot('head'), tail=spot('tail') if lamps('tail') else spot('brake')))
        if name in OWN: own.append(dict(body=CARS.index(name), paint=m['colors'][0]['accent'], second=m['colors'][0]['trim']))
        made.append(levels)
    n = len(FIXED) + len(cells) + len(LAST)
    if n > 255: raise SystemExit('too many colours')
    pal = [dict(color=[188, 188, 188], surface=[round(q * 255) for q in SURFACE['carpaint']])] * 3 + [dict(color=rgb(c if c[0] == '#' else '#808080'), surface=[round(q * 255) for q in DEEP.get(c, SURFACE.get(s, SURFACE['plastic']))]) for s, c in cells] + [dict(color=c, surface=[round(q * 255) for q in SURFACE['lamp']]) for c in ([150, 14, 14], [226, 226, 218], [118, 12, 12])]
    out = b''; tell = []
    for b, levels in zip(body, made):
        t = []
        for P, N, k, sh, gl, T, TN, Tk, _, _ in levels:
            k, Tk = np.where(k < 0, k + n, k), np.where(Tk < 0, Tk + n, Tk)
            for a in (pack(P[sh], N[sh], k[sh]), pack(P[gl], N[gl], k[gl]), pack(T, TN, Tk)): out += a[0]; t.append(a[1])
        tell.append((b['name'], [len(l[3]) + len(l[4]) + 4 * len(l[5]) for l in levels], t))
    head = json.dumps(dict(cells=n, color=[q for e in pal for q in e['color']], surface=[q for e in pal for q in e['surface']], paints=[q for c in PAINTS for q in rgb(c)], own=[dict(body=o['body'], paint=rgb(o['paint']), second=rgb(o['second'])) for o in own], bodies=body), separators=(',', ':')).encode()
    dst = dst if dst.endswith('.bytes') else dst + '/Assets/StreamingAssets/Cars18/fleet.bytes'; os.makedirs(os.path.dirname(dst), exist_ok=True); open(dst, 'wb').write(b'C18F' + struct.pack('<i', len(head)) + head + out)
    for a, b, c in tell: print(f'{a:10} triangles {b}  corners {c}')
    print(n, 'palette cells,', round(os.path.getsize(dst) / 1e6, 2), 'MB', dst); return body
if __name__ == '__main__': main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else D + '/out')
