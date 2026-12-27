"""Measured stepped residential rows on the Pomeroy Village courtyard."""
from math import hypot

from shapely import constrained_delaunay_triangles, set_precision
from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient

from cloud_common import parts, side
from cloud_downtown_route9_common import Body, cells as roof_cells, profile, upwall
from old_campus_common import W, bx, face, turned, uv

TRIM = "#dfdcd2"
CLADDING = "#d8d6ca"
BASE = "#9d998c"
SASH = "#43535a"
METAL = "#76756e"


def row(angle, runs, entry_side, roof_colors, shed=None):
    """Runs give the two end cuts, ridge setback, and ridge height of each home."""
    def draw(m, b, lod, pieces):
        outline = uv(b["ring"], angle)
        footprint = set_precision(Polygon(outline), .001)
        grouped = []
        for i, (left, right, ridge_y, ridge_z) in enumerate(runs):
            plan = box(left, -40, right, 40)
            body = Body(footprint.intersection(plan),
                        [(0, .50, ridge_z-.50*ridge_y),
                         (0, -.50, ridge_z+.50*ridge_y)],
                        color=roof_colors[i % len(roof_colors)], trim=TRIM, thick=0)
            grouped.append((f"home {i}", plan, 0, dict(bodies=[body])))
        if shed:
            bounds, plane = shed
            plan = box(*bounds)
            body = Body(plan.intersection(footprint), [plane], color=roof_colors[-1],
                        trim=TRIM, thick=0)
            grouped.insert(0, ("shed", plan, 0, dict(bodies=[body])))
        cells = []
        remaining = footprint
        for name, plan, _, spec in grouped:
            section = remaining.intersection(plan)
            remaining = remaining.difference(plan)
            cells.extend(dict(name=name, poly=orient(poly), o=spec) for poly in parts(section))

        def look(zone, adjacent, length, compass, a, c):
            if adjacent:
                return dict(color=CLADDING, slot="clapboard")
            ops = []
            annex = zone["name"] == "shed"
            outside_long = compass in "NS"
            door_x = length*.27
            if length > 3.75 and outside_long:
                street = compass == entry_side
                ops.append(W(door_x, .94 if street else 1.65, .08, 2.18,
                             door=True, depth=.12, leaf="#65675d", frame=TRIM,
                             case=TRIM, glass=SASH))
                ops.append(W(length*.70, 1.32, 1.00, 2.28, bars=(1, 1), depth=.12,
                             frame=TRIM, case=TRIM, glass=SASH))
                if not annex:
                    for k in (.30, .72):
                        ops.append(W(length*k, 1.06, 3.44, 4.72, bars=(0, 1),
                                     frame=TRIM, case=TRIM, depth=.12, glass=SASH))
            elif length > 2.6 and not annex:
                ops.extend(W(length*.54, 1.02, z, z+1.27, frame=TRIM, bars=(0, 1),
                             case=TRIM, depth=.12, glass=SASH) for z in (1.17, 3.55))

            def detail(f, length, openings):
                if lod:
                    return
                for op in openings:
                    if op.get("door"):
                        x0, x1 = op["x0"], op["x1"]
                        bx(f, x0-.12, x1+.12, 0, .48, -.16, .08, BASE, "concrete", "")
                        if compass == entry_side and x1+.2 < length:
                            bx(f, x1+.095, x1+.22, 0, .11, 1.89, 2.10,
                               "#585951", "metal", "")
                if outside_long and length > 4.0 and not annex:
                    x = length-.17
                    bx(f, x-.035, x+.035, .022, .097, .25,
                       min(z for pair in f.top for _, z in pair)-.18, METAL, "metal", "")

            return dict(slot="clapboard", color=CLADDING, ops=ops, extra=detail,
                        base=(.32, "concrete", BASE))

        mesh_row(m, cells, lod=lod, look=look)

    draw.angle = angle
    return turned(draw)


def mesh_row(m, zones, lod, look):
    """Draw exactly one outward wall beside each different roof height."""
    for zone in zones:
        template = zone["o"]["bodies"][0]
        zone["body"] = Body(zone["poly"], template.planes, color=template.color, thick=0)
    for body, plane, region in roof_cells([zone["body"] for zone in zones]):
        u, v, z = plane
        for triangle in constrained_delaunay_triangles(region.simplify(.002)).geoms:
            if triangle.area > 1e-5:
                xy = list(orient(triangle).exterior.coords)[:-1]
                m.poly([(x, y, u*x+v*y+z) for x, y in xy], "roof_asphalt", body.color)
    vertices = [p for zone in zones for p in zone["poly"].exterior.coords]
    for zone in zones:
        ring = list(zone["poly"].exterior.coords)
        own = zone["body"]
        for a, b in zip(ring, ring[1:]):
            length = hypot(b[0]-a[0], b[1]-a[1])
            if length < .012:
                continue
            dx, dy = (b[0]-a[0])/length, (b[1]-a[1])/length
            offsets = {0., length}
            for x, y in vertices:
                u, v = x-a[0], y-a[1]
                t = u*dx+v*dy
                if .012 < t < length-.012 and abs(u*dy-v*dx) < .002:
                    offsets.add(t)
            runs = []
            cuts = sorted(offsets)
            for l, r in zip(cuts, cuts[1:]):
                if r-l < .005:
                    continue
                t = (l+r)/2
                sample = Point(a[0]+t*dx+dy*.004, a[1]+t*dy-dx*.004)
                neighbor = next((z for z in zones if z is not zone and z["poly"].covers(sample)), None)
                if runs and runs[-1][2] is neighbor:
                    runs[-1] = (runs[-1][0], r, neighbor)
                else:
                    runs.append((l, r, neighbor))
            for l, r, neighbor in runs:
                start, end = ((a[0]+s*dx, a[1]+s*dy) for s in (l, r))
                upper = profile([own], start, end)
                lower = (profile([neighbor["body"]], start, end) if neighbor
                         else [[(0, -.40), (r-l, -.40)]])
                if neighbor and all(
                    own.z(*p) <= neighbor["body"].z(*p)+.01
                    for p in (start, end, tuple((x+y)/2 for x, y in zip(start, end)))
                ):
                    continue
                opts = look(zone, neighbor, r-l, side(start, end), start, end)

                def draw_wall(f, length):
                    f.top = upper
                    openings = upwall(f, lower, upper, opts["color"],
                                      opts.get("ops", []), lod, opts["slot"],
                                      opts.get("base"))
                    if opts.get("extra"):
                        opts["extra"](f, length, openings)

                face(m, start, end, draw_wall)
