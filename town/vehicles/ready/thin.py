"""Middle and far level of the converted cars with meshoptimizer, which joins corners across paint and trim, keeps the places in the texture
and gives up small parts first. Needs <name>_near.npz (ready.py) and <name>_seen.npz (seen.py).
   uv run --no-project --with numpy --with pillow --with meshoptimizer python town/vehicles/ready/thin.py <out folder> [name ...]"""
import sys, json, os, glob, ctypes
import numpy as np, meshoptimizer as mo
from PIL import Image
# The wrapper does not say which types this function takes.
from meshoptimizer.simplifier import lib
_u, _f, _n = ctypes.POINTER(ctypes.c_uint), ctypes.POINTER(ctypes.c_float), ctypes.c_size_t
lib.meshopt_simplifyWithAttributes.argtypes = [_u, _u, _n, _f, _n, _n, _f, _n, _f, _n, ctypes.POINTER(ctypes.c_ubyte), _n, ctypes.c_float, ctypes.c_uint, _f]; lib.meshopt_simplifyWithAttributes.restype = _n
AIM = dict(middle=(3600, 420, 220, 210), far=(1300, 0, 80, 0))                                     # triangles: outside, cabin, glass, one wheel
def thin(P, N, U, G, aim, rough=False, most=.06):
    """-> triangles as (corner positions, normals, places, group)."""
    if not len(P): return P, N, U, G
    n = len(P); V = np.c_[P.reshape(-1, 3), N.reshape(-1, 3), U.reshape(-1, 2), np.repeat(G, 3)]; K = np.round(V / np.array([.001] * 3 + [.6 if rough else .02] * 3 + [.0002] * 2 + [1])).astype(np.int64)
    _, first, ids = np.unique(K, axis=0, return_index=True, return_inverse=True); V = V[first]; ids = ids.reshape(-1, 3); q = np.unique(K[first][:, :3], axis=0, return_inverse=True)[1].ravel()
    f = q[ids]; ids = ids[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])].astype(np.uint32).ravel(); pos = np.zeros((len(V), 3), np.float32); at = np.zeros((q.max() + 1, 3)); at[q] = V[:, :3]; pos[:] = at[q]
    if len(ids) > aim * 3:
        out = np.zeros_like(ids); at_ = np.ascontiguousarray(np.c_[V[:, 3:6], V[:, 6:8] * 6].astype(np.float32)); w = np.array([.15] * 3 + [.4] * 2, np.float32) if not rough else np.array([.05] * 3 + [.2] * 2, np.float32)
        # a little more error at a time, or whole cars are given up as a small part
        for e in (.004, .007, .01, .015, .02, .025, .03, .035, .04, .05, .06):
            if e > most: break
            k = mo.simplify_with_attributes(out, ids, pos, at_, w, target_index_count=aim * 3, target_error=e, options=8 if rough or most < .02 else 0)                # 8: may give up small parts
            if k <= aim * 3.3: break
        ids = out[:k].copy()
    t = ids.reshape(-1, 3); return pos[t].astype(float), V[t][:, :, 3:6], V[t][:, :, 6:8], V[t[:, 0], 8].astype(int)
def disc(P, U, r, sheet):
    """The far wheel: an eight-sided tyre and a plain rim, each in the mean colour of the real one."""
    H, W = sheet.shape[:2]; m = U.mean(1); c = sheet[np.clip((m[:, 1] * H).astype(int), 0, H - 1), np.clip((m[:, 0] * W).astype(int), 0, W - 1)]; g = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); a = np.maximum(g[:, 0], 0) + 1e-9; d = np.hypot(P.mean(1)[:, 1], P.mean(1)[:, 2]) / r
    def pick(i): q = (c[i] * a[i][:, None]).sum(0) / a[i].sum(); return m[i][np.argmin(abs(c[i] - q).sum(1))]
    black, alloy = pick(d > .75), pick(d < .62); x = P[:, :, 0].max() * .97; b = np.arange(9) * np.pi / 4 + .39; R = np.c_[np.zeros(9), np.cos(b), np.sin(b)]; o = np.array([x, 0, 0.]); T, Z = [], []
    for i in range(8):
        A, B = R[i], R[i + 1]; c0, c1, e, f, g_, h = o + A * r * .64, o + B * r * .64, o + A * r, o + B * r, A * r - o, B * r - o
        T += [[o, c0, c1], [c0, e, f], [c0, f, c1], [e, g_, h], [e, h, f]]; Z += [alloy] + [black] * 4
    T = np.array(T); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]; return T, np.repeat(n[:, None], 3, 1), np.repeat(np.array(Z)[:, None], 3, 1), np.ones(len(T), int)
def main(O, names):
    sheet = np.asarray(Image.open(O + '/color.png').convert('RGB')).astype(float)
    for name in names or [os.path.basename(f)[:-9] for f in sorted(glob.glob(O + '/*_near.npz'))]:
        z, s = np.load(f'{O}/{name}_near.npz'), np.load(f'{O}/{name}_seen.npz'); P, N, U, part, group = z['pos'].astype(float), z['nrm'].astype(float), z['uv'].astype(float), z['part'], z['group'].astype(int); info = json.loads(str(z['info'])); body = part != 4
        for level, aim in AIM.items():
            far = level == 'far'; hull = s['out'] & ~s['inner'] & ~(s['low'] & far); r = [(*thin(P[hull], N[hull], U[hull], group[hull], aim[0], far), 0)]
            if aim[1]: i = body & s['inner']; r.append((*thin(P[i], N[i], U[i], group[i], aim[1], True, .01), 0))         # more error, and the cabin comes out through the doors
            i = body & (group == 2); r.append((*thin(P[i], N[i], U[i], group[i], aim[2]), 0)); i = part == 4; r.append((*(disc(P[i], U[i], info['wheel_radius'], sheet) if far else thin(P[i], N[i], U[i], group[i], aim[3])), 4))
            c = lambda k: np.concatenate([v[k] for v in r]).astype(np.float32)
            np.savez_compressed(f'{O}/{name}_{level}.npz', pos=c(0), nrm=c(1), uv=c(2), part=np.concatenate([np.full(len(v[0]), v[4], np.uint8) for v in r]), group=np.concatenate([v[3] for v in r]).astype(np.uint8)); print('LEVEL', name, level, [len(v[0]) for v in r])
if __name__ == '__main__': main(sys.argv[1], sys.argv[2:])
