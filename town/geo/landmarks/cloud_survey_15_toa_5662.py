"""Rail-side shed complex in Cushman.

MEASURED: Three connected gables, ridge fits from laser returns; wall bases
follow the supplied ground profile. Aerial roof colors sampled from MassGIS.
FOUND: MassGIS 2025 aerial shows the long two-tone roof, ridge vents and
two offset cross wings, with yard access from the east and southeast.
INFERRED: Muted vertical cladding and compact foundations.
MADE UP: Wall opening positions, sliding-door hardware, vents below the
roof and yard-side service fittings. No elevation photograph was matched.
"""
import math
import os
import sys

from shapely.geometry import LineString, Polygon
from shapely.ops import split
from shapely.geometry.polygon import orient

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bx, face, q, wall

NAME = "cloud_survey_15_toa_5662"
IDS = ["toa-5662"]
CLADDING = "#78675a"
TRIM = "#61574a"
PLINTH = "#81786a"
METAL = "#514c43"


def span(mesh, ring, edges, axis, fit, colors, openings, lod, ground):
    """Draw a two-plane gable cut to the measured plan and its exterior walls."""
    a, b = (ring[i] for i in axis)
    length = math.dist(a, b)
    vx, vy = ((b[i] - a[i]) / length for i in range(2))
    ridge, top, fall, pitch_out, pitch_in = fit

    def components(p):
        x, y = p[0] - a[0], p[1] - a[1]
        return x * vx + y * vy, y * vx - x * vy - ridge

    def height(p):
        t, w = components(p)
        return top + fall * t + min(pitch_out * w, -pitch_in * w)

    rx, ry = a[0] - ridge * vy, a[1] + ridge * vx
    seam = LineString([(rx - 150 * vx, ry - 150 * vy),
                       (rx + 150 * vx, ry + 150 * vy)])
    plan = Polygon([ring[i] for i in edges])
    for roof in split(plan, seam).geoms:
        cp = roof.representative_point()
        color = colors[components((cp.x, cp.y))[1] >= 0]
        path = list(orient(roof, sign=1).exterior.coords)[:-1]
        mesh.poly([(x, y, height((x, y))) for x, y in path], "roof_seam", color)
        mesh.poly([(x, y, -1.35) for x, y in reversed(path)], "concrete", PLINTH)

    for i, j in zip(edges, edges[1:] + edges[:1]):
        p0, p1 = ring[i], ring[j]
        length = math.dist(p0, p1)
        external = j == (i + 1) % len(ring)
        w0, w1 = components(p0)[1], components(p1)[1]
        ridge_pos = -w0 / (w1 - w0) if w0 * w1 < 0 else None
        h0, h1 = height(p0), height(p1)
        eave = min(h0, h1) - 0.025
        levels = [(0, h0), (length, h1)]
        if ridge_pos is not None:
            peak = tuple(p0[k] + ridge_pos * (p1[k] - p0[k]) for k in range(2))
            levels.insert(1, (ridge_pos * length, height(peak)))

        if not external:
            continue

        def elevation(f, length):
            sill = ground.get(i, 0.0)
            ops = []
            if external:
                for fraction, width, tall, glazed in openings.get(i, ()):
                    center = fraction * length
                    bottom = sill + (1.28 if glazed else 0.07)
                    ops.append(W(center, width, bottom, bottom + tall, depth=.14,
                                 bars=(1, 0), frame=TRIM, sill=glazed, head=None,
                                 glass="#43494a" if glazed else "#534438"))
            q(f, 0, length, -1.35, sill, 0, PLINTH, "concrete")
            wall(f, length, sill, eave, CLADDING, ops, lod, "board_batten")
            outline = [(0, 0, eave), (length, 0, eave)]
            outline.extend((x, 0, z) for x, z in reversed(levels))
            f.poly(outline, "board_batten", CLADDING)
            if lod or not external:
                return
            for (x0, z0), (x1, z1) in zip(levels, levels[1:]):
                f.poly([(x0, -.055, z0 - .15), (x1, -.055, z1 - .15),
                        (x1, -.055, z1), (x0, -.055, z0)], "wood", TRIM)
            for o in ops:
                if o["sill"]:
                    continue
                x0, x1 = o["x0"], o["x1"]
                z0, z1 = o["z0"], o["z1"]
                for x in (x0 + .07, x1 - .11):
                    bx(f, x, x + .045, -.128, -.074, z0, z1 - .10, TRIM, "wood", "")
                bx(f, x0, x1, -.123, -.069, z1 - .09, z1, TRIM, "wood", "")
                bx(f, x1 - .26, x1 - .21, -.07, -.018, z0 + .91,
                   z0 + 1.06, METAL, "metal", "")
                bx(f, x0 - .12, x1 + .12, -.04, .11, z0 - .13, z0,
                   PLINTH, "concrete", "d")

        face(mesh, p0, p1, elevation)

    return height, (rx, ry), (vx, vy), components


