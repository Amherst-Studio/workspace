"""Check downtown prop geometry, mesh budgets and the placement contract.

Run with the names of changed makers. For a near-detail pass, pass
--baseline pointing at the earlier out/models directory to require
unchanged bounds, physical metadata and distant mesh arrays.
"""
import argparse
import json
from pathlib import Path

import numpy as np

import build
from mesh import Mesh, load

ROOT = Path(__file__).resolve().parent


def verify(name, index, layout, baseline):
    path = ROOT / 'out' / 'models' / (name + '.npz')
    meta, errors, warnings, triangles = build.C.check(path)
    if errors or warnings:
        raise ValueError(f'{name} failed mesh checks {errors + warnings}')
    expected = index[name]
    if triangles != expected['tris'] or triangles != layout[name]['tris']:
        raise ValueError(f'{name} triangle counts differ')
    for key in ('kind', 'solid', 'size', 'lie', 'skirt'):
        # dt.Placer.save publishes sizes to the nearest centimetre.
        shown = [round(v, 2) for v in meta[key]] if key == 'size' else meta[key]
        if expected[key] != meta[key] or layout[name][key] != shown:
            raise ValueError(f'{name} stale {key}')
    _, lods = load(path)
    maker = build.module(str(ROOT / 'models' / (name + '.py')))
    for level, make in enumerate((maker.lod0, maker.lod1)):
        part = Mesh(name)
        make(part)
        for key, value in part.arrays().items():
            label = f'{name} LOD{level} {key}'
            baked = lods[level][key]
            if np.issubdtype(baked.dtype, np.floating):
                np.testing.assert_allclose(baked, value, rtol=0, atol=1e-12, err_msg=label)
            else:
                np.testing.assert_array_equal(baked, value, err_msg=label)
    if baseline:
        previous, old = load(baseline / path.name)
        if meta != previous:
            raise ValueError(f'{name} physical metadata changed')
        for key, value in old[1].items():
            np.testing.assert_array_equal(value, lods[1][key], err_msg=f'{name} distant {key}')
        for bounds in (np.min, np.max):
            np.testing.assert_array_equal(bounds(old[0]['pos'], axis=0),
                                          bounds(lods[0]['pos'], axis=0), err_msg=name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', type=Path)
    parser.add_argument('names', nargs='+')
    args = parser.parse_args()
    index = json.loads((ROOT / 'out/models/index.json').read_text())
    layout = json.loads((ROOT / 'out/downtown.json').read_text())['models']
    for name in args.names:
        verify(name, index, layout, args.baseline)
    print(f'{len(args.names)} makers and packed models checked')


if __name__ == '__main__':
    main()
