"""Run from town/geo with ./run.sh py engine/test_canopy_paving.py

Optional --ground PATH and --groundedge PATH read original GWK1 pages and
exercise the repair on copies. Applying it after edge smoothing is diagnostic
only. --rebuilt-ground PATH and --rebuilt-groundedge
PATH check already baked surfaces without applying a repair. No assets written.
"""
import argparse
import gzip
import json
from pathlib import Path
import struct
from unittest import TestCase
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import shapely as s

import ground

KEY = (-2, 6)
ORIGIN = np.array(KEY) * ground.CELL
ROOT = Path(ground.G).parents[1]
START, END = np.array([[-279.014, 988.658], [-270.751, 979.957]])


def read_cell(path):
    """Read only the cell needed, including from a file with a trailing edge stamp."""
    with path.open('rb') as f:
        magic, count = struct.unpack('<4sI', f.read(8))
        if magic != b'GWK1':
            raise ValueError(f'{path} is not a GWK1 file')
        for _ in range(count):
            x, y, offset, size = struct.unpack('<hhII', f.read(12))
            if (x, y) == KEY:
                f.seek(offset)
                return ground.decode(f.read(size), (0, size))
    raise ValueError(f'{path} has no cell {KEY}')


def survey():
    # Independent transform from the unchanged survey ring.
    with open(Path(ground.G) / 'records/buildings.json') as f:
        record = next(r for r in json.load(f) if r['id'] == 'toa-10185')
    a, b = np.array(record['ring'][3:5]) * (1, -1)
    x, y = (b - a) / np.linalg.norm(b - a)
    frame = np.array([[x, y], [y, -x]])
    anchor = record['origin'] + a
    with gzip.open(ROOT / 'town/streets/data/survey.json.gz') as f:
        rows = json.load(f)

    def polygon(row, kind):
        tag, points, holes = row
        assert tag == kind
        return s.Polygon(np.reshape(points, (-1, 2)), [np.reshape(h, (-1, 2)) for h in holes]).buffer(0)

    lot = polygon(rows['parking'][849], 'PRKNG-PAV')
    walk = polygon(rows['walk'][6449], 'CONCRETE')
    path = s.LineString([START, END])
    assert abs(path.difference(lot.union(walk)).length - 4.013) < .01
    with open(ROOT / 'src/map.json') as f:
        routes = json.load(f)['roads']
    roads = s.union_all([s.LineString(np.reshape(p, (-1, 2))).buffer(ground.HALF[k])
                         for _, k, p, *_ in routes if k >= 0 and len(p) >= 4
                         and min(p[::2]) < -245 and max(p[::2]) > -310
                         and min(p[1::2]) < 1020 and max(p[1::2]) > 945])
    building = s.Polygon(record["origin"] + np.array(record["ring"]) * (1, -1))
    return anchor, frame, lot, walk, roads, building


def probe(page, points):
    # GroundCut averages four samples at each node, then cuts along the NE/SW diagonal.
    p = page.astype(float)
    nodes = (p[1:, 1:] + p[:-1, 1:] + p[1:, :-1] + p[:-1, :-1]) / 4 - 128
    ij = (points - ORIGIN) / ground.STEP
    i, j = np.floor(ij).astype(int).T
    u, v = (ij - np.column_stack((i, j))).T[:, :, None]
    return (nodes[j, i] * np.maximum(0, 1-u-v) + nodes[j, i+1] * np.minimum(u, 1-v)
            + nodes[j+1, i] * np.minimum(v, 1-u) + nodes[j+1, i+1] * np.maximum(0, u+v-1))


