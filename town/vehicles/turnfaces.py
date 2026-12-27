"""Turns the faces of the red car's models that point the wrong way: seen from outside they showed their backs, so light, reflections and contact shade came
out for the wrong side (pale or black patches behind the seats, on the mirrors, in the cabin and in the rear wheels).

turnfaces.py <in.bytes> <out.bytes>          Coupe.bytes and Parked.bytes from the game's Assets/Resources/Afterhours/Cars
uv run --no-project --python 3.12 --with numpy --with trimesh --with embreex python town/vehicles/turnfaces.py ...

Each part falls into sheets of joined faces. Neighbours are made to agree first; then a whole sheet is turned if rays from all round, through the glass,
meet its back more often than its front. Number and order of the faces stay, because the list of the doors (doors.py) counts on them."""
import sys, struct, numpy as np, trimesh
from collections import deque
from trimesh.ray.ray_pyembree import RayMeshIntersector
GLASS = (9,)

def read(f):
    b = open(f, 'rb').read(); n, = struct.unpack_from('<i', b, 0); o = 4; out = []
    for _ in range(n):
        i, c, m = struct.unpack_from('<3i', b, o); o += 12; v = np.frombuffer(b, '<f4', c * 8, o).reshape(c, 8); o += c * 32
        out.append((i, v, np.frombuffer(b, '<i4', m, o).reshape(-1, 3))); o += m * 4
    if o != len(b): raise SystemExit('unknown model file')
    return out

def write(f, parts):
    with open(f, 'wb') as w:
        w.write(struct.pack('<i', len(parts)))
        for i, v, t in parts: w.write(struct.pack('<3i', i, len(v), t.size)); w.write(v.astype('<f4').tobytes()); w.write(t.astype('<i4').tobytes())

def sheets(v, t):
    """(sheet of each face, whether it must turn to agree with the first face of its sheet)"""
    _, w = np.unique(np.round(v[:, :3], 5), axis=0, return_inverse=True); q = w.reshape(-1)[t]; edge = {}
    for f, (a, b, c) in enumerate(q):
        for x, y in ((a, b), (b, c), (c, a)):
            if x != y: edge.setdefault((min(x, y), max(x, y)), []).append((f, x < y))
    near = [[] for _ in t]
    for e in edge.values():
        if len(e) == 2 and e[0][0] != e[1][0]:                                   # three faces at one edge do not tell anything
            (f, i), (g, j) = e; near[f].append((g, i == j)); near[g].append((f, i == j))
    sheet = np.full(len(t), -1); turn = np.zeros(len(t), bool); n = 0
    for s in range(len(t)):
        if sheet[s] >= 0: continue
        sheet[s] = n; line = deque([s])
        while line:
            f = line.popleft()
            for g, other in near[f]:
                if sheet[g] < 0: sheet[g] = n; turn[g] = turn[f] ^ other; line.append(g)
        n += 1
    return sheet, turn, n

def look(parts, skip=(), step=.008):
    """per part: how often rays meet the front and the back of each face"""
    use = [k for k, q in enumerate(parts) if q[0] not in skip]; at = np.cumsum([0] + [len(parts[k][1]) for k in use])
    P = np.concatenate([parts[k][1][:, :3] for k in use]).astype(float); T = np.concatenate([parts[k][2] + a for k, a in zip(use, at)]); R = RayMeshIntersector(trimesh.Trimesh(P, T, process=False))
    g = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); c = (P.min(0) + P.max(0)) / 2; front = np.zeros(len(T)); back = np.zeros(len(T))
    for el in (-20, 3, 15, 35, 60, 89):
        for az in range(0, 360, 20 if el < 80 else 360):
            e, a = np.radians(el), np.radians(az); d = -np.array([np.cos(e) * np.sin(a), np.sin(e), np.cos(e) * np.cos(a)])
            u = np.cross(d, [0, 1, 0]) if el < 80 else np.array([1., 0, 0]); u /= np.linalg.norm(u); w = np.cross(u, d); s = np.arange(-2.8, 2.8, step); A, B = np.meshgrid(s, s[np.abs(s) < 1.7])
            O = c - d * 8 + A.reshape(-1, 1) * u + B.reshape(-1, 1) * w; hit = R.intersects_first(O, np.repeat(d[None], len(O), 0)); hit = hit[hit >= 0]; q = (g[hit] * d).sum(1) < 0
            np.add.at(front, hit[q], 1); np.add.at(back, hit[~q], 1)
    end = np.cumsum([0] + [len(parts[k][2]) for k in use]); return {k: (front[i:j], back[i:j]) for k, i, j in zip(use, end, end[1:])}

def share(seen): f = sum(q[0].sum() for q in seen.values()); b = sum(q[1].sum() for q in seen.values()); return 100 * b / (f + b)

def fix(parts):
    clear = look(parts, GLASS); whole = look(parts); print('seen from behind: %.2f%% through the glass, %.2f%% with it' % (share(clear), share(whole))); out = []; total = 0
    for k, (i, v, t) in enumerate(parts):
        seen = clear.get(k, whole[k]); f, b = seen; sheet, turn, n = sheets(v, t)
        ok = np.where(turn, b, f); no = np.where(turn, f, b)                      # rays for and against, once the sheet agrees with itself
        F = np.bincount(sheet, ok, n); B = np.bincount(sheet, no, n); never = F + B == 0
        # A sheet nobody sees keeps its faces; else the side seen more often becomes the front.
        flip = np.where(never[sheet], False, turn ^ (B > F)[sheet]); total += flip.sum()
        v2 = v.copy(); t2 = t.copy(); t2[flip] = t2[flip][:, [0, 2, 1]]
        used = np.zeros(len(v), bool); used[t[~flip].ravel()] = True; both = np.unique(t[flip].ravel()); own = both[~used[both]]; split = both[used[both]]
        v2[own, 3:6] *= -1
        if len(split):                                                            # a corner of turned and unturned faces becomes two
            new = np.arange(len(v)); new[split] = len(v) + np.arange(len(split)); extra = v[split].copy(); extra[:, 3:6] *= -1; v2 = np.concatenate([v2, extra]); t2[flip] = new[t2[flip]]
        out.append((i, v2, t2))
    print('faces turned: %d of %d' % (total, sum(len(q[2]) for q in parts))); clear = look(out, GLASS); print('now: %.2f%% through the glass, %.2f%% with it' % (share(clear), share(look(out))))
    for k, (f, b) in clear.items():
        if b.sum() > 300 and b.sum() > .02 * f.sum(): print('  part %d: still %.1f%% of %d rays' % (out[k][0], 100 * b.sum() / (f.sum() + b.sum()), f.sum() + b.sum()))
    return out

if __name__ == '__main__': write(sys.argv[2], fix(read(sys.argv[1])))
