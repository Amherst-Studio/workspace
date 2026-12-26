"""Planar roof and recessed openings for the linked duplexes in survey 33."""

from dataclasses import dataclass
import math

from shapely import constrained_delaunay_triangles, set_precision
from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

from old_campus_common import W, bx, face, lamp, uv, wall


@dataclass(frozen=True)
class Roof:
    bounds: tuple
    axis: int
    ridge: float
    height: float
    slopes: tuple
    colors: tuple

    def z(self, point):
        delta = point[self.axis] - self.ridge
        return self.height - abs(delta) * self.slopes[int(delta >= 0)]


def polygons(geom):
    if geom.is_empty:
        return
    if geom.geom_type == 'Polygon':
        if geom.area > .00001:
            yield orient(geom, 1)
    elif hasattr(geom, 'geoms'):
        for member in geom.geoms:
            yield from polygons(member)


def wall_edge(m, a, b, za, zb, lod, siding, front, entry, grade, upper):
    """Build the full facade with apertures below the sloping wall head."""
    length = math.dist(a, b)
    head = min(za, zb)
    trim = '#e1ddd1'
    sill = grade + .81
    foundation = grade - .21
    door_start = grade + .09

    def draw(f, width):
        openings = []
        if entry and head > door_start + 2.25:
            openings.append(W(width * .32, .96, door_start, door_start+2.10,
                              door=True, depth=.16, frame=trim, head=None))
        if width > 2.2 and head > sill + 1.29:
            fractions = (.69,) if entry else ((.26, .72) if width > 5.2 else (.50,))
            for c in fractions:
                x = width*c
                openings.append(W(x, 1.08 if width < 5.2 else 1.35, sill,
                                  sill+1.17, bars=(1, 1 if front else 0),
                                  depth=.13, frame=trim, head=None))
            if upper and head > sill+3.89:
                for c in (.26, .72) if width > 5.2 else (.50,):
                    openings.append(W(width*c, 1.08, sill+2.70, sill+3.75,
                                      bars=(1, 0), frame=trim, head=None))
        wall(f, width, -1.43, foundation, '#96918a', (), lod, 'concrete')
        wall(f, width, foundation, head, siding, openings, lod, 'clapboard')
        cap = [(0, 0, head), (width, 0, head)]
        if zb > head + .002:
            cap.append((width, 0, zb))
        if za > head + .002:
            cap.append((0, 0, za))
        if len(cap) > 2:
            f.poly(cap, 'clapboard', siding)
        f.poly([(0,-.021,za-.16), (width,-.021,zb-.16),
                (width,-.021,zb), (0,-.021,za)], 'paint', trim)
        if entry and openings and openings[0].get('door') and lod == 0:
            x = width*.32
            bx(f, x-.69, x+.69, 0, .48, grade-.11, door_start, '#97918a', 'concrete')
            lamp(f, x+.68, grade+1.93)
        if width > 3.8 and not front and lod == 0:
            bx(f, .17, .25, .015, .085, grade+.15, za-.15, '#a6a29a', 'metal')
    if length > .006 and head > foundation:
        face(m, a, b, draw)


def cap(m, a, b, left, right, color):
    za, zb = left.z(a), left.z(b)
    ya, yb = right.z(a), right.z(b)
    d0, d1 = za - ya, zb - yb
    if d0 * d1 < -1e-7:
        t = d0 / (d0-d1)
        mid = tuple(x + (y-x)*t for x, y in zip(a, b))
        cap(m, a, mid, left, right, color)
        cap(m, mid, b, left, right, color)
        return
    if abs(d0) + abs(d1) < .008:
        return
    ring = [(*a, ya), (*b, yb), (*b, zb), (*a, za)]
    if d0+d1 < 0:
        ring.reverse()
    pts = [p for p, q in zip(ring, ring[1:] + ring[:1]) if math.dist(p, q) > .002]
    if len(pts) > 2:
        m.poly(pts, 'clapboard', color)


def draw_linked(m, record, lod, angle, roofs, siding, frontage, details):
    footprint = set_precision(Polygon(uv(record['ring'], angle)), .005)
    remaining = footprint
    faces = []
    for roof in roofs:
        area = remaining.intersection(box(*roof.bounds))
        remaining = remaining.difference(area)
        for side in (0, 1):
            band = [-80, -80, 80, 80]
            band[roof.axis + (0 if side else 2)] = roof.ridge
            for poly in polygons(area.intersection(box(*band))):
                if poly.interiors:
                    raise ValueError('Roof zones should decompose without holes')
                roof_material, roof_color = roof.colors[side]
                for triangle in constrained_delaunay_triangles(poly).geoms:
                    points = list(orient(triangle, 1).exterior.coords)[:3]
                    m.poly([(*p, roof.z(p)) for p in points], roof_material, roof_color)
                faces.append((poly, roof))
    if remaining.area > .001:
        raise ValueError(f'Uncovered roof area {remaining.area:.2f} m²')
    # Node intersecting boundaries so a roof seam is emitted once, even across ridge splits.
    outline = unary_union([poly.boundary for poly, _ in faces])
    for line in getattr(outline, 'geoms', (outline,)):
        coords = list(line.coords)
        for a, b in zip(coords, coords[1:]):
            length = math.dist(a, b)
            if length < .004:
                continue
            u, v = mid = tuple((x+y)/2 for x,y in zip(a,b))
            dx, dy = (b[0]-a[0])/length, (b[1]-a[1])/length
            lpoint, rpoint = Point(u-dy*.002,v+dx*.002), Point(u+dy*.002,v-dx*.002)
            left = next((r for p,r in faces if p.covers(lpoint)), None)
            right = next((r for p,r in faces if p.covers(rpoint)), None)
            if left and right:
                cap(m, a, b, left, right, siding)
            elif left or right:
                if not left:
                    a, b, left = b, a, right
                    dx, dy = -dx, -dy
                front, entry, grade, upper = frontage(mid, (dy, -dx), length)
                wall_edge(m, a, b, left.z(a), left.z(b), lod, siding,
                          front, entry, grade, upper)
    if lod == 0:
        for x, y, width, depth, height, slot, color in details:
            p = Point(x, y)
            surface = next(r for poly,r in faces if poly.covers(p))
            z = surface.z((x,y))
            m.box(x-width/2,x+width/2,y-depth/2,y+depth/2,z-.12,z+height,slot,color,'d')
