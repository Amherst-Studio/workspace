"""Turns the ready-made cars (cars.json) into the town's own form: out/<name>.npz with three levels, and one texture sheet for all of them.
   uv run --no-project --with numpy --with scipy --with shapely --with pillow python town/vehicles/ready/ready.py <folder with the unpacked glTF folders> [out folder]
   then blender -b -P town/vehicles/ready/levels.py -- <out folder>   (middle and far level)
Space: x right, y ahead, z up, metres; y = 0 midway between the axles, z = 0 on the road.
Groups of triangles: paint (takes the town's colours), trim (texture sheet), glass. Parts: body, door_fl, door_fr, steering, wheel."""
import sys, os, json
import numpy as np, shapely
from shapely.ops import unary_union
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from gl import load, patches
PARTS = ['body', 'door_fl', 'door_fr', 'steering', 'wheel']; GROUPS = ['paint', 'trim', 'glass']
SIDE = 4096; GAP = 8                                                                              # the sheet, and the seam between two pieces on it
HALF = ('Interior', 'BOTTOM_GT')                                                        # sheets kept at half size
def same(f, seen={}):
    """The cars share most of their pictures: one path for all copies of a file."""
    import hashlib
    if f is None: return None
    f = f.replace('\\', '/')
    if f not in seen: seen[f] = hashlib.md5(open(f, 'rb').read()).hexdigest()
    return seen[f]
def role(q, livery):
    n, m = q['name'].lower(), q['mat']
    if 'badge' in m.lower() or 'badge' in n: return None                                          # maker's marks stay off, invented ones too
    if 'numberplate' in m.lower(): return 'plate'
    if 'odymat' in m: return 'livery' if livery else 'paint'
    if 'Lights_and_Glass' in m:
        if 'glass' in n.split('_ucb')[0] or 'windshield' in n:
            if 'tail' in n: return 'tail'
            return 'glass'
        if 'brake' in n or 'tail' in n: return 'tail'
        if 'headlight' in n: return 'head'
        return 'lamp'
    return 'trim'
def cut(q, poly, keep):
    """Splits triangles along the outline of a door, seen from the side. keep: which triangles take part. -> inside, outside (P, N, uv)"""
    P, N, U = q['P'], q['N'], q['uv']; T = shapely.polygons(shapely.linearrings(np.concatenate([P[:, [0, 1, 2, 0]][:, :, 1:]], 1))); flat = shapely.area(T) < 1e-9
    C = shapely.points(P.mean(1)[:, 1:]); inn = np.where(flat, shapely.contains(poly, C), shapely.contains(poly.buffer(1e-5), T)) & keep; out = ~inn & (~keep | np.where(flat, ~shapely.contains(poly, C), ~shapely.intersects(poly.buffer(-1e-5), T))); mid = np.where(~inn & ~out)[0]; A, B = [(P[inn], N[inn], U[inn])], [(P[out], N[out], U[out])]
    for i in mid:
        for shape, to in ((T[i].intersection(poly), A), (T[i].difference(poly), B)):
            t = [g for g in shapely.get_parts(shapely.constrained_delaunay_triangles(shape)) if g.area > 1e-8] if shape.area > 1e-8 else []
            if not t: continue
            X = np.array([shapely.get_coordinates(g)[:3] for g in t]); a, b, c = P[i][:, 1:]; M = np.linalg.inv(np.c_[b - a, c - a]); w = (X - a) @ M.T; W = np.concatenate([1 - w.sum(2, keepdims=True), w], 2); n = W @ N[i]; to.append((W @ P[i], n / np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9), W @ U[i]))
    return [tuple(np.concatenate(v) for v in zip(*s)) for s in (A, B)]
