"""Fail on budget overruns, missing channels, NaNs, bad ranges, off-origin bases, missing files.
usage: geo/run.sh py flora/src/check.py OUTDIR [--selftest]"""
import sys, json, struct, glob, os, copy
import numpy as np
from scipy.spatial import cKDTree
from PIL import Image

OUT = sys.argv[1]
NEED = ['POSITION', 'NORMAL', 'TANGENT', 'TEXCOORD_0', 'TEXCOORD_1', 'TEXCOORD_2', 'TEXCOORD_3', 'COLOR_0']
CAP = (12000, 4000, 1000)


def read_glb(path):
    b = open(path, 'rb').read()
    magic, ver, total = struct.unpack_from('<III', b, 0)
    assert magic == 0x46546C67 and ver == 2 and total == len(b), 'bad glb header'
    jl = struct.unpack_from('<I', b, 12)[0]
    g = json.loads(b[20:20 + jl])
    binary = b[28 + jl:]

    def acc(i):
        a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]
        n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        t = {5126: np.float32, 5123: np.uint16, 5125: np.uint32}[a['componentType']]
        return np.frombuffer(binary, t, a['count'] * n, v['byteOffset']).reshape(a['count'], n).copy()
    prims = []
    for p in g['meshes'][0]['primitives']:
        prims.append(dict(name=g['materials'][p['material']]['name'], idx=acc(p['indices']).reshape(-1, 3),
                          at={k: acc(v) for k, v in p['attributes'].items()}))
    return g, prims


def check_lod(prims, lod, stems, cap=CAP):
    bad = []
    tris = sum(len(p['idx']) for p in prims)
    if tris > cap[lod]: bad.append(f'{tris} triangles over the {cap[lod]} budget')
    for p in prims:
        at = p['at']; n = p['name']
        miss = [k for k in NEED if k not in at]
        if miss: bad.append(f'{n}: missing {miss}'); continue
        for k, a in at.items():
            if not np.isfinite(a).all(): bad.append(f'{n}: NaN or inf in {k}')
        if len({len(a) for a in at.values()}) != 1: bad.append(f'{n}: attribute lengths differ')
        if p['idx'].max() >= len(at['POSITION']): bad.append(f'{n}: index out of range')
        ln = np.linalg.norm(at['NORMAL'], axis=1)
        if np.abs(ln - 1).max() > .01: bad.append(f'{n}: normals not unit length')
        if np.abs(np.linalg.norm(at['TANGENT'][:, :3], axis=1) - 1).max() > .02: bad.append(f'{n}: tangents not unit length')
        for k in ('TEXCOORD_1', 'TEXCOORD_2', 'TEXCOORD_3', 'COLOR_0'):
            if at[k].min() < -1e-4 or at[k].max() > 1.0001: bad.append(f'{n}: {k} outside 0..1')
        if n.startswith('leaf') and (at['TEXCOORD_0'].min() < 0 or at['TEXCOORD_0'].max() > 1): bad.append(f'{n}: leaf UV outside atlas')
    bark = [p for p in prims if p['name'].startswith('bark')]
    if not bark:
        bad.append('no bark primitive')
    else:
        v = bark[0]['at']['POSITION']
        low = v[:, 1].min()
        if not -.6 <= low <= -.02: bad.append(f'trunk foot at y={low:.2f}, should be slightly below ground')
        ring = v[v[:, 1] < low + .12]
        centre = np.unique(ring[:, [0, 2]].round(4), axis=0).mean(0)
        if np.linalg.norm(centre) > (.3 if stems > 1 else .06): bad.append(f'trunk foot is {np.linalg.norm(centre):.2f} m off the origin')
    return tris, bad


def floating(prims, hexagon=False):
    """share of LOD0 spray feet more than 0.5 m from any wood."""
    bark = [p for p in prims if p['name'].startswith('bark')][0]
    leaf = [p for p in prims if p['name'].startswith('leaf')][0]
    v = bark['at']['POSITION'][bark['idx']]
    w = np.random.default_rng(1).dirichlet((1, 1, 1), 60)
    pts = np.einsum('sk,tkc->tsc', w, v).reshape(-1, 3)
    foot = leaf['at']['POSITION'][leaf['at']['TEXCOORD_2'][:, 1] == 0]
    if not hexagon:
        foot = (foot[0::2] + foot[1::2]) / 2
    d, _ = cKDTree(np.concatenate([pts, v.reshape(-1, 3)])).query(foot)
    return float((d > .5).mean())


def main():
    dirs = sorted(os.path.dirname(p) for p in glob.glob(f'{OUT}/*/tree.json'))
    fails = 0
    for d in dirs:
        info = json.load(open(f'{d}/tree.json')); name = info['name']; row = []
        probs = []
        for lod in range(3):
            g, prims = read_glb(f'{d}/lod{lod}.glb')
            tris, bad = check_lod(prims, lod, info['stems'], info.get('caps', CAP))
            row.append(tris); probs += [f'LOD{lod} {b}' for b in bad]
            if tris != info['triangles'][lod]['total']: probs.append(f'LOD{lod} count differs from tree.json')
            for im in g['images']:
                if not os.path.exists(os.path.join(d, im['uri'])): probs.append(f'missing texture {im["uri"]}')
            if lod == 0:
                fl = floating(prims, 'caps' in info)
                if fl > .12: probs.append(f'{fl:.0%} of sprays float more than 0.5 m from wood')
        for f, mode in (() if info.get('no_impostor') else (('impostor_albedo.png', 'RGBA'), ('impostor_normal.png', 'RGB'))):
            p = f'{d}/{f}'
            if not os.path.exists(p): probs.append(f'missing {f}'); continue
            im = Image.open(p)
            if im.size != (2048, 1024) or im.mode != mode: probs.append(f'{f} is {im.size} {im.mode}')
            elif os.path.getmtime(p) < os.path.getmtime(f'{d}/lod0.glb'): probs.append(f'{f} is older than lod0.glb')
        print(('FAIL' if probs else 'PASS'), f'{name:20s} tris {row} floating {fl:.1%}', '; '.join(probs))
        fails += bool(probs)
    print(f'{len(dirs) - fails} of {len(dirs)} trees pass')
    if '--selftest' in sys.argv:
        _, prims = read_glb(f'{dirs[0]}/lod0.glb')
        def broken(fn):
            q = copy.deepcopy(prims); fn(q); return check_lod(q, 0, 1)[1]
        cases = {'nan': lambda q: q[0]['at']['POSITION'].__setitem__((0, 0), np.nan),
                 'missing channel': lambda q: q[1]['at'].pop('COLOR_0'),
                 'off origin': lambda q: q[0]['at']['POSITION'].__iadd__(np.array([1, 0, 0], np.float32)),
                 'over budget': lambda q: q[1].__setitem__('idx', np.tile(q[1]['idx'], (3, 1)))}
        for k, fn in cases.items():
            ok = bool(broken(fn))
            print(('PASS' if ok else 'FAIL'), 'selftest catches', k)
            fails += not ok
    sys.exit(1 if fails else 0)


main()
