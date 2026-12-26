"""Packs the cars of the town's traffic into one file for the game: out/<name>.npz -> <game>/Assets/StreamingAssets/Cars18/fleet.bytes.
   python town/vehicles/fleet.py <game folder or file> [folder with the npz files] [folder with the ready-made cars, ready/out]
File: 'C18G', length of a JSON text and the text (palette, paints, one entry per car), then per car and level the meshes shell, glass and wheel:
corners, indices in the paint, indices in the trim, lowest corner and size of the box (6 floats), positions 3 x uint16, normals 2 x int16 (octahedral), place in the texture 2 x uint16, then uint16 indices.
Our own cars take every colour from the palette and have no trim. A ready-made car (ready/ready.py) has its paint in the palette's first cell; its trim, wheels and lamps are on the
texture sheet Cars18/sheet.bytes: 'C18T', width, height, mip levels, then BC1 colour (looks the same as BC7 at half the bytes), at half the size BC7 surface (metal, shade, -, smoothness), and at a quarter of the size BC1 lights and BC1 brakes.
Game space: x right, y up, z ahead; the middle of the body's length at z = 0. In the near shell and glass the triangles stand in the order body, then each piece (doors, steering wheel), so that a piece can be drawn by itself."""
import sys, os, json, struct
import numpy as np
D = os.path.dirname(os.path.abspath(__file__))
CARS = ['sedan', 'wagon', 'hatchback', 'pickup', 'muscle', 'suv', 'van', 'taxi', 'police', 'sedan2', 'ambulance', 'boxtruck', 'sedan3']                                        # the order is the game's body number: Cars18.cs
CONTRAST = {'muscle', 'van'}                                                                                                     # second colour stands out from the paint; elsewhere it is the paint
OWN = {'taxi', 'police', 'ambulance', 'sedan3'}; COAT = dict(taxi='#d99a00', police='#0e0e10', ambulance='#d3d3d3')                                                                                                         # painted as the model says, not in the town's colours
PAINTS = ['#ede9de', '#1d3c3d', '#365a80', '#98968f', '#171c22', '#76272a', '#b1b3b2', '#2a3446', '#51565c', '#eee9de', '#773636', '#353c44']
SURFACE = dict(carpaint=(.42, 1., .87), paint=(0., 1., .55), chrome=(.96, 1., .92), metal=(.72, .95, .68), plastic=(0., .9, .42), rubber=(0., .85, .28), fabric=(0., .8, .14), lamp=(.1, 1., .9), glass=(0., 1., .9))
DEEP = {'#1c1d1f': (0., .12, .04), '#1f2022': (0., .12, .04)}                                                                     # wheel arches and underside: no sky in there, so nothing to shine with
FIXED = [('paint',), ('second',), ('contrast',)]                                                                                 # cells 0, 1, 2 are filled in per paint; the last three are lamps
LAST = ['brake', 'head', 'tail']                                                                                                 # cells n-3, n-2, n-1
def rgb(h): return [int(h[i:i + 2], 16) for i in (1, 3, 5)]
def octa(n):
    n = n / np.maximum(np.abs(n).sum(1), 1e-9)[:, None]; x, y = n[:, 0].copy(), n[:, 1].copy(); b = n[:, 2] < 0; sx, sy = np.where(x >= 0, 1., -1.), np.where(y >= 0, 1., -1.); X, Y = np.where(b, (1 - np.abs(y)) * sx, x), np.where(b, (1 - np.abs(x)) * sy, y); return np.round(np.c_[X, Y] * 32767).astype(np.int16)