def check_surface(page, anchor, frame, *, prior_raw=None, rebuilt_edge=False, diagnostic=False, report=True):
    path = np.linspace(START, END, 481)
    under = np.abs(((path - anchor) @ frame)[:, 1] - 11.75) <= 2
    margins, gaps = [], []
    for shift in (-.75, 0, .75):
        sample = probe(page, path + shift * frame[0])
        gaps.append(int((sample[:, :3].max(axis=1) <= 0).sum()))
        margins.append(round(float(sample[under, 0].min()), 2))
        if not diagnostic:
            assert (sample[:, 3] >= 0).all(), 'lost survey authority'
            assert gaps[-1] == 0, f'open approach at offset {shift}'
            assert (sample[under, 0] > 0).all() and (sample[under, 0] >= sample[under, 1]).all()

    wall = np.linspace([32.6, 6], [32.6, 18], 481)
    covered = (wall[:, 1] >= 9.75) & (wall[:, 1] <= 13.75)
    points = anchor + wall @ frame
    walk = probe(page, points)
    concrete = (walk[:, 1] > 0) & (walk[:, 1] > walk[:, 0])
    open_walk = walk[:, :2].max(axis=1) <= 0
    grid = np.mgrid[32.25:35.61:.05, 9.75:13.76:.05].reshape(2, -1).T
    surface = probe(page, anchor + grid @ frame)
    open_grid = (surface[:, :2].max(axis=1) <= 0).sum()
    if report:
        print('Lane gaps', gaps, 'asphalt margins', margins, 'walk gaps', open_walk.sum(),
              'covered walk non-concrete', (~concrete[covered]).sum(), 'open grid', open_grid, '/', len(grid))
        if diagnostic:
            print('Diagnostic only. Use --rebuilt-groundedge to check actual smoothing.')
    if diagnostic:
        return

    assert concrete[covered].all(), 'covered walk must be concrete'
    if rebuilt_edge:
        assert not open_walk.any(), 'open approach on rebuilt edge'
    elif prior_raw is not None:
        # The original asphalt-to-concrete transition can include a thin raw seam.
        was_paved = probe(prior_raw, points)[:, :2].max(axis=1) > 0
        assert not (open_walk & was_paved & ~covered).any(), 'new raw walk gap'
    assert open_grid == 0, 'open seam under cover'