def door(body, glass, wheel_y, hint, side):
    """Outline of a front door from the side: the panel between its grooves, and the window with its frame."""
    P = body['P'] * [side, 1, 1]; best = None
    for angle in (12, 16, 20, 25, 30):
        lab, n = patches(P, angle); a = .5 * np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1); m = P.mean(1)
        for k in np.unique(lab[(m[:, 0] > .5) & (np.abs(n[:, 0]) > .6)]):
            i = lab == k; y = P[i][:, :, 1]
            if hint and (abs(y.min() - hint[0]) > .06 or abs(y.max() - hint[1]) > .06): continue
            if m[i, 0].min() > .4 and .7 < np.ptp(y) < 1.7 and y.min() < wheel_y - .3 and y.max() > wheel_y + .1 and (best is None or a[i].sum() > best[0]): best = (a[i].sum(), i, angle)
    if best is None: raise SystemExit('no door found: give its seams in cars.json')
    T = P[best[1]]; panel = unary_union([shapely.Polygon(t[:, 1:]).buffer(.001) for t in T]); y0, _, y1, _ = panel.bounds; g = glass['P'] * [side, 1, 1]; pane = unary_union([shapely.Polygon(t[:, 1:]).buffer(.001) for t in g])
    frame = pane.buffer(.045, join_style='mitre').intersection(shapely.box(y0, pane.bounds[1] - .3, y1, 9)); belt = shapely.box(max(y0, pane.bounds[0] - .02), pane.bounds[1] - .12, min(y1, pane.bounds[2] + .02), pane.bounds[1] + .05); s = unary_union([panel, frame, belt]).buffer(.03).buffer(-.03); s = max(shapely.get_parts(s), key=lambda q: q.area); return shapely.Polygon(s.exterior).simplify(.002), float(np.median(T[:, :, 0])), best[2]
def rim(P, poly, side, depth):
    """A strip inwards from the cut edge, so that neither the door nor its opening is paper thin."""
    e = np.concatenate([P[:, [0, 1]], P[:, [1, 2]], P[:, [2, 0]]]); near = shapely.distance(poly.exterior, shapely.points(e[:, :, 1:].reshape(-1, 2))).reshape(-1, 2).max(1) < 4e-4; e = e[near & (np.linalg.norm(e[:, 0] - e[:, 1], axis=1) > 1e-4) & ((e[:, :, 0] * side).min(1) > .4)]
    if not len(e): return np.zeros((0, 3, 3)), np.zeros((0, 3, 3))
    f = e - [side * depth, 0, 0]; Q = np.concatenate([np.stack([e[:, 0], e[:, 1], f[:, 1]], 1), np.stack([e[:, 0], f[:, 1], f[:, 0]], 1)]); n = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; return Q, np.repeat(n[:, None], 3, 1)