def join(mesh, a, b, left, right):
    """Close only the exposed step between adjacent roof planes."""
    def point(t):
        return tuple(x + t * (y - x) for x, y in zip(a, b))

    def difference(t):
        p = point(t)
        return left[0](p) - right[0](p)

    cuts = [0.0, 1.0]
    for section in (left, right):
        w0, w1 = section[3](a)[1], section[3](b)[1]
        if w0 * w1 < 0:
            cuts.append(-w0 / (w1 - w0))
    cuts.sort()
    for t0, t1 in zip(cuts[:], cuts[1:]):
        d0, d1 = difference(t0), difference(t1)
        if d0 * d1 < 0:
            cuts.append(t0 + (t1 - t0) * d0 / (d0 - d1))
    cuts.sort()
    for t0, t1 in zip(cuts, cuts[1:]):
        p0, p1 = point(t0), point(t1)
        face_points = [(*p0, right[0](p0)), (*p1, right[0](p1)),
                       (*p1, left[0](p1)), (*p0, left[0](p0))]
        # This order points toward the lower section for either sign.
        if abs(difference(t0)) < .0001:
            face_points.pop()
        if abs(difference(t1)) < .0001:
            face_points.pop(2)
        if len(face_points) >= 3:
            mesh.poly(face_points, "board_batten", CLADDING)


def build(record, lod, mesh, pieces):
    ring = record["ring"]
    ground = {0: -.8, 1: -.98, 2: -.88, 3: -.83, 4: -.76, 5: -.51,
              6: -.41, 7: -.42, 8: .04, 9: .06, 10: .03, 11: -.49}
    long_span = span(
        mesh, ring, [0, 8, 9, 10, 11], (10, 11),
        (5.65, 7.94, -.0065, .51, .52), ("#b6a38c", "#a9b197"),
        {8: ((.16, 2.75, 2.65, False), (.4, .9, .77, True),
             (.59, .9, .77, True), (.79, 1.02, 2.1, False)),
         9: ((.5, 2.5, 2.64, False),),
         10: ((.21, .82, .67, True), (.48, .82, .67, True),
              (.72, .82, .67, True)), 11: ((.54, 2.76, 2.68, False),)},
        lod, ground,
    )
    roof, origin, direction, _ = long_span
    if not lod:
        for distance in (5.6, 13.2, 20.7, 28.4, 35.8, 43.4, 51.0):
            x, y = (origin[j] + distance * direction[j] for j in range(2))
            z = roof((x, y))
            mesh.tube((x, y, z - .16), (x, y, z + .29), .10, n=8,
                      slot="metal", color=METAL)
            mesh.tube((x, y, z + .29), (x, y, z + .34), .17, n=8,
                      slot="metal", color=METAL)
    middle = span(mesh, ring, [0, 1, 2, 6, 7, 8], (1, 2),
         (2.98, 5.02, -.009, .26, .29), ("#b9a08e", "#ae9380"),
         {1: ((.21, .91, 2.1, False), (.50, 2.3, 2.27, False),
              (.77, .67, .64, True)), 7: ((.27, 2.3, 2.28, False),
              (.72, .9, 2.1, False))}, lod, ground)
    end = span(mesh, ring, [2, 3, 4, 5, 6], (3, 4),
         (3.97, 5.26, .005, .44, .44), ("#bdab98", "#ab987e"),
         {3: ((.24, 1.15, .81, True), (.67, 2.2, 2.21, False)),
          4: ((.53, 2.7, 2.52, False),), 5: ((.67, 1.04, 2.1, False),)},
         lod, ground)
    join(mesh, ring[0], ring[8], long_span, middle)
    join(mesh, ring[2], ring[6], middle, end)
