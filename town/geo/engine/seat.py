"""How far a one-off building must be raised so that its street front stands on the street.
The game seats a building at most 1.35 m above the lowest ground of its ring; on a slope that buries the street side.
seat(rec, lines) -> dict(front, low, high, width) in metres relative to that datum. Run it to print a table."""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'lib'))
import numpy as np
import terrain
from shapely.geometry import LineString, Point
from shapely.strtree import STRtree
ROUTES = os.path.join(HERE, '..', '..', 'detail-pass/Assets/StreamingAssets/Amherst/routes.bin')


def roads(path=ROUTES):
    return STRtree([LineString(list(zip(r[2][::2], r[2][1::2]))) for r in json.load(open(path))['roads'] if r[1] > 0 and len(r[2]) >= 4])


def seat(rec, tree):
    ox, os_ = rec['origin']; ring = rec['ring']; pts = []
    for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1]):
        n = max(1, int(math.hypot(bx - ax, by - ay) / 2))
        for k in range(n):
            pts.append((ax + (bx - ax) * (k + .5) / n, ay + (by - ay) * (k + .5) / n))
    g = terrain.around(rec['origin'], ring)
    h = np.array([g(x, y) for x, y in pts])
    d = np.array([tree.geometries[tree.nearest(Point(ox + x, os_ - y))].distance(Point(ox + x, os_ - y)) for x, y in pts])
    near = d < d.min() + 4
    return dict(front=float(np.median(h[near])), fmin=float(h[near].min()), fmax=float(h[near].max()), low=float(h.min()), high=float(h.max()), road=float(d.min()))


def default_seat(s):
    """Raise a buried front to the street: all of it for shops at the kerb, at most 2.5 m on open campus slopes."""
    if s['front'] <= .35:
        return 0.0
    return round(s['front'] if s['road'] < 16 and s['front'] < 3.2 else min(s['front'], 2.5), 2)


def profile(rec, seat_m):
    """Ground along every ring edge, relative to the model's own z=0 once it is raised by seat_m."""
    g = terrain.around(rec['origin'], rec['ring']); ring = rec['ring']
    for k, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
        n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 5) + 1)
        print(f'edge {k} ({a[0]:.1f},{a[1]:.1f}) to ({b[0]:.1f},{b[1]:.1f}):', ' '.join(f'{g(a[0] + (b[0] - a[0]) * t / (n - 1), a[1] + (b[1] - a[1]) * t / (n - 1)) - seat_m:.2f}' for t in range(n)))


if __name__ == '__main__':
    import glob
    if len(sys.argv) > 1:
        recs = {r['id']: r for r in json.load(open(os.path.join(HERE, '..', 'records/buildings.json')))}
        s = seat(recs[sys.argv[1]], roads()); up = float(sys.argv[2]) if len(sys.argv) > 2 else default_seat(s)
        print(f'raised {up} m; ground height along the walls in metres, 0 = the floor of your model (points every ~5 m):')
        profile(recs[sys.argv[1]], up); sys.exit()
    recs = {r['id']: r for r in json.load(open(os.path.join(HERE, '..', 'records/buildings.json')))}
    tree = roads()
    for f in sorted(glob.glob(os.path.join(HERE, '..', 'out/landmarks/*.npz'))):
        i = os.path.basename(f)[:-4]; s = seat(recs[i], tree)
        print(i.ljust(18), ' '.join(f'{k} {v:6.2f}' for k, v in s.items()), 'BURIED' if s['front'] > .35 else 'HIGH' if s['front'] < -.5 else '')
