"""Check local plan clearances after placement. Run beside check.py.

Each pair marks points along the same passage. Erode the free surface by
half the required width to test continuity, including across polygon joins.
This checks a round footprint, not steering or vehicle turning radius.
"""
import json
from pathlib import Path

import shapely as sh

import check


# Map metres (east, south). Coordinates survive changes to placement order.
PASSAGES = (
    ('west south', 'walk', 1.5, (-577.02, 1633.08), (-577.20, 1636.27)),
    ('west', 'walk', 1.5, (-490.00, 1391.90), (-493.13, 1393.54)),
    ('town lot', 'walk', 1.5, (-464.51, 1380.76), (-463.34, 1390.79)),
    ('east mid', 'walk', 1.5, (-275.80, 1502.23), (-275.68, 1513.08)),
    ('south', 'walk', 1.5, (-282.43, 1737.32), (-290.20, 1737.51)),
    ('bank service', 'drive', 2.7, (-430.00, 1682.75), (-413.10, 1682.63)),
    ('town lane', 'drive', 2.7, (-433.77, 1517.42), (-419.14, 1517.08)),
    ('west service', 'drive', 2.7, (-552.91, 1648.55), (-550.00, 1649.70)),
)


def blocked(layout):
    check.load(layout)
    obstacles = sh.STRtree([g for _, g in check.SOL] + check.BEDS)
    paths = [(w['use'], sh.make_valid(sh.Polygon(list(zip(w['p'][::2], w['p'][1::2])))))
             for w in layout['walks']]
    for name, use, width, start, end in PASSAGES:
        # Limit detours to the immediate approach, not another block.
        area = sh.LineString([start, end]).buffer(5)
        path = sh.union_all([g for kind, g in paths if kind == use and g.intersects(area)])
        solids = sh.union_all(obstacles.geometries[obstacles.query(area)])
        free = path.intersection(area).difference(solids).buffer(-width / 2, quad_segs=32)
        if not any(part.covers(sh.MultiPoint([start, end])) for part in sh.get_parts(free)):
            yield name


if __name__ == '__main__':
    layout = json.loads(Path(__file__).with_name('out').joinpath('downtown.json').read_bytes())
    failed = list(blocked(layout))
    if failed:
        raise SystemExit('Blocked passages: ' + ', '.join(failed))
    print(f'{len(PASSAGES)} downtown passages clear on plan')
