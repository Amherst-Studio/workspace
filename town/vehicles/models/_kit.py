"""Shared kit for the vehicle makers. Metres; X right, Y FORWARD, Z up; origin on the ground, midway between the axles.
A vehicle is a set of parts. All parts are modelled in place, in the coordinates of the vehicle at rest; each knows its pivot, axis, limits and parent, so the game can turn it."""
import sys, os, math, random
D = os.path.dirname(os.path.abspath(__file__)); G = D + '/../../geo/lib'; sys.path[:0] = [G, D]
import numpy as np, mesh
from mesh import Mesh
NEW = ['rubber', 'fabric', 'plastic', 'carpaint', 'chrome', 'lamp']                                                # surfaces a vehicle needs and a building does not; they follow the building slots
for n_, s_ in zip(NEW, (.18, .12, .38, .86, .9, .88)):
    if n_ not in mesh.SLOTS: mesh.SLOTS.append(n_); mesh.SMOOTH[n_] = s_
BLACK, DARK, GREY, STEEL, ALU, TYRE = '#17181a', '#2a2c2f', '#5c6064', '#85898c', '#b4b8ba', '#1b1b1c'
LAMP = dict(head='#f3f1e4', tail='#a01616', brake='#c01a1a', turn='#d97a14', reverse='#e4e6e4', side='#c98a1c', blue='#1c3fd0', red='#d01c1c', white='#f8f8f4', plate='#efe9c8', roof='#f2d66a')   # colour tells the kind
X, Y, Z = np.eye(3)
def v(*a): return np.array(a, float)
def unit(a): a = np.asarray(a, float); return a / np.linalg.norm(a)
def rot(p, c, ax, deg):
    """Points p turned round the axis ax through c."""
    p = np.asarray(p, float) - c; k = unit(ax); a = math.radians(deg); return p * math.cos(a) + np.cross(k, p) * math.sin(a) + np.outer(p @ k, k).reshape(p.shape) * (1 - math.cos(a)) + c

