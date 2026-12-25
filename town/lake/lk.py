"""What the lake scripts share: places, projection, cells, the drive. Map metres: x east, y SOUTH; heights are the game's (elevation - 95)."""
import json, os, pickle, sys
import numpy as np, shapely, shapely.ops
from shapely.geometry import LineString, Point, Polygon, box, shape
from shapely.ops import linemerge, unary_union
D = os.path.dirname(os.path.abspath(__file__)); OUT = D + '/out'; RAW = os.environ.get('LAKE_RAW', OUT + '/raw'); DOWN = D + '/../downtown'
CELL = 144; EDGE_ROAD = -8400.; EDGE_GROUND = -9300.; DATUM = -95.; LEVEL = 253.54 + DATUM   # summer level of the water: the flat surface of the 1 m elevation model
FOOT = .3048
lon = lambda x: x / 82350 - 72.515; lat = lambda y: 42.39 - y / 111090
def to_map(g): return shapely.transform(g, lambda c: np.c_[(c[:, 0] + 72.515) * 82350, (42.39 - c[:, 1]) * 111090])
def layer(n): return [(to_map(shapely.force_2d(shape(f['geometry']))), f['properties']) for f in pickle.load(open(f'{RAW}/{n}.pkl', 'rb')) if f['geometry']]
def cells(g, x=(30, 75), y=(-105, -55)):
    p = shapely.prepared.prep(g); return {(i, j) for i in range(*x) for j in range(*y) if p.intersects(box(i * CELL, j * CELL, (i + 1) * CELL, (j + 1) * CELL))}
def street(n): m = unary_union([g for g, p in layer('roads') if p['STREETNAME'] == n]); return linemerge(m) if m.geom_type != 'LineString' else m
def lake(): return max((g for g, p in layer('hydp') if p['NAME'] == 'Lake Wyola'), key=lambda g: g.area)
def cut(l, a, b): a, b = sorted((l.project(a), l.project(b))); return shapely.ops.substring(l, a, b)
def drive():
    """The way from the old map to the lake: Wendell Road from the old edge to its fork, Locks Pond Road, Lakeview Road to its end. Each line runs away from the old map."""
    w = [g for g in street('WENDELL ROAD').geoms if g.length > 50]; l = street('LOCKS POND ROAD'); v = max(street('LAKEVIEW ROAD').geoms, key=lambda g: g.length); run = lambda g, p: g if Point(g.coords[0]).distance(p) < Point(g.coords[-1]).distance(p) else shapely.reverse(g)
    south = run(min(w, key=lambda g: g.distance(Point(8644, -6903))), Point(8644, -6903)); fork = min((Point(l.coords[0]), Point(l.coords[-1])), key=lambda p: -p.y); l = run(l, fork); w = min((g for g in w if g is not south), key=lambda g: g.distance(fork))
    a = Point(south.coords[-1]); first = south.intersection(box(0, -20000, 20000, EDGE_ROAD)); return LineString([*first.coords, *list(run(cut(w, a, fork), a).coords)[1:]]), l, run(v, Point(l.coords[-1]))
def near(margin=120):
    """Cells to add in full: the drive beyond the old map and the lake, each with a margin of wood."""
    return core(margin) | cells(street('WENDELL ROAD').intersection(box(7300, -13000, 7700, -12050)).buffer(30)) | {(52, -70)}      # and the old road east of the lake, so that no lane is cut off
def core(margin=120): return cells(unary_union(drive()).buffer(margin)) | cells(lake().buffer(margin))
_land = {}
def height(x, y, what='height'):
    """Ground of the strip (or 'old': the map as it was) at any point, as the game interpolates it: two triangles a square, split from north-east to south-west."""
    if not _land: _land.update(np.load(OUT + '/land.npz'))
    H = _land[what]; u = np.clip((np.asarray(x, float) - _land['x0']) / 3, 0, H.shape[1] - 1.001); v = np.clip((np.asarray(y, float) - _land['y0']) / 3, 0, H.shape[0] - 1.001); i, j = u.astype(int), v.astype(int); u, v = u - i, v - j; a, b = H[j, i + 1] * .01, H[j + 1, i] * .01
    return np.where(u + v <= 1, a * u + b * v + H[j, i] * .01 * (1 - u - v), a * (1 - v) + b * (1 - u) + H[j + 1, i + 1] * .01 * (u + v - 1))
