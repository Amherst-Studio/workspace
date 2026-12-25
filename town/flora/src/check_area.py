"""Leaf card area (m2) and height of one glb."""
import json, struct
import numpy as np


def area(path):
    b = open(path, 'rb').read()
    jl = struct.unpack_from('<I', b, 12)[0]
    g = json.loads(b[20:20 + jl]); binary = b[28 + jl:]

    def acc(i):
        a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]
        n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        t = {5126: np.float32, 5123: np.uint16, 5125: np.uint32}[a['componentType']]
        return np.frombuffer(binary, t, a['count'] * n, v['byteOffset']).reshape(a['count'], n)
    total = 0; top = 0
    for p in g['meshes'][0]['primitives']:
        pos = acc(p['attributes']['POSITION']); top = max(top, float(pos[:, 1].max()))
        if g['materials'][p['material']]['name'].startswith('leaf'):
            v = pos[acc(p['indices']).reshape(-1, 3)]
            total += float(np.linalg.norm(np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]), axis=1).sum() / 2)
    return total, top