def pack(P, N, uv, trim=0):
    """P (t, 3, 3), N (t, 3, 3) in game space, uv (t, 3, 2) in 0..1, the last 'trim' triangles are the second part -> bytes. Same corners are shared, order of the triangles is kept."""
    if not len(P): P, N, uv = np.zeros((1, 3, 3)), np.tile([0., 1., 0.], (1, 3, 1)), np.zeros((1, 3, 2))
    g = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); r = (g * N.sum(1)).sum(1) < 0; P, N, uv = P.copy(), N.copy(), uv.copy(); P[r] = P[r][:, ::-1]; N[r] = N[r][:, ::-1]; uv[r] = uv[r][:, ::-1]
    p, n, u = P.reshape(-1, 3), N.reshape(-1, 3), np.round(np.clip(uv, 0, 1).reshape(-1, 2) * 65535).astype(np.uint16); lo = p.min(0); s = np.maximum(p.max(0) - lo, 1e-6); q = np.round((p - lo) / s * 65535).astype(np.uint16); K = np.c_[np.round(p / .0002).astype(np.int64), np.round(n * 40).astype(np.int64), u.astype(np.int64)]
    _, first, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); o = np.argsort(first); back = np.empty(len(o), int); back[o] = np.arange(len(o)); first = first[o]; ids = back[inv.ravel()]
    if len(first) > 65535: raise SystemExit(f'{len(first)} corners in one mesh, 65,535 is the most')
    V = np.zeros(len(first), dtype=[('p', '<u2', 3), ('n', '<i2', 2), ('t', '<u2', 2)]); V['p'] = q[first]; V['n'] = octa(n[first]); V['t'] = u[first]
    return struct.pack('<iii6f', len(first), len(ids) - trim * 3, trim * 3, *lo, *s) + V.tobytes() + ids.astype('<u2').tobytes(), len(first)
def load(path):
    if path.endswith('/sedan3.npz'): import white; return white.car()[:2]                                                            # made from town/phone/acura
    z = np.load(path, allow_pickle=False); m = json.loads(str(z['meta'])); return z, m
def ready(name, folder):
    """A ready-made car -> its entry for the game and three levels of shell, glass and wheel."""
    z = {k: np.load(f'{folder}/{name}_{k}.npz', allow_pickle=False) for k in ('near', 'middle', 'far')}; m = json.loads(str(z['near']['info'])); mid = (m['body_lo'][1] + m['body_hi'][1]) / 2; r4 = lambda v: [round(float(q), 4) for q in v]; G = lambda p: r4([p[0], p[2], p[1] - mid]); out = []; pieces = ['door_fl', 'door_fr', 'steering']
    for k in ('near', 'middle', 'far'):
        q = z[k]; P, N, U, part, group = q['pos'].astype(float)[:, :, [0, 2, 1]], q['nrm'].astype(float)[:, :, [0, 2, 1]], q['uv'].astype(float), q['part'], q['group']; wheel = part == 4; P[~wheel] -= [0, 0, mid]; take = lambda g: [np.where((part == i) & (group == g))[0] for i in range(4)]; a, b, c = take(0), take(1), take(2); sh, gl = np.concatenate(a + b), np.concatenate(c); trim = sum(map(len, b)); W = U.copy(); W[group != 1] = -1
        out.append(dict(shell=(P[sh], N[sh], W[sh], trim), glass=(P[gl], N[gl], np.zeros((len(gl), 3, 2)), 0), wheel=(P[wheel], N[wheel], W[wheel], 0), count=[[len(i) * 3 for i in v] for v in (a, b, c)]))
    paint, trim, glass = out[0]['count']; s, ax, w = m['steering'], m['steering_axis'], m['body_hi'][0]; prof = [(y, h) for y, h in m['seat_profile'] if h]; low = min(prof, key=lambda q: abs(q[0] - s[1] + .26))[1]; back = next((y for y, h in prof if y < s[1] - .3 and h > low + .09), s[1] - .6); hip = [s[0], min(back + .15, s[1] - .38), max(low + .14, s[2] - .42)]; D_ = []
    for i, d in enumerate(m['doors']):
        o = d['outline']; side = -1 if d['part'] == 'door_fl' else 1; D_.append(dict(part=d['part'], seat='driver' if side < 0 else 'front', pivot=G([side * (abs(d['x']) - .03), o[2] - .02, (o[1] + o[3]) / 2]), axis=[0., float(side), 0.], open=62, kind='turn', shell=paint[i + 1], trim=trim[i + 1], glass=glass[i + 1]))
    D_.append(dict(part='steering', seat='', pivot=G(s), axis=r4([ax[0], ax[2], ax[1]]), open=480, kind='turn', shell=paint[3], trim=trim[3], glass=glass[3])); foot = min(max(min([h for y, h in m['floor'] if h], default=0), low - .38), low - .15)
    lens = []
    if name == 'police': (x0, y0, z0), (x1, y1, z1) = m['bar']; lens = [dict(kind=k, at=G([x1 * t, (y0 + y1) / 2, z1 - .05])) for k, t in (('red', -.8), ('red', -.45), ('white', 0), ('blue', .45), ('blue', .8))]
    return dict(name=name, width=round(w, 4), length=round((m['body_hi'][1] - m['body_lo'][1]) / 2, 4), height=round(m['body_hi'][2], 3), radius=round(m['wheel_radius'], 4), tread=round(m['tread'], 3), track=round(m['track'], 4), front=round(m['front'] - mid, 4), back=round(m['back'] - mid, 4), own=name in OWN, sheet=True, bodyIndices=paint[0], trimIndices=trim[0], glassIndices=glass[0], pieces=D_, flash=lens,
        seat=G(hip), passenger=G([-hip[0], hip[1], hip[2]]), wheel=G(s), wheelAxis=r4([ax[0], ax[2], ax[1]]), wheelSize=m['steering_radius'], floor=round(foot + .05, 3), roofInside=round(m['roof'] - .05, 3), stand=G([-(w + .45), hip[1] + .1, 0]), head=G(m['head']), tail=G(m['tail'])), out
