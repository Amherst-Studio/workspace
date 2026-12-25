"""Take away triangles where nobody will miss them: edges collapse in order of the error they cause (distance to the old
planes plus change of the shading normal), until the target is met. Lettering and lit marks are left alone.
Normals, colours and dirt stay those of the points that remain, so the smooth shading does not change character."""
import numpy as np, heapq, math
from carkit import SLOTS, unit
KN = .0045                                                               # metres of error that one radian of normal change counts for
def slim(car, target, weight=lambda part, slot: 1., gloss=lambda part, slot: 1., keep=lambda part, slot: False, limit=9., log=None):
    groups = {}; fixed = 0
    for i, c in enumerate(car.ch):
        if c[1] is None: continue
        sl = SLOTS[c[1]]
        if keep(c[0], sl) or getattr(car, 'frozen', {}).get(i): fixed += len(c[7]); continue
        groups.setdefault((c[0], c[1]), []).append(i)
    X = []; F = []; C = []; W = []; G = []; own = []; keys = list(groups)       # positions, faces (3 positions), faces' corner data
    for g, k in enumerate(keys):
        P = []; T = []; D = []; n = 0
        for i in groups[k]: _, _, p, nn, uv, col, d, t = car.ch[i]; P.append(p[t.ravel()]); D.append(np.c_[nn, uv, col, d][t.ravel()])
        P = np.concatenate(P); D = np.concatenate(D); q, f, inv = np.unique(np.round(P / 2e-5).astype(np.int64), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); t = inv.reshape(-1, 3); ok = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2]); t = t[ok]; D = D.reshape(-1, 3, D.shape[1])[ok]
        X.append(P[f]); F.append(t + sum(len(x) for x in X[:-1])); C.append(D); W.append(np.full(len(f), weight(k[0], SLOTS[k[1]]))); G.append(np.full(len(f), gloss(k[0], SLOTS[k[1]]))); own.append(np.full(len(t), g))
    X = np.concatenate(X); F = np.concatenate(F); C = np.concatenate(C); W = np.concatenate(W); own = np.concatenate(own); nF = len(F)
    a, b, c = X[F[:, 0]], X[F[:, 1]], X[F[:, 2]]; fn = unit(np.cross(b - a, c - a)); Q = np.zeros((len(X), 10)); dd = -(fn * a).sum(1); pl = np.c_[fn, dd]; ij = [(0, 0), (0, 1), (0, 2), (0, 3), (1, 1), (1, 2), (1, 3), (2, 2), (2, 3), (3, 3)]; qf = np.stack([pl[:, i] * pl[:, j] for i, j in ij], 1)
    for k in range(3): np.add.at(Q, F[:, k], qf)
    E = {}
    for f, t in enumerate(F.tolist()):
        for k in range(3): u, v = t[k], t[(k + 1) % 3]; E.setdefault((min(u, v), max(u, v)), []).append(f)
    border = np.zeros(len(X), bool); odd = np.zeros(len(X), bool)
    for (u, v), fs in E.items():
        if len(fs) == 1:
            border[[u, v]] = True; e = X[v] - X[u]; m = np.cross(e, fn[fs[0]]); m = m / (np.linalg.norm(m) + 1e-12); p = np.r_[m, -m @ X[u]]; q = A10(p) * 2; Q[u] += q; Q[v] += q
        elif len(fs) > 2: odd[[u, v]] = True
    x = X.tolist(); T = F.tolist(); Cn = C.tolist(); q = Q.tolist(); vf = [set() for _ in x]; w = W.tolist(); kn = np.concatenate(G).tolist(); acc = [0.] * len(x); bo = border.tolist(); od = odd.tolist(); alive = [True] * nF; ver = [0] * len(x)
    for f, t in enumerate(T):
        for v in t: vf[v].add(f)
    def cost(u, v):
        """Move u onto v. None if that would harm the mesh."""
        if od[u]: return None
        fu = vf[u]; shared = [f for f in fu if v in T[f]]; ns = len(shared)
        if ns == 0 or ns > 2 or (bo[u] and ns != 1): return None
        nu = {k for f in fu for k in T[f]}; nv = {k for f in vf[v] for k in T[f]}
        if len(nu & nv) - 2 != ns: return None
        X_, Y_, Z_ = x[v]; a = q[u]; b = q[v]; s = [i + j for i, j in zip(a, b)]; e = s[0] * X_ * X_ + 2 * s[1] * X_ * Y_ + 2 * s[2] * X_ * Z_ + 2 * s[3] * X_ + s[4] * Y_ * Y_ + 2 * s[5] * Y_ * Z_ + 2 * s[6] * Y_ + s[7] * Z_ * Z_ + 2 * s[8] * Z_ + s[9]; e = math.sqrt(max(e, 0.)); worst = 0.; seen = {}; cv = [Cn[f][T[f].index(v)] for f in vf[v]]
        for f in fu:
            t = T[f]
            if v in t: continue
            k = t.index(u); p1, p2 = x[t[(k + 1) % 3]], x[t[(k + 2) % 3]]; ux, uy, uz = x[u]
            ax, ay, az = p1[0] - X_, p1[1] - Y_, p1[2] - Z_; bx, by, bz = p2[0] - X_, p2[1] - Y_, p2[2] - Z_; n1 = (ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx); L1 = math.sqrt(n1[0] ** 2 + n1[1] ** 2 + n1[2] ** 2)
            cx, cy, cz = p1[0] - ux, p1[1] - uy, p1[2] - uz; dx, dy, dz = p2[0] - ux, p2[1] - uy, p2[2] - uz; n0 = (cy * dz - cz * dy, cz * dx - cx * dz, cx * dy - cy * dx); L0 = math.sqrt(n0[0] ** 2 + n0[1] ** 2 + n0[2] ** 2)
            if L1 < 1e-9: return None
            if n1[0] * n0[0] + n1[1] * n0[1] + n1[2] * n0[2] < .80 * L1 * L0: return None
            m = max(ax * ax + ay * ay + az * az, bx * bx + by * by + bz * bz, (p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2 + (p1[2] - p2[2]) ** 2)
            if L1 < .035 * m and L1 / m < .7 * L0 / max(cx * cx + cy * cy + cz * cz, dx * dx + dy * dy + dz * dz, 1e-12): return None
            o = Cn[f][k]; r = max(cv, key=lambda r: o[0] * r[0] + o[1] * r[1] + o[2] * r[2] - 2 * (abs(o[5] - r[5]) + abs(o[6] - r[6]) + abs(o[7] - r[7]))); hue = abs(o[5] - r[5]) + abs(o[6] - r[6]) + abs(o[7] - r[7])
            # shading normal the new face shows at the place of the lost point, against the one it had
            wx, wy, wz = ux - X_, uy - Y_, uz - Z_; d00 = ax * ax + ay * ay + az * az; d01 = ax * bx + ay * by + az * bz; d11 = bx * bx + by * by + bz * bz; d20 = wx * ax + wy * ay + wz * az; d21 = wx * bx + wy * by + wz * bz; de = d00 * d11 - d01 * d01
            s1 = (d11 * d20 - d01 * d21) / de; s2 = (d00 * d21 - d01 * d20) / de; out = max(-s1, -s2, s1 + s2 - 1, 0.); s1 = min(max(s1, 0.), 1.); s2 = min(max(s2, 0.), 1.); z = max(s1 + s2, 1.); s1 /= z; s2 /= z; s0 = 1 - s1 - s2; c1, c2 = Cn[f][(k + 1) % 3], Cn[f][(k + 2) % 3]
            mx, my, mz = s0 * r[0] + s1 * c1[0] + s2 * c2[0], s0 * r[1] + s1 * c1[1] + s2 * c2[1], s0 * r[2] + s1 * c1[2] + s2 * c2[2]; g = math.acos(max(-1., min(1., (mx * o[0] + my * o[1] + mz * o[2]) / (math.sqrt(mx * mx + my * my + mz * mz) + 1e-9)))) + 1.2 * hue
            key = (round(o[0], 2), round(o[1], 2), round(o[2], 2)); old = seen.get(key)
            if old is None or out < old[0]: seen[key] = (out, g)
            # the new face must still agree with the shading normal at its corners
            h = (o[0] * n1[0] + o[1] * n1[1] + o[2] * n1[2]) / L1
            if h < .5: return None
        for out, g in seen.values(): worst = max(worst, g)
        return (e + KN * kn[u] * (worst + .5 * acc[u])) * w[u]
    heap = []
    for (u, v) in E:
        for i, j in ((u, v), (v, u)):
            c_ = cost(i, j)
            if c_ is not None: heap.append((c_, i, j, 0, 0))
    heapq.heapify(heap); n = nF; last = 0.
    while heap and n + fixed > target:
        c_, u, v, a, b = heapq.heappop(heap)
        if ver[u] != a or ver[v] != b or not vf[u]: continue
        if c_ > limit: break
        last = max(last, c_); acc[v] = max(acc[v], min(c_ / w[u] / (KN * kn[u]), 1.)); cv = [Cn[f][T[f].index(v)] for f in vf[v]]
        for f in list(vf[u]):
            t = T[f]
            if v in t:
                for k in t: vf[k].discard(f)
                alive[f] = False; n -= 1; continue
            k = t.index(u); o = Cn[f][k]; r = max(cv, key=lambda r: o[0] * r[0] + o[1] * r[1] + o[2] * r[2] - 2 * (abs(o[5] - r[5]) + abs(o[6] - r[6]) + abs(o[7] - r[7]))); t[k] = v; Cn[f][k] = r; vf[v].add(f)
        vf[u] = set(); q[v] = [i + j for i, j in zip(q[u], q[v])]; bo[v] = bo[v] or bo[u]; ver[u] += 1; near = {k for f in vf[v] for k in T[f]}
        for k in near: ver[k] += 1
        done = set()
        for k in near:
            for f in vf[k]:
                for i in T[f]:
                    if i != k and (k, i) not in done:
                        done.add((k, i)); done.add((i, k))
                        for g, h in ((k, i), (i, k)):
                            c2 = cost(g, h)
                            if c2 is not None: heapq.heappush(heap, (max(c2, 0), g, h, ver[g], ver[h]))
    x = np.array(x); al = np.nonzero(alive)[0]; T = np.array(T)[al]; Cn = np.array(Cn)[al]; own = own[al]; ch = [c for i, c in enumerate(car.ch) if not any(i in g for g in groups.values())] if False else None
    used = {i for g in groups.values() for i in g}; ch = [c for i, c in enumerate(car.ch) if i not in used]
    for g, k in enumerate(keys):
        m = own == g
        if not m.any(): continue
        P = x[T[m]].reshape(-1, 3); D = Cn[m].reshape(-1, Cn.shape[2]); ch.append([k[0], k[1], P, D[:, :3], D[:, 3:5], D[:, 5:8], D[:, 8], np.arange(len(P)).reshape(-1, 3)])
    car.ch = ch
    if log is not None: log.append((nF + fixed, n + fixed, last))
    return last
def A10(p): return np.array([p[0] * p[0], p[0] * p[1], p[0] * p[2], p[0] * p[3], p[1] * p[1], p[1] * p[2], p[1] * p[3], p[2] * p[2], p[2] * p[3], p[3] * p[3]])