class Vehicle:
    mesh = Mesh
    def __init__(s, name, what): s.name = name; s.what = what; s.parts = {}; s.lod = [{}, {}, {}]; s.meta = {}; s.part('body')
    def part(s, name, pivot=(0, 0, 0), axis=(1, 0, 0), parent=None, kind='turn', lim=None):
        """kind: fixed, spin (wheels), turn (lim in degrees), slide (lim in metres along the axis). A positive turn follows the right hand round the axis."""
        s.parts[name] = dict(pivot=[round(float(c), 4) for c in pivot], axis=[round(float(c), 5) for c in unit(axis)], parent=None if name == 'body' else parent or 'body', kind='fixed' if name == 'body' else kind, lim=lim)
    def m(s, part, lod):
        assert part in s.parts, part
        return s.lod[lod].setdefault(part, s.mesh(part))
    def save(s, path):
        import json
        d = {}; T = []; order = list(s.parts)
        for i, L in enumerate(s.lod):
            A = [(order.index(n), L[n].arrays()) for n in order if n in L and (L[n].f or getattr(L[n], 'ex', None))]; cols = sorted({c for _, a in A for c in a['colors'].tolist()}); id_ = {c: k for k, c in enumerate(cols)}
            for k in ('pos', 'nrm', 'uv', 'slot'): d[f'{k}{i}'] = np.concatenate([a[k] for _, a in A])
            d[f'color{i}'] = np.concatenate([np.array([id_[c] for c in a['colors'].tolist()], np.uint16)[a['color']] for _, a in A]); d[f'colors{i}'] = np.array(cols); d[f'part{i}'] = np.concatenate([np.full(len(a['pos']), k, np.uint8) for k, a in A]); T.append(len(d[f'pos{i}']) // 3)
        P = d['pos0']; s.meta.update(name=s.name, what=s.what, lods=3, tris=T, lo=[round(float(c), 3) for c in P.min(0)], hi=[round(float(c), 3) for c in P.max(0)], size=[round(float(c), 3) for c in P.max(0) - P.min(0)], parts=s.parts, slots=mesh.SLOTS, lamp_colors={c: k for k, c in LAMP.items()})
        import _age
        for i in range(3): d[f'age{i}'] = _age.wear(d[f'pos{i}'], d[f'nrm{i}'], d[f'slot{i}'], d[f'part{i}'], order, mesh.SLOTS, s.meta)
        s.meta.update(ages=_age.AGES, dirt_color=_age.DIRT, rust_color=_age.RUST); d['meta'] = np.array(json.dumps(s.meta)); os.makedirs(os.path.dirname(path), exist_ok=True); np.savez_compressed(path, **d); return s.meta

# ---- shapes
def quads(m, R, slot, color, smooth=True, close=True, inside=None, flip=None):
    """Skin between loops of equal length. Faces look away from the middle of each loop (or from inside), by a vote over the whole skin."""
    F = []; vote = 0.; n = len(R[0])
    for k in range(len(R) - 1):
        A, B = np.asarray(R[k], float), np.asarray(R[k + 1], float); c = (A.mean(0) + B.mean(0)) / 2 if inside is None else np.asarray(inside[k] if np.ndim(inside) > 1 else inside, float)
        for i in range(n if close else n - 1):
            j = (i + 1) % n; q = [A[i], A[j], B[j], B[i]]; w = np.cross(q[2] - q[0], q[3] - q[1]); vote += w @ (sum(q) / 4 - c); F.append(q)
    rev = vote < 0 if flip is None else flip
    for q in F:
        q = q[::-1] if rev else q; keep = [q[0]]
        for p in q[1:]:
            if np.linalg.norm(p - keep[-1]) > 1e-6: keep.append(p)
        if len(keep) > 2 and np.linalg.norm(keep[0] - keep[-1]) < 1e-6: keep.pop()
        if len(keep) == 4 and abs(np.dot(np.cross(keep[1] - keep[0], keep[2] - keep[0]), keep[3] - keep[0])) > 1e-7: m.poly(keep[:3], slot, color, smooth); m.poly([keep[0], keep[2], keep[3]], slot, color, smooth)
        elif len(keep) > 2: m.poly(keep, slot, color, smooth)
def face(m, p, out, slot, color, smooth=False):
    """Flat face with its outside towards out (a direction)."""
    p = [np.asarray(q, float) for q in p]; w = sum(np.cross(p[i] - p[0], p[(i + 1) % len(p)] - p[0]) for i in range(len(p))); m.poly(p if w @ np.asarray(out, float) > 0 else p[::-1], slot, color, smooth)
def two(m, p, slot, color): m.poly(p, slot, color); m.poly(list(reversed(list(p))), slot, color)
def curve(P, k=6):
    """Smooth line through the points."""
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for t in np.arange(k) / k: out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [P[-1]])
def pipe(m, P, r, n=8, slot='metal', color=STEEL, caps=True, flat=1., up=None, close=False):
    """Tube along a line. r: one radius or one per point; flat squeezes it across."""
    P = np.asarray(P, float); N = len(P); r = np.broadcast_to(np.asarray(r, float), (N,)); T = [unit((P[(i + 1) % N] if close or i < N - 1 else P[i]) - (P[i - 1] if close or i else P[i])) for i in range(N)]
    u = unit(np.cross(T[0], Z if up is None and abs(T[0][2]) < .9 else X if up is None else up)); R = []
    for i in range(N): u = unit(u - T[i] * (u @ T[i])); w = np.cross(T[i], u); R.append([P[i] + r[i] * (math.cos(2 * math.pi * k / n) * u * flat + math.sin(2 * math.pi * k / n) * w) for k in range(n)])
    if close: R.append(R[0])
    quads(m, R, slot, color, n > 4)
    if caps and not close: face(m, R[0], -T[0], slot, color); face(m, R[-1], T[-1], slot, color)
def rod(m, a, b, r, n=8, slot='metal', color=STEEL, caps=True, r1=None): pipe(m, [a, b], [r, r if r1 is None else r1], n, slot, color, caps)
def turned(m, c, prof, seg=24, slot='metal', color=STEEL, axis=X, closed=False, inside=None, smooth=True, arc=None, caps=False):
    """Turned round an axis through c (X unless told otherwise). prof: (along, radius). inside: the (along, radius) the faces look away from."""
    c = np.asarray(c, float); ax = unit(axis); u = unit(np.cross(ax, Z) if abs(ax[2]) < .9 else np.cross(ax, Y)); w = np.cross(ax, u); P = list(prof) + ([prof[0]] if closed else []); a0, a1 = arc or (0, 360); full = arc is None; K = seg if full else seg + 1
    A = [math.radians(a0 + (a1 - a0) * i / seg) for i in range(K)]; R = [[c + ax * x + r * (math.cos(a) * u + math.sin(a) * w) for a in A] for x, r in P]; ins = inside or (sum(p[0] for p in prof) / len(prof), sum(p[1] for p in prof) / len(prof)); vote = 0
    for (x0, r0), (x1, r1) in zip(P, P[1:]): dx, dr = x1 - x0, r1 - r0; vote += (-dr * ((x0 + x1) / 2 - ins[0]) + dx * ((r0 + r1) / 2 - ins[1]))
    # normal of (along, radius) step (dx, dr) is (-dr, dx) when vote > 0
    q = [R[0][0], R[0][1], R[1][1], R[1][0]]; k = next((k for k in range(len(P) - 1) if math.dist(P[k], P[k + 1]) > 1e-9 and max(P[k][1], P[k + 1][1]) > 1e-6), 0); s = 1 if vote > 0 else -1; dx, dr = P[k + 1][0] - P[k][0], P[k + 1][1] - P[k][1]
    j = 1; am = (A[0] + A[1]) / 2; rad = math.cos(am) * u + math.sin(am) * w; want = s * (-dr * ax + dx * rad); g = np.cross(R[k + 1][1] - R[k][0], R[k + 1][0] - R[k][1]); quads(m, R, slot, color, smooth, full, flip=bool(g @ want < 0))
    if caps and not full:
        for i, sgn in ((0, -1), (-1, 1)): a = A[i]; face(m, [r[i] for r in R[:len(prof)]], sgn * (a1 - a0) * (-math.sin(a) * u + math.cos(a) * w), slot, color)
