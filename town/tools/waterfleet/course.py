"""Fort River in map metres (east, south). Requires Shapely 2.1+."""
from itertools import pairwise
from math import dist, exp, sin

import shapely as sh


# FortWater in game 88309d4b interpolates linearly at nine-metre stations.
_FORT = (3390, 3392, 3396, 3402, 3407, 3417, 3430, 3441, 3453, 3463,
         3470, 3475, 3481, 3493, 3500, 3507, 3516, 3526, 3537, 3547,
         3555, 3562, 3564, 3566, 3572, 3578, 3579)


def _mid(a, b):
    return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)


def _axis(poly, inlet, outlet):
    # Sample both banks densely. In a hole-free channel the dual of the
    # constrained triangulation is a tree. Follow only the unique path
    # between the ends, taking midpoints of successive shared edges.
    mesh = sh.constrained_delaunay_triangles(poly.segmentize(2.0))
    triangles = sh.get_parts(mesh)
    start, end = (int(sh.distance(triangles, sh.Point(q)).argmin())
                  for q in (inlet, outlet))
    edges = {}
    graph = [[] for _ in triangles]
    for i, tri in enumerate(triangles):
        for a, b in pairwise(tri.exterior.coords):
            key = (a, b) if a < b else (b, a)
            j = edges.setdefault(key, i)
            if i != j:
                mid = _mid(a, b)
                graph[i].append((j, mid))
                graph[j].append((i, mid))

    parent = {start: (None, inlet)}
    queue = [start]
    for i in queue:
        if i == end:
            break
        for j, mid in graph[i]:
            if j not in parent:
                parent[j] = (i, mid)
                queue.append(j)
    path = [outlet]
    i = end
    while i is not None:
        i, mid = parent[i]
        path.append(mid)
    return path[::-1]


def _sample(path, step=3.0):
    """Uniform arc-length samples including both ends."""
    lengths = [dist(a, b) for a, b in pairwise(path)]
    total = sum(lengths)
    n = max(1, round(total / step))
    j = 0
    base = 0.
    yield path[0]
    for i in range(1, n):
        s = total * i / n
        while base + lengths[j] <= s:
            base += lengths[j]
            j += 1
        f = (s - base) / lengths[j]
        yield tuple(a + (b-a)*f for a, b in zip(path[j], path[j+1]))
    yield path[-1]


def _blur(values, sigma):
    # Evenly spaced samples, reflected about endpoints to preserve them.
    n = min(len(values)-1, round(3*sigma))
    weights = [exp(-.5*(j/sigma)**2) for j in range(1, n+1)]
    norm = 1 + 2*sum(weights)
    v = ([2*values[0]-x for x in values[n:0:-1]] + values +
         [2*values[-1]-x for x in values[-2:-n-2:-1]])
    return [(v[i]+sum(w*(v[i-j]+v[i+j]) for j, w in enumerate(weights, 1)))/norm
            for i in range(n, n+len(values))]


def _smooth(path):
    dense = list(_sample(path, 1.))
    smooth = list(zip(*(_blur(list(col), 3.25) for col in zip(*dense))))
    smooth[0], smooth[-1] = path[0], path[-1]
    return smooth


def _tie(points, bridge):
    # Taper the perpendicular correction to zero over 45 m on either side.
    line = sh.LineString(points)
    s = line.project(sh.Point(bridge))
    x, y = line.interpolate(s).coords[0]
    dx, dy = bridge[0]-x, bridge[1]-y
    t = 0.
    for i, (a, b) in enumerate(pairwise(points), 1):
        t += dist(a, b)
        if t > s+45:
            break
        if t < s-45:
            continue
        u = 1-abs(s-t)/45
        f = u*u*(3-2*u)
        points[i] = (b[0]+dx*f, b[1]+dy*f)


def _join(a, b, c, d):
    # Hermite transition b -> c, matching the two incoming segments.
    length = dist(b, c)
    n = round(length/2)
    for i in range(1, n):
        u = i/n
        f = u*u*(3-2*u)
        g = length*u*(1-u)**2/dist(a, b)
        h = length*u*u*(1-u)/dist(c, d)
        yield tuple(y + (z-y)*f + (y-x)*g - (w-z)*h
                    for x, y, z, w in zip(a, b, c, d))


