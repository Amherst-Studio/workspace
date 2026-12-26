"""Measured roof sections and recessed joinery for survey-26's linked houses."""
from itertools import pairwise
from math import hypot, dist

from shapely import constrained_delaunay_triangles, get_parts, orient_polygons
from shapely.geometry import LineString, Point, Polygon

from old_campus_common import W, bx, face, lamp, offset, q, wall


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


def entry_detail(f, opening, grade, trim, style):
    """Build a cased entrance and its site-specific shelter or landing."""
    a, b, lo, hi = (opening[k] for k in ('x0','x1','z0','z1'))
    x = (a+b)/2
    q(f, a-.12, a+.025, lo, hi+.13, .028, trim, 'wood')
    q(f, b-.025, b+.12, lo, hi+.13, .028, trim, 'wood')
    q(f, a+.025, b-.025, hi-.04, hi+.13, .028, trim, 'wood')

    # A sill-level landing and one lower nosing when the grade calls for it.
    half, depth = {'portico': (.99, 1.04), 'bracket': (.83, .66), 'open': (1.04, .78)}[style]
    footing = max(-1.49, min(grade-.18, lo-.14))
    bx(f, x-half, x+half, 0, depth, footing, lo-.012, '#a69e8f', 'concrete')
    if lo-grade > .13:
        bx(f, x-half-.09, x+half+.09, depth, depth+.31, footing,
           min(lo-.06, (grade+lo)/2), '#b6ad9d', 'concrete')

    leaf = opening['leaf']
    # Raised panels and separate glazed lights sit within the existing reveal.
    inset = .23
    if style == 'bracket':
        q(f, a+inset, b-inset, lo+.20, lo+.74, -.099, '#395449', 'wood')
        q(f, a+inset, b-inset, lo+1.42, hi-.12, -.10, '#637776', 'glass')
        q(f, x-.018, x+.018, lo+1.42, hi-.12, -.088, leaf, 'wood')
    elif style == 'portico':
        q(f, a+inset, b-inset, lo+.18, lo+.68, -.098, '#733b31', 'wood')
        q(f, a+inset, b-inset, lo+1.36, hi-.17, -.101, '#586a6c', 'glass')
        q(f, a+inset, b-inset, lo+1.58, lo+1.62, -.088, leaf, 'wood')
    else:
        q(f, a+.18, b-.18, lo+.18, lo+1.37, -.100, leaf, 'wood')
        for dx in (-.16, .16):
            q(f, x+dx-.12, x+dx+.12, lo+.31, lo+1.22, -.092, '#4e525a', 'wood')
        q(f, a+.17, b-.17, lo+1.44, hi-.14, -.101, '#677a7e', 'glass')
        q(f, x-.018, x+.018, lo+1.44, hi-.14, -.087, leaf, 'wood')
        return

    top = hi+.22
    roof = '#6c6863'
    if style == 'portico':
        left, right, run = x-half-.065, x+half+.065, depth+.035
        for p in (x-half+.12, x+half-.12):
            bx(f, p-.066, p+.066, .74, .872, lo+.15, top-.035, trim, 'wood')
            bx(f, p-.095, p+.095, .71, .902, lo-.012, lo+.15, '#b5aa97', 'concrete')
        peak = top+.46
        f.poly([(left,-run,top),(right,-run,top),(x,-run,peak)], 'wood', trim)
        f.poly([(left,-run,top),(x,-run,peak),(x,0,peak),(left,0,top)],
               'roof_asphalt', roof)
        f.poly([(x,-run,peak),(right,-run,top),(right,0,top),(x,0,peak)],
               'roof_asphalt', roof)
        bx(f, left, right, 0, run, top-.10, top, trim, 'wood')
    else:
        left, right, run = x-.96, x+.96, depth+.13
        deck = [(left,-run,top),(right,-run,top),(right,0,top+.27),(left,0,top+.27)]
        underside = [(u,v,z-.09) for u,v,z in deck]
        f.poly(deck, 'roof_asphalt', roof)
        f.poly(underside[::-1], 'wood', trim)
        for i in range(3):
            f.poly([underside[i],underside[i+1],deck[i+1],deck[i]], 'wood', trim)
        for u in (x-.69, x+.69):
            f.tube((u,-.028,hi-.05),(u,-run+.07,top-.10), .037,
                   n=4, slot='wood', color=trim)


