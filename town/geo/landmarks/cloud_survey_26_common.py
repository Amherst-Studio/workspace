"""Measured roof sections and recessed joinery for survey-26's linked houses."""
from itertools import pairwise
from math import hypot, dist

from shapely import constrained_delaunay_triangles, get_parts, orient_polygons
from shapely.geometry import LineString, Point, Polygon

from old_campus_common import W, bx, face, lamp, q, wall


def height(plane, point):
    a, b, c = plane
    x, y = point
    return a*x + b*y + c


def above(p, q):
    """Half-plane where the first roof plane is higher, within the local survey frame."""
    a, b, c = (i-j for i, j in zip(p, q))
    n = hypot(a, b)
    if n < 1e-9:
        return Polygon([(-100, -100), (100, -100), (100, 100), (-100, 100)]) if c >= 0 else Polygon()
    if abs(c/n) >= 150:
        return above((0, 0, c), (0, 0, 0))
    x, y = -a*c/n**2, -b*c/n**2
    dx, dy = 300*a/n, 300*b/n
    return Polygon([(x+dy, y-dx), (x-dy, y+dx),
                    (x-dy+dx, y+dx+dy), (x+dy+dx, y-dx+dy)])


def polygons(geom):
    if geom.geom_type == 'Polygon':
        if geom.area > 1e-6:
            yield orient_polygons(geom)
    elif hasattr(geom, 'geoms'):
        for part in geom.geoms:
            yield from polygons(part)


def envelope(outline, sections):
    """The lower planes of each gable/hip, with overlaps resolved at their valleys."""
    faces = []
    for domain, planes in sections:
        for plane in planes:
            cell = outline.intersection(domain)
            for other in planes:
                if other != plane:
                    cell = cell.intersection(above(other, plane))
            if cell.area > 1e-6:
                faces.append((cell, plane))
    for i, (cell, plane) in enumerate(faces):
        for j, (other, other_plane) in enumerate(faces):
            if j == i or not cell.intersects(other):
                continue
            if other_plane == plane and j > i:
                continue
            cell = cell.difference(other.intersection(above(other_plane, plane)))
        for region in polygons(cell):
            yield region, plane


def segments(line, cuts):
    distances = {0., line.length}
    for shape in cuts:
        for part in get_parts(line.intersection(shape)):
            if hasattr(part, 'coords'):
                distances.update(line.project(Point(c)) for c in part.coords)
    for a, b in pairwise(sorted(distances)):
        if b-a > 1e-5:
            yield a, b, line.interpolate((a+b)/2)


def wall_panel(m, p0, p1, line, cuts, grade, entries, colors, lod):
    siding, trim, _ = colors
    runs = list(cuts)
    plate = min(min(height(p, line.interpolate(s).coords[0]) for s in (a, b))
                for a, b, p in runs) - .12
    base = max(-1.49, grade - .30)

    def draw(f, length):
        openings = []
        for x, width, lo, hi, kind in entries:
            if hi > plate or x-width/2 < .08 or x+width/2 > length-.08:
                continue
            door = kind == 'entry'
            openings.append(W(x, width, lo, hi, door=door, depth=.14,
                              bars=(0, 1) if kind == 'window' else (0, 0),
                              frame=trim, glass=('#bcb9af' if kind == 'garage' else '#363f42'), leaf='#53584e',
                              sill=kind == 'window', head=None))
        wall(f, length, base, plate, siding, openings, lod, 'clapboard')
        if not lod:
            for x, width, lo, hi, kind in entries:
                if kind == 'garage' and hi <= plate:
                    a, b = x-width/2+.09, x+width/2-.09
                    q(f, a, b, lo+.07, hi-.07, -.105, '#bdbab0', 'paint')
                    for seam in range(1, 4):
                        z = lo+(hi-lo)*seam/4
                        q(f, a, b, z,z+.015,-.100,'#8f8c82','paint')
        for a, b, plane in runs:
            z0, z1 = (height(plane, line.interpolate(s).coords[0]) for s in (a, b))
            f.poly([(a, 0, plate), (b, 0, plate), (b, 0, z1), (a, 0, z0)],
                   'clapboard', siding)
            if not lod:
                f.poly([(a, -.022, z0-.12), (b, -.022, z1-.12),
                        (b, -.022, z1), (a, -.022, z0)], 'paint', trim)
        if not lod:
            for o in openings:
                if o['door']:
                    x, y = o['x0'], o['x1']
                    bx(f, x-.04, y+.04, -.1, .25, o['z0']-.10, o['z0']-.004,
                       '#9b978c', 'concrete')
                    if y+.4 < length and o['z1']+.2 < plate:
                        lamp(f, y+.26, o['z1']-.15)
    face(m, p0, p1, draw)


def house(m, ring, sections, grades, openings, colors, lod):
    """Draw visible roof planes and exterior walls for one measured footprint."""
    outline = orient_polygons(Polygon(ring))
    faces = list(envelope(outline, sections))
    siding, trim, roof_color = colors
    for region, plane in faces:
        for tri in get_parts(constrained_delaunay_triangles(region)):
            coords = list(orient_polygons(tri).exterior.coords)[:-1]
            m.poly([(*p, height(plane, p)) for p in coords], 'roof_asphalt', roof_color)

    for region, plane in faces:
        for a, b in pairwise(region.exterior.coords):
            line = LineString([a, b])
            if line.length < 1e-5:
                continue
            dx, dy = (b[0]-a[0])/line.length, (b[1]-a[1])/line.length
            probe = LineString([(x+.0001*dy, y-.0001*dx) for x, y in (a,b)])
            for lo, hi, mid in segments(probe, [r for r, _ in faces]):
                lower = [p for r, p in faces if r.covers(mid)]
                if not lower:
                    continue
                other = max(lower, key=lambda p: height(p, mid.coords[0]))
                if height(plane, mid.coords[0])-height(other, mid.coords[0]) < .005:
                    continue
                xy = [line.interpolate(s).coords[0] for s in (lo, hi)]
                x, y = xy
                top_x, top_y = height(plane, x), height(plane, y)
                pts = [(*x, min(height(other, x), top_x)),
                       (*y, min(height(other, y), top_y)), (*y, top_y), (*x, top_x)]
                if dist(pts[0], pts[-1]) < 1e-5:
                    pts.pop()
                if dist(pts[1], pts[2]) < 1e-5:
                    pts.pop(2)
                m.poly(pts, 'clapboard', siding)

    for i, (a, b) in enumerate(pairwise(outline.exterior.coords)):
        line = LineString([a,b])
        dx, dy = (b[0]-a[0])/line.length, (b[1]-a[1])/line.length
        probe = LineString([(x-.0001*dy, y+.0001*dx) for x, y in (a,b)])
        runs = []
        for start, end, mid in segments(probe, [r for r, _ in faces]):
            candidates = [p for r, p in faces if r.distance(mid)<1e-6]
            if candidates:
                runs.append((start, end, max(candidates, key=lambda p: height(p, mid.coords[0]))))
        if runs:
            wall_panel(m, a, b, line, runs, grades[i], openings.get(i, ()), colors, lod)
