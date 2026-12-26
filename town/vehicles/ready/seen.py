"""Which surfaces of the converted cars can be seen from outside: -> <name>_seen.npz, for thin.py.
   blender -b -P town/vehicles/ready/seen.py -- <out folder> [name ...]"""
import bpy, sys, json, os, glob
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]; O = a[0]; names = a[1:] or [os.path.basename(f)[:-9] for f in sorted(glob.glob(O + '/*_near.npz'))]
WHEEL = 4                                                                                         # number of the wheel among the parts
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def seen(P):
    """Which triangles can be seen from anywhere outside, above the road."""
    t = BVHTree.FromPolygons(P.reshape(-1, 3).tolist(), np.arange(len(P) * 3).reshape(-1, 3).tolist()); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; m = P.mean(1); ok = np.zeros(len(P), bool)
    D = [np.array([np.cos(h) * np.cos(e), np.sin(h) * np.cos(e), np.sin(e)]) for e in (.03, .35, .9) for h in np.arange(0, 6.28, 6.283 / 12)] + [np.array([0, 0, 1.])]
    size = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) / 2; more = [(.8, .1, .1), (.1, .8, .1), (.1, .1, .8), (.45, .45, .1), (.45, .1, .45), (.1, .45, .45)]
    def free(i, p):
        for d in D:
            f = n[i] @ d
            if abs(f) >= .08 and t.ray_cast(Vector(p + n[i] * np.sign(f) * .002), Vector(d), 9)[0] is None: return True
        return False
    # a handle or a mirror can hide the middle of a large triangle
    for i in range(len(P)): ok[i] = free(i, m[i]) or size[i] > .0015 and any(free(i, np.array(w) @ P[i]) for w in more)
    return ok
bpy.ops.wm.read_factory_settings(use_empty=True)
for name in names:
    z = np.load(f'{O}/{name}_near.npz'); P, U, part, group, kind = z['pos'], z['uv'], z['part'], z['group'], z['kind']; kinds = [k.split('|') for k in z['kinds'].tolist()]
    N = z['nrm']; info = json.loads(str(z['info'])); body = part != WHEEL; rim = np.zeros(len(P), bool); P, N = P.astype(float), N.astype(float); out = np.zeros(len(P), bool); solid = body & (group != 2); out[solid] = seen(P[solid]); inner = np.array(['nterior' in k[0] for k in kinds])[kind]; low = P[:, :, 2].max(1) < .3
    np.savez_compressed(f'{O}/{name}_seen.npz', out=out, inner=inner, low=low); print('SEEN', name, int(out.sum()), 'of', int(solid.sum()))