def check_frontage(baked, anchor, frame):
    """Accept asphalt on the approach, reject gaps and asphalt under the walk cover."""
    j, i = np.indices(baked.shape[:2])
    u, v = np.moveaxis((ORIGIN + (np.stack((i, j), axis=-1) - .5) * ground.STEP - anchor) @ frame, -1, 0)
    strip = (u > 31.6) & (u < 33.5)
    frontage = baked.copy()
    frontage[strip & (v > 5) & (v < 8.8), :3] = [200, 140, 0]
    # Positive distance for both materials at the joint keeps the transition paved.
    asphalt, concrete = probe(frontage, anchor + np.array([[32.6, 7]]) @ frame)[0, :2]
    assert asphalt > max(0, concrete)
    check_surface(frontage, anchor, frame, rebuilt_edge=True, report=False)
    broken = frontage.copy()
    broken[strip & (u < 33.0) & (abs(v - 7.5) < .65), :3] = 0
    check_surface(broken, anchor, frame, prior_raw=broken, report=False)
    case = TestCase()
    with case.assertRaisesRegex(AssertionError, 'new raw walk gap'):
        check_surface(broken, anchor, frame, prior_raw=frontage, report=False)
    with case.assertRaisesRegex(AssertionError, 'open approach on rebuilt edge'):
        check_surface(broken, anchor, frame, rebuilt_edge=True, report=False)
    wrong = frontage.copy()
    wrong[strip & (abs(v - 12) < .65), :3] = [200, 80, 0]
    with case.assertRaisesRegex(AssertionError, 'covered walk must be concrete'):
        check_surface(wrong, anchor, frame, rebuilt_edge=True, report=False)
    seam = frontage.copy()
    seam[(u < 32.23) & (abs(v - 11) < .7), :3] = 0
    check_surface(seam, anchor, frame, diagnostic=True, report=False)
    for edge in (False, True):
        with case.assertRaisesRegex(AssertionError, 'open seam under cover'):
            check_surface(seam, anchor, frame, rebuilt_edge=edge, report=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('ground', 'groundedge', 'rebuilt-ground', 'rebuilt-groundedge'):
        parser.add_argument('--' + name, type=Path)
    args = parser.parse_args()
    anchor, frame, lot, walk, roads, building = survey()
    # Exercise real corner rounding, tidy, and page encoding on just the local survey.
    layers = dict(drive=[lot], wc=[walk], road=[roads], bld=[building])

    def near(layer, bounds, clip=True):
        return np.array(layers.get(layer, []), dtype=object)

    world = SimpleNamespace(walks={}, extra=set(), near=near, walk_page=lambda _: None,
                            junctions=np.empty((0, 3)),
                            ltree={kind: s.STRtree([]) for kind in ('p_paved', 'p_dirt')})
    with patch.object(ground, 'W', world):
        geo = ground.geometry(KEY)
        with patch.object(ground, 'triangle_cover'):
            original = ground.page(KEY, geo)
        baked = ground.page(KEY, geo)
    assert (probe(original, np.linspace(START, END, 481))[:, :3].max(axis=1) <= 0).any()
    check_frontage(baked, anchor, frame)
    print('Asphalt frontage and negative regression cases passed')
    for name, path in [('survey', None), *vars(args).items()]:
        if name != 'survey' and path is None:
            continue
        print(name)
        old = read_cell(path) if path else original
        if name.startswith('rebuilt'):
            baseline = getattr(args, name.removeprefix('rebuilt_'))
            new, old = old, read_cell(baseline) if baseline else None
            edge = name == 'rebuilt_groundedge'
            check_surface(new, anchor, frame, prior_raw=None if edge else old, rebuilt_edge=edge)
            if old is None:
                if not edge:
                    print('Supply --ground to compare raw approach gaps.')
                continue
            assert np.array_equal(old[..., 3], new[..., 3]), 'authority changed'
            if name == 'rebuilt_groundedge':
                # Edge smoothing may also change distances in neighbouring samples.
                print('Mended page differences', np.any(old != new, axis=2).sum())
                continue
        else:
            new = old.copy()
            ground.triangle_cover(new, KEY, roads)
        changed = np.any(new != old, axis=2)
        if name == 'survey':
            assert changed.any() and np.array_equal(new, baked)
        assert np.array_equal(old[..., 2:], new[..., 2:]) and np.all(new >= old)
        assert (old[changed, 3] == 255).all() and (old[changed, :3] < 128).all()
        points = ORIGIN + (np.argwhere(changed)[:, ::-1] - .5) * ground.STEP
        uv = (points - anchor) @ frame
        assert np.all((uv >= [31.8, 9.74]) & (uv <= [35.91, 13.76]))
        assert not s.intersects_xy(walk, *points.T).any()
        assert (s.distance(roads, s.points(points)) > .5).all()
        if name == 'rebuilt_ground':
            continue
        again = new.copy()
        ground.triangle_cover(again, KEY, roads)
        assert np.array_equal(again, new)
        print(int(changed.sum()), 'changed samples')
        check_surface(new, anchor, frame, prior_raw=old, diagnostic=name == 'groundedge')

    # Deliberately place protected samples inside the gap.
    for channel in range(4):
        protected = original.copy()
        protected[..., channel] = 254 if channel == 3 else 128
        expected = protected.copy()
        ground.triangle_cover(protected, KEY, roads)
        assert np.array_equal(protected, expected)
    untouched = original.copy()
    ground.triangle_cover(untouched, (-3, 6), roads)
    ground.triangle_cover(untouched, KEY, roads, np.full_like(original, 255))
    ground.triangle_cover(untouched, KEY, s.box(-285, 975, -265, 995))
    assert np.array_equal(untouched, original)


if __name__ == '__main__':
    main()
