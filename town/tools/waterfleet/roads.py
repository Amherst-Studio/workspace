"""Fort River centreline contacts, in map metres (east, south).

Input road schema from Amherst src/map.json (© OpenStreetMap contributors,
ODbL 1.0, https://www.openstreetmap.org/copyright). No data loaded on import.
"""
from collections import defaultdict
from math import floor, hypot

_EPS = 1e-8   # numerical slack in metres
_MERGE = 0.10  # one coordinate step in src/map.json
_CELL = 64


def _segments(points):
    """Start, unit tangent, length and cumulative distance for nonzero edges."""
    prev = None
    station = 0.0
    for x, s in points:
        if prev is not None:
            a, b = prev
            dx, ds = x - a, s - b
            length = hypot(dx, ds)
            if length:
                yield a, b, dx / length, ds / length, length, station
                station += length
        prev = x, s


def _cells(edge):
    # Sample long edges in chunks to bound the cost of diagonal bounding boxes.
    x, s, dx, ds, length, _ = edge
    count = 1 + int(length / _CELL)
    for i in range(1, count + 1):
        t = length * i / count
        u, v = edge[0] + dx * t, edge[1] + ds * t
        for j in range(floor((min(x, u) - _EPS) / _CELL),
                       floor((max(x, u) + _EPS) / _CELL) + 1):
            for k in range(floor((min(s, v) - _EPS) / _CELL),
                           floor((max(s, v) + _EPS) / _CELL) + 1):
                yield j, k
        x, s = u, v


def _contact(river, road):
    """Return paired river and road distances at both ends of a contact."""
    x, s, a, b, length, start = river
    u, v, c, d, size, offset = road
    ex, es = u - x, v - s
    det = a * d - b * c
    side = ex * b - es * a
    if abs(det) < 1e-7 and max(abs(side), abs(side - size * det)) <= _EPS:
        # Collinear. Order the overlap downstream even for a reversed road.
        t = ex * a + es * b
        sign = 1 if a * c + b * d > 0 else -1
        end = t + sign * size
        lo, hi = max(0.0, min(t, end)), min(length, max(t, end))
        if hi < lo - _EPS:
            return None
        if hi < lo:
            lo = hi = min(length, max(0.0, lo))
        return start + lo, start + hi, offset + sign * (lo - t), offset + sign * (hi - t)
    if det:
        t, w = (ex * d - es * c) / det, side / det
        if -_EPS <= t <= length + _EPS and -_EPS <= w <= size + _EPS:
            t = start + min(length, max(0.0, t))
            w = offset + min(size, max(0.0, w))
            return t, t, w, w
    return None


def _distinct(hits):
    # Join split overlaps and shared vertices on BOTH polylines. Comparing
    # only positions would conflate returns to the same point on a meander.
    hits.sort()
    lo, hi, first, last = hits[0]
    for a, b, p, q in hits[1:]:
        # Roundoff can sort a vertex touch just after the overlap it starts.
        if b - a <= _EPS and abs(a - lo) <= _EPS and abs(p - first) <= _EPS:
            continue
        if (abs(a - hi) <= _EPS and abs(p - last) <= _EPS
                and (last - first) * (q - p) >= 0):
            # Contiguous with no reversal, so both station midpoints agree.
            hi, last = b, q
        elif (b - a <= _EPS and abs(a - hi) <= _MERGE + _EPS
              and abs(p - last) <= _MERGE + _EPS):
            continue
        else:
            yield (lo + hi) / 2, (first + last) / 2
            lo, hi, first, last = a, b, p, q
    yield (lo + hi) / 2, (first + last) / 2


def crossings(path, roads):
    """Return downstream contacts between the river axis and all road classes.

    path is a sequence of (east, south, halfwidth). Width does not extend
    either centreline. roads entries are [name, kind, [x0, s0, x1, s1, ...]].
    Include endpoint touches and represent a continuous overlap once at its
    midpoint. Collapse near repeats within 10 cm along both lines per index.
    Keep distinct indices even at shared nodes. Tangents follow road order,
    taking the incoming nonzero edge at a vertex. No bridge or grade inference.
    """
    grid = defaultdict(list)
    for edge in _segments((x, s) for x, s, _ in path):
        for cell in set(_cells(edge)):
            grid[cell].append(edge)
    result = []
    if not grid:
        return result

    for index, (name, kind, coords) in enumerate(roads):
        points = iter(coords)
        edges = list(_segments(zip(points, points, strict=True)))
        hits = []
        for edge in edges:
            nearby = set()
            for cell in _cells(edge):
                nearby.update(grid.get(cell, ()))
            for river in nearby:
                hit = _contact(river, edge)
                if hit is not None:
                    hits.append(hit)
        if not hits:
            continue
        for distance, along in _distinct(hits):
            for x, s, dx, ds, length, start in edges:
                if along <= start + length + _EPS:
                    t = min(length, max(0.0, along - start))
                    result.append(dict(road=index, x=x + t * dx, south=s + t * ds,
                                       distance=distance, dx=dx, ds=ds, name=name, kind=kind))
                    break
    return sorted(result, key=lambda hit: (hit["distance"], hit["road"]))