def disc(m, c, r, out, seg=16, slot='metal', color=STEEL, r0=0.):
    ax = unit(out); u = unit(np.cross(ax, Z) if abs(ax[2]) < .9 else np.cross(ax, Y)); w = np.cross(ax, u); c = np.asarray(c, float); P = [[c + q * (math.cos(2 * math.pi * i / seg) * u + math.sin(2 * math.pi * i / seg) * w) for i in range(seg)] for q in (r0, r)]
    if r0: [face(m, [P[0][i], P[0][(i + 1) % seg], P[1][(i + 1) % seg], P[1][i]], ax, slot, color) for i in range(seg)]
    else: face(m, P[1], ax, slot, color)
def loft(m, S, slot, color, caps=(True, True), smooth=True):
    """Body through closed loops of equal length."""
    S = [np.asarray(s, float) for s in S]; quads(m, S, slot, color, smooth); a = S[0].mean(0) - S[1].mean(0); b = S[-1].mean(0) - S[-2].mean(0)
    if caps[0]: face(m, S[0], a, slot, color)
    if caps[1]: face(m, S[-1], b, slot, color)
def rbox(m, x0, x1, y0, y1, z0, z1, r, slot, color, k=2, along='x', smooth=True, taper=1.):
    """Box with rounded long edges; along: the axis of the edges that stay straight."""
    lim = dict(x=((y0, y1), (z0, z1), (x0, x1)), y=((x0, x1), (z0, z1), (y0, y1)), z=((x0, x1), (y0, y1), (z0, z1)))[along]; (a0, a1), (b0, b1), (c0, c1) = lim; r = min(r, (a1 - a0) / 2 - 1e-4, (b1 - b0) / 2 - 1e-4); L = []
    for cx, cy, s in ((a1 - r, b1 - r, 0), (a0 + r, b1 - r, 90), (a0 + r, b0 + r, 180), (a1 - r, b0 + r, 270)): L += [(cx + r * math.cos(math.radians(s + 90 * i / k)), cy + r * math.sin(math.radians(s + 90 * i / k))) for i in range(k + 1)]
    am, bm = (a0 + a1) / 2, (b0 + b1) / 2; f = dict(x=lambda a, b, c: (c, a, b), y=lambda a, b, c: (a, c, b), z=lambda a, b, c: (a, b, c))[along]
    loft(m, [[f(a, b, c0) for a, b in L], [f(am + (a - am) * taper, bm + (b - bm) * taper, c1) for a, b in L]], slot, color, smooth=smooth)
def mirrored(m, make):
    """What make(mesh) builds on the right side (+X), and its mirror image on the left."""
    t = Mesh(); make(t); i = len(m.v); m.v += t.v; m.f += [(tuple(k + i for k in f[0]), *f[1:]) for f in t.f]; i = len(m.v); m.v += [(-x, y, z) for x, y, z in t.v]; m.f += [(tuple(k + i for k in reversed(f[0])), *f[1:]) for f in t.f]
def label(m, s, at, right, up, h, color, slot='paint', style='sans', gap=.003):
    """Painted letters centred on at, seen from the side right x up points to."""
    import letters
    right, up = unit(right), unit(up); out = np.cross(right, up); W, pos, _ = letters._layout(s, style); o = np.asarray(at, float) + out * gap - right * W * h / 2
    for ch, x in pos:
        for t in letters.glyph(ch, style)[1]: m.poly([o + right * (x + px) * h + up * pz * h for px, pz in t], slot, color)