def wall_panel(m, p0, p1, line, cuts, grade, entries, colors, lod, eaves, front=None):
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
                              frame=trim, glass=('#bcb9af' if kind == 'garage' else '#363f42'), leaf=(front[1] if front and door else '#53584e'),
                              sill=kind == 'window' and not front, head=None))
        wall(f, length, base, plate, siding, openings, lod, 'clapboard')
        if not lod:
            if eaves:
                for o in openings:
                    if o['door'] or o['z1']-.02 < o['z0']:
                        continue
                    if any(kind == 'garage' and abs((o['x0']+o['x1'])/2-x)<.01
                           for x, _, _, _, kind in entries):
                        continue
                    a, b, lo, hi = (o[k] for k in ('x0','x1','z0','z1'))
                    q(f, a-.085, a+.04, lo-.07, hi+.085, .023, trim, 'wood')
                    q(f, b-.04, b+.085, lo-.07, hi+.085, .023, trim, 'wood')
                    q(f, a+.04, b-.04, hi-.045, hi+.085, .023, trim, 'wood')
                    if front:
                        bx(f, a-.108, b+.108, 0, .071, lo-.061, lo-.008, trim, 'wood')
            for x, width, lo, hi, kind in entries:
                if kind == 'garage' and hi <= plate:
                    a, b = x-width/2+.09, x+width/2-.09
                    q(f, a, b, lo+.07, hi-.07, -.105, '#bdbab0', 'paint')
                    for seam in range(1, 4):
                        z = lo+(hi-lo)*seam/4
                        q(f, a, b, z,z+.015,-.100,'#8f8c82','paint')
        if front and not lod:
            for a, b in ((.015,.115),(length-.115,length-.015)):
                q(f, a, b, grade+.22, plate, .024, trim, 'wood')
            breaks = sorted((o['x0'], o['x1']) for o in openings if o['z0'] < grade+.24)
            cursor = 0
            for a, b in (*breaks, (length,length)):
                q(f, cursor, a, base, grade+.22, .016, '#9b9788', 'concrete')
                cursor = b
        for a, b, plane in runs:
            z0, z1 = (height(plane, line.interpolate(s).coords[0]) for s in (a, b))
            f.poly([(a, 0, plate), (b, 0, plate), (b, 0, z1), (a, 0, z0)],
                   'clapboard', siding)
            if not lod and not eaves:
                f.poly([(a, -.022, z0-.12), (b, -.022, z1-.12),
                        (b, -.022, z1), (a, -.022, z0)], 'paint', trim)
        if not lod:
            for o in openings:
                if o['door']:
                    x, y = o['x0'], o['x1']
                    if front:
                        entry_detail(f, o, grade, trim, front[0])
                    else:
                        bx(f, x-.04, y+.04, -.1, .25, o['z0']-.10, o['z0']-.004,
                           '#9b978c', 'concrete')
                        if eaves and o['z0']-grade > .10:
                            bx(f, x-.12, y+.12, .21, .49, max(-1.49, grade-.08),
                               (grade+o['z0'])/2, '#aaa397', 'concrete')
                    if y+.4 < length and o['z1']+.2 < plate:
                        lamp(f, y+.26, o['z1']-.15)
    face(m, p0, p1, draw)


def house(m, ring, sections, grades, openings, colors, lod, eaves=0, close_returns=False, fronts=None):
    """Draw visible roof planes and exterior walls for one measured footprint."""
    outline = orient_polygons(Polygon(ring))
    faces = list(envelope(outline, sections))
    siding, trim, roof_color = colors
    for region, plane in faces:
        for tri in get_parts(constrained_delaunay_triangles(region)):
            coords = list(orient_polygons(tri).exterior.coords)[:-1]
            slot, color = roof_color(plane) if callable(roof_color) else ('roof_asphalt', roof_color)
            m.poly([(*p, height(plane, p)) for p in coords], slot, color)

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

    boundary = list(outline.exterior.coords)[:-1]
    over = offset(boundary, eaves) if eaves else boundary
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
            wall_panel(m, a, b, line, runs, grades[i], openings.get(i, ()), colors, lod, eaves, (fronts or {}).get(i))
        if not eaves:
            continue
        outer = LineString([over[i], over[(i+1)%len(over)]])
        for lo, hi, plane in runs:
            p, q_ = (line.interpolate(t).coords[0] for t in (lo, hi))
            a, b = (outer.interpolate(t/line.length, normalized=True).coords[0] for t in (lo, hi))
            inner_a, inner_b, out_a, out_b = ((*xy, height(plane, xy)) for xy in (p,q_,a,b))
            slot, color = roof_color(plane) if callable(roof_color) else ('roof_asphalt', roof_color)
            m.poly([inner_a, out_a, out_b, inner_b], slot, color)
            lower = lambda pt: (*pt[:2], pt[2]-.13)
            m.poly([lower(out_a), lower(out_b), out_b, out_a], 'wood', trim)
            m.poly([lower(inner_b), lower(out_b), lower(out_a), lower(inner_a)], 'wood', trim)
            if close_returns:
                m.poly([lower(inner_a), lower(out_a), out_a, inner_a], 'wood', trim)
                m.poly([lower(out_b), lower(inner_b), inner_b, out_b], 'wood', trim)