def car(name, row, R):
    g, raw = load(f'{R}/{row["folder"]}'); mats = {m['name']: m for m in g['materials']}; img = lambda m, k: (lambda t: f'{R}/{row["folder"]}/' + g['images'][g['textures'][t['index']]['source']]['uri'] if t else None)(mats[m].get('pbrMetallicRoughness', {}).get(k))
    W = [q for q in raw if 'wheel' in q['name'].lower() and 'steering' not in q['name'].lower()]; box = lambda q: (q['P'].reshape(-1, 3).min(0), q['P'].reshape(-1, 3).max(0)); mid = np.array([np.mean(box(q), 0) for q in W]); assert len(W) == 4, name; at = np.array([mid[:, 0].mean(), (mid[:, 1].min() + mid[:, 1].max()) / 2, np.mean([box(q)[0][2] for q in W])])
    for q in raw: q['P'] = q['P'] - at
    mid = mid - at; radius = float(np.mean([(np.ptp(q['P'][..., 1]) + np.ptp(q['P'][..., 2])) / 4 for q in W])); tread = float(np.mean([np.ptp(q['P'][..., 0]) for q in W])); track = float(np.abs(mid[:, 0]).mean()); front, back = float(mid[mid[:, 1] > 0, 1].mean()), float(mid[mid[:, 1] < 0, 1].mean())
    livery = any(img(q['mat'], 'baseColorTexture') for q in raw if 'odymat' in q['mat']); S = next(q for q in raw if 'teering' in q['name']); body = max((q for q in raw if 'odymat' in q['mat'] and 'body' in q['name'].lower()), key=lambda q: len(q['P'])); pane = [q for q in raw if role(q, livery) == 'glass' and ('driver' in q['name'].lower() or 'passenger' in q['name'].lower() or 'passanger' in q['name'].lower())]
    sw = S['P'].reshape(-1, 3); c = (sw.min(0) + sw.max(0)) / 2; _, _, V = np.linalg.svd(sw - sw.mean(0), full_matrices=False); axis = V[2] * (-1 if V[2][1] > 0 else 1); size = float(np.linalg.norm(sw - c, axis=1).max())
    tri = []; put = lambda P, N, U, part, group, sheet: tri.append((P, N, U, part, group, sheet)) if len(P) else None; doors = []; lines = {}
    for side, part in ((-1, 'door_fl'), (1, 'door_fr')):
        mine = min(pane, key=lambda q: -side * q['P'][..., 0].mean()); poly, x, angle = door(body, mine, c[1], row.get('door'), side); lines[part] = (side, poly, x); doors.append(dict(part=part, outline=[round(v, 3) for v in poly.bounds], x=round(x * side, 3), angle=angle))
    _, vert = np.unique(np.round(body['P'].reshape(-1, 3) / .0004).astype(np.int64), axis=0, return_inverse=True)
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    v = vert.reshape(-1, 3); comp = connected_components(coo_matrix((np.ones(len(v) * 2), (np.r_[v[:, 0], v[:, 1]], np.r_[v[:, 1], v[:, 2]])), shape=(v.max() + 1,) * 2), directed=False)[1][v[:, 0]]; mirror = np.zeros(len(v), int)
    for k in np.unique(comp):
        i = comp == k; b = body['P'][i].reshape(-1, 3)
        for part, (side, poly, x) in lines.items():
            if (b[:, 0] * side).max() > x + .06 and np.ptp(b[:, 1]) < .5 and np.ptp(b[:, 2]) < .4 and poly.bounds[0] < b[:, 1].mean() < poly.bounds[2] + .15 and b[:, 2].mean() > .6: mirror[i] = PARTS.index(part)
    for q in raw:
        r = role(q, livery)
        if r is None: continue
        src = q['mat']; pbr = mats[src].get('pbrMetallicRoughness', {}); sheet = (img(src, 'baseColorTexture'), img(src, 'metallicRoughnessTexture'), 'livery' if r == 'livery' else src, r if r in ('head', 'tail', 'paint', 'livery') else 'trim', 1. if 'Tire' in src else round(pbr.get('metallicFactor', 1.), 1), 1. if 'Tire' in src else round(pbr.get('roughnessFactor', 1.), 1)); group = {'paint': 'paint', 'glass': 'glass'}.get(r, 'trim')
        if any(q is w for w in W):
            if q is W[int(np.argmin([abs(m[0] - track) + abs(m[1] - front) for m in mid]))]: put(q['P'] - mid[[w is q for w in W].index(True)], q['N'], q['uv'], 'wheel', group, sheet)
            continue
        if 'caliper' in q['name'].lower(): continue                                               # would stand still in a turning wheel
        if q is S: put(q['P'], q['N'], q['uv'], 'steering', group, sheet); continue
        if r == 'plate':
            b = q['P'].reshape(-1, 3); lo, hi = b.min(0), b.max(0); y, back_ = (lo[1] + hi[1]) / 2, (lo[1] + hi[1]) < 0; s = -1 if back_ else 1; n = np.cross(q['P'][:, 1] - q['P'][:, 0], q['P'][:, 2] - q['P'][:, 0]).sum(0); n /= np.linalg.norm(n); n *= np.sign(n[1]) * s; cx = (lo[0] + hi[0]) / 2; h = (hi[2] - lo[2]) / 2; u = np.array([0, 0, 1.]) - n * n[2]; u /= np.linalg.norm(u); w_ = np.cross(u, n); o = np.array([cx, y, (lo[2] + hi[2]) / 2]) + n * .004; K = lambda a, e: o + w_ * a * (hi[0] - lo[0]) / 2 + u * e * h; Q = np.array([[K(-1, -1), K(1, -1), K(1, 1)], [K(-1, -1), K(1, 1), K(-1, 1)]]); put(Q, np.tile(n, (2, 3, 1)), np.array([[[0, 1], [1, 1], [1, 0]], [[0, 1], [1, 0], [0, 0]]], float), 'body', 'trim', ('plate:' + name, None, 'plate', 'plate', 0., .4)); continue
        rest = (q['P'], q['N'], q['uv'])
        if q is body and mirror.any():
            for k in (1, 2): i = mirror == k; put(rest[0][i], rest[1][i], rest[2][i], PARTS[k], group, sheet)
            i = mirror == 0; rest = tuple(a[i] for a in rest)
        for part, (side, poly, x) in lines.items():
            if not (q is body or any(q is p for p in pane) or 'interior' in q['name'].lower() or 'trim' in q['name'].lower() or 'bottom' in q['name'].lower().split('_ucb')[0]): continue
            deep = x - (.17 if q is body or any(q is p for p in pane) else .13); d = dict(P=rest[0], N=rest[1], uv=rest[2]); keep = (rest[0][:, :, 0] * side).min(1) > deep
            if any(q is p for p in pane): keep &= True
            a, rest = cut(d, poly, keep); put(*a, part, group, sheet)
            if q is body:
                for shell, to in ((a[0], part), (rest[0], 'body')): E = rim(shell, poly, side, .07); put(*E, np.zeros((len(E[0]), 3, 2)), to, 'paint', sheet if group == 'paint' else sheet)
        put(*rest, 'body', group, sheet)
    A = np.concatenate([t[0].reshape(-1, 3) for t in tri if t[3] != 'wheel']); X = [t for t in tri if t[4] in ('paint', 'trim') and t[3] in ('body', 'door_fl') and t[5][3] in ('paint', 'livery')]; low = np.concatenate([t[0].reshape(-1, 3) for t in X]); wide = float(max(x for _, _, x in lines.values()))
    ends = low.min(0)[1], low.max(0)[1]; lamp = lambda r: (lambda p: p[(p[:, 0] > .1) & ((p[:, 1] < ends[0] + .5) if r == 'tail' else (p[:, 1] > ends[1] - .7)) & (p[:, 2] < 1.4)])(np.concatenate([t[0].reshape(-1, 3) for t in tri if t[5][3] == r] or [np.zeros((0, 3))])); bar = [q['P'].reshape(-1, 3) for q in raw if 'lightbar' in q['name'].lower()]; spot = lambda r: [round(float(v), 3) for v in (lamp(r).min(0) + lamp(r).max(0)) / 2]
    inside = np.concatenate([q['P'] for q in raw if 'nterior' in q['name'] or 'nterior' in q['mat']]); n = np.cross(inside[:, 1] - inside[:, 0], inside[:, 2] - inside[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; m = inside.mean(1); area = .5 * np.linalg.norm(np.cross(inside[:, 1] - inside[:, 0], inside[:, 2] - inside[:, 0]), axis=1)
    def top(x, y, lo, hi, up=True):
        """Height of the first surface met from above (or below) at a place."""
        T = inside if up else body['P']; a, b, c_ = T[:, 0, :2], T[:, 1, :2], T[:, 2, :2]; d = (b[:, 0] - a[:, 0]) * (c_[:, 1] - a[:, 1]) - (c_[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1]); d = np.where(abs(d) < 1e-12, 1e-12, d); u = ((x - a[:, 0]) * (c_[:, 1] - a[:, 1]) - (c_[:, 0] - a[:, 0]) * (y - a[:, 1])) / d; w = ((b[:, 0] - a[:, 0]) * (y - a[:, 1]) - (x - a[:, 0]) * (b[:, 1] - a[:, 1])) / d; h = (u >= 0) & (w >= 0) & (u + w <= 1); z = (T[:, 0, 2] + u * (T[:, 1, 2] - T[:, 0, 2]) + w * (T[:, 2, 2] - T[:, 0, 2]))[h]; z = z[(z > lo) & (z < hi)]; return float(z.max()) if len(z) else None
    seat = [(y, top(c[0], y, .25, c[2] - .02)) for y in np.arange(c[1] - .2, c[1] - 1.1, -.02)]
    info = dict(name=name, wheel_radius=radius, tread=tread, track=track, front=front, back=back, steering=[round(float(v), 4) for v in c], steering_axis=[round(float(v), 4) for v in axis], steering_radius=round(size, 4), half_width=round(wide, 4), lo=A.min(0).round(4).tolist(), hi=A.max(0).round(4).tolist(), body_lo=low.min(0).round(4).tolist(), body_hi=low.max(0).round(4).tolist(), livery=livery, bar=[np.min([b.min(0) for b in bar], 0).round(3).tolist(), np.max([b.max(0) for b in bar], 0).round(3).tolist()] if bar else None, head=spot('head'), tail=spot('tail'), doors=doors, seat_profile=[(round(float(y), 2), z and round(z, 3)) for y, z in seat], roof=top(c[0], c[1] - .5, 1., 9, False), floor=[(round(float(y), 2), (lambda z: z and round(z, 3))(top(c[0], y, .05, .75))) for y in np.arange(c[1], c[1] + .8, .1)])
    return tri, info
# lettering that does not belong in this town: a film quote on the police doors, a New York precinct on the ambulance. Thousandths of the picture.
WIPE = {'Trinity_03_bodymat': [(430, 354, 490, 375), (433, 908, 490, 931)], 'Shvan92_bodymat': [(168, 383, 198, 392), (168, 907, 199, 918), (935, 542, 948, 587)]}
def clean(f):
    im = Image.open(f).convert('RGB'); k = im.size[0] / 1000
    for n, L in WIPE.items():
        if n in f:
            for b in L: b = [round(v * k) for v in b]; im.paste(im.getpixel((b[0], b[1])), b)
    return im
def sheet(all_):
    """One texture for everything that is not paint or glass: only the used pieces of every source sheet. -> images, function(uv, sheet) -> uv"""
    from scipy.ndimage import label, find_objects
    use = {}; cache = {}; first = {}
    def key(s): return first.setdefault((same(s[0]) if s[0] and not s[0].startswith('plate:') else s[0], same(s[1]), *s[2:]), s)
    for tri, _ in all_.values():
        for P, N, U, part, group, s in tri:
            if group == 'trim': use.setdefault(key(s), []).append(U)
    jobs = []; where = {}
    for s, L in use.items():
        U = np.concatenate(L); U = U - np.floor(U.mean(1))[:, None]; base = plate(s[0][6:]) if s[0] and s[0].startswith('plate:') else clean(s[0]) if s[0] else None; mask = Image.open(s[1]).convert('RGB') if s[1] else None; w, h = (base or mask).size; k = .5 if any(q in s[2] for q in HALF) and max(w, h) > 1024 else 1.; k = 1432 / w if s[3] == 'livery' else k; w, h = int(w * k), int(h * k); hit = np.zeros((h // 4 + 2, w // 4 + 2), bool); lo, hi = np.floor(np.clip(U.min(1), 0, 1) * [w, h] / 4).astype(int), np.ceil(np.clip(U.max(1), 0, 1) * [w, h] / 4).astype(int)
        for a, b in zip(lo, hi): hit[a[1]:b[1] + 1, a[0]:b[0] + 1] = True
        lab, n = label(hit, np.ones((3, 3))); boxes = [[o[1].start * 4, o[0].start * 4, min(o[1].stop * 4, w), min(o[0].stop * 4, h)] for o in find_objects(lab)]
        again = True
        while again:
            again = False
            for i in range(len(boxes)):
                for j in range(i + 1, len(boxes)):
                    a, b = boxes[i], boxes[j]
                    if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]: boxes[i] = [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])]; boxes.pop(j); again = True; break
                if again: break
        im = [base.resize((w, h), Image.LANCZOS) if base else Image.new('RGB', (w, h), (255, 255, 255)), mask.resize((w, h), Image.LANCZOS) if mask else None]; cache[s] = (w, h, boxes)
        for b in boxes: jobs.append((s, b, im))
    for s, (w, h, boxes) in sorted(cache.items(), key=lambda q: -sum((b[2] - b[0]) * (b[3] - b[1]) for b in q[1][2])): print(f'{s[2][:34]:34} {s[3]:7}', w, h, 'used', round(sum((b[2] - b[0]) * (b[3] - b[1]) for b in boxes) / 1e6, 2), 'million of', round(SIDE * SIDE / 1e6, 1))
    jobs.sort(key=lambda j: (-(j[1][3] - j[1][1]), -(j[1][2] - j[1][0]))); sky = [(0, 0, SIDE)]                              # skyline: x, height, width
    color, surface, glow = np.zeros((SIDE, SIDE, 3), np.uint8), np.zeros((SIDE, SIDE, 3), np.uint8), np.zeros((2, SIDE // 4, SIDE // 4, 3), np.float32); surface[:, :, 1] = 255; high = 0
    for s, b, im in jobs:
        w, h = b[2] - b[0] + 2 * GAP, b[3] - b[1] + 2 * GAP; w, h = (w + 3) // 4 * 4, (h + 3) // 4 * 4; best = None
        for i, (x, y, _) in enumerate(sky):
            if x + w > SIDE: break
            j, top = i, y
            while j < len(sky) and sky[j][0] < x + w: top = max(top, sky[j][1]); j += 1
            if best is None or (top + h, x) < best[:2]: best = (top + h, x, top)
        if best is None or best[0] > SIDE: raise SystemExit('the sheet is full')
        y1, x, y = best; new = [(a, c, d) for a, c, d in sky if a + d <= x or a >= x + w]
        for a, c, d in sky:
            if a < x < a + d: new.append((a, c, x - a))
            if a < x + w < a + d: new.append((x + w, c, a + d - x - w))
        new.append((x, y1, w)); sky = sorted(new); high = max(high, y1); where.setdefault(s, []).append((b, x + GAP, y + GAP)); W, H, _ = cache[s]
        X, Y = np.clip(np.arange(w) - GAP + b[0], 0, W - 1), np.clip(np.arange(h) - GAP + b[1], 0, H - 1); c = np.asarray(im[0])[Y][:, X].astype(np.float32) / 255; color[y:y + h, x:x + w] = np.round(c * 255); m = np.asarray(im[1])[Y][:, X].astype(np.float32) / 255 if im[1] else np.ones(c.shape, np.float32); metal = m[:, :, 2] * s[4] if im[1] else np.full(c.shape[:2], s[4]); rough = np.clip(m[:, :, 1] * s[5], .05, 1); surface[y:y + h, x:x + w] = np.round(np.stack([metal, np.clip(m[:, :, 0] if im[1] else np.ones(c.shape[:2]), 0, 1), 1 - rough], 2) * 255)
        if s[3] in ('head', 'tail'):
            red = np.clip((c[:, :, 0] - 1.6 * np.maximum(c[:, :, 1], c[:, :, 2])) * 3, 0, 1) if s[3] == 'tail' else np.clip(1 - 4 * (c.max(2) - c.min(2)), 0, 1) * c.max(2); q = red.reshape(h // 4, 4, w // 4, 4).mean((1, 3)) if s[3] == 'tail' else red.reshape(h // 4, 4, w // 4, 4).mean((1, 3)); t = np.s_[y // 4:(y + h) // 4, x // 4:(x + w) // 4]
            if s[3] == 'tail': glow[0][t] = q[:, :, None] * np.array([19, 0, 0.]) / 255; glow[1][t] = q[:, :, None] * np.array([255, 3, 1.]) / 255
            else: glow[0][t] = glow[1][t] = q[:, :, None] * np.array([168, 160, 146.]) / 255
    tall = -(-high // 512) * 512; color, surface, glow = color[:tall], surface[:tall], glow[:, :tall // 4]
    def place(U, s):
        s = key(s); W, H, _ = cache[s]; U = U - np.floor(U.mean(1))[:, None]; m = np.clip(U.mean(1), 0, 1) * [W, H]; out = np.zeros_like(U); done = np.zeros(len(U), bool)
        for b, x, y in where[s]:
            i = ~done & (m[:, 0] >= b[0] - 1) & (m[:, 0] <= b[2] + 1) & (m[:, 1] >= b[1] - 1) & (m[:, 1] <= b[3] + 1); out[i] = (U[i] * [W, H] - [b[0], b[1]] + [x, y]) / [SIDE, tall]; done |= i
        assert done.all(), s; return out
    return (color, surface, np.clip(glow, 0, 1)), place, high
def plate(name):
    im = Image.new('RGB', (256, 128), '#e9e9e4'); d = ImageDraw.Draw(im); k = sum(map(ord, name)) % 90 + 10; f = lambda s: ImageFont.load_default(s); d.rounded_rectangle([3, 3, 252, 124], 10, outline='#8a2a2c', width=3); d.text((128, 22), 'AFTERHOURS', '#8a2a2c', f(20), 'mm'); d.text((128, 76), f'AH {k:03d}', '#8a2a2c', f(62), 'mm'); return im
def main(R, O):
    from concurrent.futures import ProcessPoolExecutor
    T = json.load(open(D + '/cars.json'))['cars']; os.makedirs(O, exist_ok=True)
    with ProcessPoolExecutor(4) as x: all_ = {n: q for n, q in zip(T, x.map(car, T, T.values(), [R] * len(T)))}
    (color, surface, glow), place, high = sheet(all_)
    Image.fromarray(color).save(O + '/color.png'); Image.fromarray(surface).save(O + '/surface.png')
    for i, n in enumerate(('lights', 'brakes')): Image.fromarray(np.round(glow[i] * 255).astype(np.uint8)).save(f'{O}/{n}.png')
    for n, (tri, info) in all_.items():
        P = np.concatenate([t[0] for t in tri]); N = np.concatenate([t[1] for t in tri]); U = np.concatenate([place(t[2], t[5]) if t[4] == 'trim' else np.zeros_like(t[2]) for t in tri]); part = np.concatenate([np.full(len(t[0]), PARTS.index(t[3]), np.uint8) for t in tri]); group = np.concatenate([np.full(len(t[0]), GROUPS.index(t[4]), np.uint8) for t in tri]); names = sorted({(t[5][2], t[5][3]) for t in tri}); kind = np.concatenate([np.full(len(t[0]), names.index((t[5][2], t[5][3])), np.uint8) for t in tri])
        np.savez_compressed(f'{O}/{n}_near.npz', pos=P.astype(np.float32), nrm=N.astype(np.float32), uv=U.astype(np.float32), part=part, group=group, kind=kind, kinds=np.array(['|'.join(k) for k in names]), info=np.array(json.dumps(info))); print(n, len(P) - (part == 4).sum(), '+ 4 x', (part == 4).sum(), 'triangles', {g: int((group == i).sum()) for i, g in enumerate(GROUPS)}, {q: int((part == i).sum()) for i, q in enumerate(PARTS)}); None
    print('sheet', SIDE, 'x', color.shape[0], 'used to', high)
if __name__ == '__main__': main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else D + '/out')