def course(atlas):
    """Return downstream (east, south, halfwidth) float tuples, about 3 m apart."""
    lines = {s['id']: s['points'] for s in atlas['streams']}
    areas = {a['id']: a['rings'][0] for a in atlas['areas']
             if a['id'] in ('P642.0', 'P10362.0')}
    upper = []
    for key in ('L14845.0', 'L15256.0', 'L15274.0', 'L15275.0', 'L20136.0', 'L20599.0'):
        part = [tuple(p) for p in lines[key]]
        if upper:
            if dist(upper[-1], part[-1]) < dist(upper[-1], part[0]):
                part.reverse()
            if upper[-1] != part[0]:
                gap = sh.Polygon(areas['P642.0'])
                upper.extend(_axis(gap, upper[-1], part[0])[1:])
            part = part[1:]
        upper.extend(part)

    # The short edge clipped against the southwest town line is the outlet.
    ring = areas['P10362.0']
    river = sh.Polygon(ring)
    border = sh.Polygon(atlas['town']).boundary
    exit_edge = min(pairwise(ring), key=lambda e: sum(border.distance(sh.Point(p)) for p in e))
    lower = _axis(river, upper[-1], _mid(*exit_edge))

    # Re-space between short smoothing passes. This rounds sharp vertices
    # without averaging across adjacent legs of a hairpin.
    path = upper + lower[1:]
    for _ in range(3):
        path = _smooth(path)
    for bridge in atlas['structures']:
        if bridge['id'] in ('A08005', 'A08006'):
            _tie(path, bridge['xy'])

    # Keep the meander east of S East St. Rejoin GIS on the two straight
    # approaches, beyond the ends of the photographed reach.
    def nearest(p):
        return min(range(len(path)), key=lambda i: dist(path[i], p))

    up = nearest((900, 3548))
    down = nearest((580, 3326))
    photo = [(float(630+9*i), float(y)) for i, y in enumerate(_FORT)][::-1]
    before = path[:up+1] + list(_join(path[up-1], path[up], *photo[:2]))
    after = list(_join(*photo[-2:], path[down], path[down+1])) + path[down:]
    points = list(_sample(before + photo[:1]))[:-1]
    for a, b in pairwise(photo):
        points.extend(list(_sample([a, b]))[:-1])
    points.extend(_sample(photo[-1:] + after))

    start = min(range(len(points)), key=lambda i: dist(points[i], upper[-1]))
    widths = _widths(points, start, river, path[down][0], path[up][0])
    return [(float(x), float(y), float(w)) for (x, y), w in zip(points, widths)]


def _widths(points, start, river, west, east):
    # Line features lack bank outlines. Widen gradually downstream, then
    # use bank clearance except where the photo supersedes the polygon.
    widths = [5.45 + 1.4*i/start + .55*sin(i*.061) + .37*sin(i*.139)
              for i in range(start)]
    clearance = sh.distance(sh.points(points[start:]), river.boundary)
    for p, w in zip(points[start:], clearance):
        if west <= p[0] <= east:
            widths.append(8.4 + .75*sin(p[0]/25))
        else:
            widths.append(min(12., max(6., 1.65 + .8*float(w))))

    # Limit width in the tightest bends so perpendicular bank offsets
    # do not double back. Feather reductions into neighbouring sections.
    widths = _blur(widths, 5.)
    for i, (a, b, c) in enumerate(zip(points, points[1:], points[2:]), 1):
        cross = abs((b[0]-a[0])*(c[1]-b[1]) - (b[1]-a[1])*(c[0]-b[0]))
        if cross:
            radius = dist(a, b)*dist(b, c)*dist(a, c)/(2*cross)
            limit = max(4.5 if i < start else 5.8, .97*radius)
            widths[i] = min(widths[i], limit)
    for _ in range(2):
        for i in range(1, len(widths)):
            widths[i] = min(widths[i], widths[i-1] + .26)
        widths.reverse()
    return _blur(widths, 1.2)
