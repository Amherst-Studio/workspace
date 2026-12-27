"""The doors of the player's two cars. Both models came as one body, but with the door panels, cards, handles and mirrors as loose pieces: this finds them and writes
which triangles they are, so that the game can swing them (Assets/Amherst/Doors18.cs). The models themselves stay as they are.

doors.py <game's Assets/Resources with the restored models> <Assets/StreamingAssets/Cars18/doors.bytes>

Form: 'D18R', number of parts; for each the length of its name and the name ("Afterhours/Cars/Coupe 14"), its number of triangles, and for the left and then the right door the number
of runs, each run first triangle and count. Little-endian, int32."""
import struct, sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

# Boxes a loose piece must lie in, left side (x < 0), lowest and highest corner in metres: x right, y up, z ahead. 'only': just for these parts.
# 'each': single triangles, for the seal on the coupe's door, which is one piece with the edge of the windscreen.
CARS = {'Afterhours/Cars/Coupe': [dict(lo=(-1.2, .2, -.40), hi=(-.66, .96, .91)), dict(lo=(-1.2, .7, .5), hi=(-.85, 1., .82)), dict(lo=(-.86, .80, -.30), hi=(-.75, .94, .87), only=(13,), each=True)],
        'Roadster': [dict(lo=(-1.2, .15, -.69), hi=(-.78, 1.02, 1.)), dict(lo=(-1.2, .85, .2), hi=(-.92, 1.05, .62)), dict(lo=(-.95, .88, -.52), hi=(-.72, 1.13, .81), only=(1,))],
        'Afterhours/Cars/GTTrim': [dict(lo=(-1.2, .15, -.69), hi=(-.78, 1.02, 1.))]}
SKIP = {'Roadster': (3, 6)}                                                               # taken from GTTrim instead

def read(path):
    """The game's own form (ImportMesh in Roadster.cs): (id, positions, triangles) of each part."""
    b = open(path, 'rb').read(); n, = struct.unpack_from('<i', b, 0); at = 4
    for _ in range(n):
        i, c, k = struct.unpack_from('<iii', b, at); at += 12; v = np.frombuffer(b, '<f4', c * 8, at).reshape(c, 8); at += c * 32
        yield i, v[:, :3], np.frombuffer(b, '<i4', k, at).reshape(-1, 3); at += k * 4

def pieces(v, t):
    """The loose piece each triangle belongs to."""
    w = np.unique(np.round(v / 1e-4).astype(np.int64), axis=0, return_inverse=True)[1].ravel()[t]; e = np.concatenate([w[:, :2], w[:, 1:]]); n = int(w.max()) + 1
    return connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), directed=False)[1][w[:, 0]]

def doors(root):
    for name, boxes in CARS.items():
        for i, v, t in read(f'{root}/{name}.bytes'):
            if i > 99 or i in SKIP.get(name, ()): continue
            piece = pieces(v, t); side = np.zeros(len(t), int)
            for k in range(piece.max() + 1):
                p = v[t[piece == k].ravel()]
                for s, q in ((1, p), (2, p * [-1, 1, 1])):
                    if any(i in b.get('only', (i,)) and (q.min(0) >= b['lo']).all() and (q.max(0) <= b['hi']).all() for b in boxes if 'each' not in b): side[piece == k] = s
            for b in (b for b in boxes if 'each' in b and i in b['only']):
                for s, q in ((1, v[t]), (2, v[t] * [-1, 1, 1])): side[(side == 0) & (q.min(1) >= b['lo']).all(1) & (q.max(1) <= b['hi']).all(1)] = s
            if side.any(): yield name, i, side

def runs(on):
    d = np.diff(np.concatenate([[0], on.astype(int), [0]])); a, b = np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]; return list(zip(a.tolist(), (b - a).tolist()))

if __name__ == '__main__':
    out = []
    for name, i, side in doors(sys.argv[1]):
        key = f'{name} {i}'.encode(); b = struct.pack('<i', len(key)) + key + struct.pack('<i', len(side)); print(key.decode(), 'left', int((side == 1).sum()), 'right', int((side == 2).sum()), 'of', len(side))
        for s in (1, 2):
            r = runs(side == s); b += struct.pack('<i', len(r)) + b''.join(struct.pack('<ii', *x) for x in r)
        out.append(b)
    open(sys.argv[2], 'wb').write(b'D18R' + struct.pack('<i', len(out)) + b''.join(out)); print(sum(map(len, out)) + 8, 'bytes')