def sheet(folder, dst):
    """The texture sheet with its mip levels, compressed for the graphics card."""
    import etcpak
    from PIL import Image
    im = {k: Image.open(f'{folder}/{k}.png').convert('RGB') for k in ('color', 'surface', 'lights', 'brakes')}; a = np.asarray(im['surface']); x = np.zeros((*a.shape[:2], 4), np.uint8); x[:, :, 0], x[:, :, 1], x[:, :, 3] = a[:, :, 0], a[:, :, 1], a[:, :, 2]; w, h = im['color'].size; mips = 1
    while min(w, h) >> mips >= 8: mips += 1                                                           # down to 8 pixels: there the pieces have run together anyway
    def chain(pic, f, n, w, h, premade=None):
        b = b''
        for k in range(n):
            q = pic.resize((max(1, w >> k), max(1, h >> k)), Image.BOX) if k else pic; q = np.asarray(q.convert('RGBA') if q.mode != 'RGBA' else q); H, W = q.shape[:2]; q = np.pad(q, ((0, -H % 4), (0, -W % 4), (0, 0)), 'edge'); b += f(q)
        return b
    bc7 = lambda q: etcpak.compress_bc7(q.tobytes(), q.shape[1], q.shape[0], None); bc1 = lambda q: etcpak.compress_bc1(q.tobytes(), q.shape[1], q.shape[0]); small = max(1, mips - 2)
    out = b'C18T' + struct.pack('<iii', w, h, mips) + chain(im['color'], bc1, mips, w, h) + chain(Image.fromarray(x, 'RGBA').resize((w // 2, h // 2), Image.BOX), bc7, mips - 1, w // 2, h // 2) + b''.join(chain(im[k], bc1, small, w // 4, h // 4) for k in ('lights', 'brakes')); open(dst, 'wb').write(out); print('sheet', w, 'x', h, mips, 'levels', round(len(out) / 1e6, 2), 'MB')
def main(dst, src, made_ready):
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
        if os.path.exists(f'{made_ready}/{name}_near.npz'): b, levels = ready(name, made_ready); body.append(b); made.append(levels); own += [dict(body=CARS.index(name), paint=COAT[name], second=COAT[name])] if name in OWN else []; continue
        z, m = load(f'{src}/{name}.npz'); parts = list(m['parts']); lamp = m['lamp_colors']; box = m['collision']; lo, hi = np.min([b['lo'] for b in box], 0), np.max([b['hi'] for b in box], 0); mid = (lo[1] + hi[1]) / 2; G = lambda p: [round(float(p[0]), 4), round(float(p[2]), 4), round(float(p[1] - mid), 4)]; way = lambda p: [round(float(p[0]), 4), round(float(p[2]), 4), round(float(p[1]), 4)]
        W = {w['part']: w for w in m['wheels']}; f, r = W['wheel_fr'], W['wheel_rr']; hinge = list(dict.fromkeys(d['part'] for d in m['doors'])) + [m['steering']['part']]; levels = []
        for L in (0, 1, 2):
            P, N, w, s, c = z[f'pos{L}'].astype(float).reshape(-1, 3, 3), z[f'nrm{L}'].astype(float).reshape(-1, 3, 3), z[f'part{L}'][::3], z[f'slot{L}'][::3], z[f'color{L}'][::3]; cols = z[f'colors{L}'].tolist(); sl = [m['slots'][i] for i in s]; k = np.array([cell(a, cols[b], lamp, name) for a, b in zip(sl, c)]); glass = np.array([a == 'glass' for a in sl]); wheel = np.isin(w, [parts.index(q) for q in W])
            P = P[:, :, [0, 2, 1]]; N = N[:, :, [0, 2, 1]]; one = w == parts.index('wheel_fr'); T = P[one] - np.array(f['centre'])[[0, 2, 1]]; P = P - [0, 0, mid]; order = []
            for q in [None] + (hinge if L == 0 else []): i = np.where((~wheel & ~np.isin(w, [parts.index(h) for h in hinge]) if L == 0 else ~wheel) if q is None else w == parts.index(q))[0]; order.append(i)
            sh = [i[~glass[i]] for i in order]; gl = [i[glass[i]] for i in order]; levels.append((P, N, k, np.concatenate(sh), np.concatenate(gl), T, N[one], k[one], [len(i) * 3 for i in sh], [len(i) * 3 for i in gl]))
        hands = [h for h in m['handholds'] if h['seat'] == 'driver']; feet = [h for h in m['footpoints'] if h['seat'] == 'driver']; seat = {q['name']: G(q['point']) for q in m['seats']}; st = m['steering']; lamps = lambda k: [G(q['point']) for q in m['lamps'] if q['kind'] == k and q['point'][0] > 0]; top_ = lambda q: [e for e in q if e[1] > max(a[1] for a in q) - .10]; spot = lambda k: (np.mean(top_(lamps(k)), 0).round(3).tolist() if lamps(k) else [0, 0, 0])
        roof = float(z['pos0'][:, 2][np.abs(z['pos0'][:, 0]) < .3].max()); top = z['pos0'][(np.abs(z['pos0'][:, 0] - m['seats'][0]['point'][0]) < .12) & (np.abs(z['pos0'][:, 1] - m['seats'][0]['point'][1]) < .15)][:, 2]
        D_ = [dict(part=q, seat=next((d['seat'] for d in m['doors'] if d['part'] == q), ''), pivot=G(m['parts'][q]['pivot']), axis=way(m['parts'][q]['axis']), open=m['parts'][q]['lim'][1], kind=m['parts'][q]['kind'], shell=levels[0][8][i + 1], trim=0, glass=levels[0][9][i + 1]) for i, q in enumerate(hinge)]; flash = [dict(kind=q['kind'], at=G(q['point'])) for q in m['lamps'] if 'flash' in q]
        body.append(dict(name=name, width=round(float(hi[0]), 4), length=round(float(hi[1] - lo[1]) / 2, 4), height=round(float(hi[2]), 3), radius=f['radius'], tread=f['width'], track=round(abs(f['centre'][0]), 4), front=round(f['centre'][1] - mid, 4), back=round(r['centre'][1] - mid, 4), own=name in OWN, sheet=False, bodyIndices=levels[0][8][0], trimIndices=0, glassIndices=levels[0][9][0], pieces=D_, flash=flash,
            seat=seat['driver'], passenger=seat.get('front', seat['driver']), wheel=G(st['pivot']), wheelAxis=way(st['axis']), wheelSize=round(float(np.linalg.norm(np.array(hands[0]['point']) - st['pivot'])), 3), floor=round(min(q['point'][2] for q in feet), 3), roofInside=round(float(top[top > m['seats'][0]['point'][2] + .5].min()), 3), stand=G(m['stand']['left']), head=spot('head'), tail=spot('tail') if lamps('tail') else spot('brake')))
        if name in OWN: own.append(dict(body=CARS.index(name), paint=m['colors'][0]['accent'], second=m['colors'][0]['trim']))
        made.append(levels)
    n = len(FIXED) + len(cells) + len(LAST)
    if n > 255: raise SystemExit('too many colours')
    pal = [dict(color=[188, 188, 188], surface=[round(q * 255) for q in SURFACE['carpaint']])] * 3 + [dict(color=rgb(c if c[0] == '#' else '#808080'), surface=[round(q * 255) for q in DEEP.get(c, SURFACE.get(s, SURFACE['plastic']))]) for s, c in cells] + [dict(color=c, surface=[round(q * 255) for q in SURFACE['lamp']]) for c in ([150, 14, 14], [226, 226, 218], [118, 12, 12])]
    out = b''; tell = []
    for b, levels in zip(body, made):
        t = []; T_ = []; spot = lambda k: np.repeat(np.c_[(np.where(k < 0, k + n, k) + .5) / n, np.full(len(k), .5)][:, None], 3, 1)
        for l in levels:
            if isinstance(l, dict): q = [(*l[k][:2], np.where(l[k][2] < 0, [.5 / n, .5], l[k][2]), l[k][3]) for k in ('shell', 'glass', 'wheel')]
            else: P, N, k, sh, gl, T, TN, Tk, _, _ = l; q = [(P[sh], N[sh], spot(k[sh]), 0), (P[gl], N[gl], spot(k[gl]), 0), (T, TN, spot(Tk), 0)]
            for a in map(lambda v: pack(*v), q): out += a[0]; t.append(a[1])
            T_.append(len(q[0][0]) + len(q[1][0]) + 4 * len(q[2][0]))
        tell.append((b['name'], T_, t))
    head = json.dumps(dict(cells=n, color=[q for e in pal for q in e['color']], surface=[q for e in pal for q in e['surface']], paints=[q for c in PAINTS for q in rgb(c)], own=[dict(body=o['body'], paint=rgb(o['paint']), second=rgb(o['second'])) for o in own], bodies=body), separators=(',', ':')).encode()
    dst = dst if dst.endswith('.bytes') else dst + '/Assets/StreamingAssets/Cars18/fleet.bytes'; os.makedirs(os.path.dirname(dst), exist_ok=True); open(dst, 'wb').write(b'C18G' + struct.pack('<i', len(head)) + head + out)
    if any(b['sheet'] for b in body): sheet(made_ready, os.path.dirname(dst) + '/sheet.bytes')
    for a, b, c in tell: print(f'{a:10} triangles {b}  corners {c}')
    print(n, 'palette cells,', round(os.path.getsize(dst) / 1e6, 2), 'MB', dst); return body
if __name__ == '__main__': main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else D + '/out', sys.argv[3] if len(sys.argv) > 3 else D + '/ready/out')
