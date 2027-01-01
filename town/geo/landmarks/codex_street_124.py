"""Exterior draft for toa-376. Load with town/geo/lib/landmark.py.

Measured: footprint, roof-part spans, axes, pitches and ridge heights.
Observed: gray roof, north projection toward drive, partial west tree cover.
Inferred: centered ridges, intersecting valley and north entrance.
Invented: facade finishes, door designs, window counts, gutters and spacing.
LOOKS UNPROVEN.
"""

from functools import lru_cache
from math import atan2, hypot, radians, tan
from pathlib import Path

import numpy as np
from shapely.geometry import LineString, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split

from kit import G, module
from mesh import Mesh, ears


NAME = "codex_long_cross_gable_376"
IDS = ["toa-376"]

ROOF = "#686968"
FASCIA = "#b6b3a9"
SIDING = "#aaa79a"
BASE = "#88857d"


@lru_cache(maxsize=None)
def fitting(name, lod):
    source = module(str(Path(G) / "kit" / (name + ".py")))
    part = Mesh(name)
    (source.lod0 if lod == 0 else source.lod1)(part)
    return part


def build(b, lod, m, pieces):
    if b["id"] not in IDS or b.get("protected"):
        raise ValueError("Unexpected or protected record")
    main, wing = sorted(b["roof"]["parts"], key=lambda p: -p["area"])
    ax, ay = main["axis"]
    length = hypot(ax, ay)
    ax, ay = ax / length, ay / length

    def uv(xy):
        x, y = xy
        return ax * x + ay * y, -ay * x + ax * y

    def xyz(u, v, z):
        return ax * u - ay * v, ay * u + ax * v, z

    def midspan(part, component):
        values = [uv(p)[component] for p in part["ring"]]
        return (min(values) + max(values)) / 2

    ridge_v = midspan(main, 1)
    wing_u = midspan(wing, 0)
    main_top = main["ridge"]
    wing_top = wing["ridge"]
    main_slope = tan(radians(main["pitch"]))
    wing_slope = tan(radians(wing["pitch"]))
    ring = [uv(p) for p in b["ring"]]
    outline = Polygon(ring)

    def height(u, v):
        long_roof = main_top - main_slope * abs(v - ridge_v)
        if v <= ridge_v:
            return long_roof
        cross_roof = wing_top - wing_slope * abs(u - wing_u)
        return max(long_roof, cross_roof)

    # Split at both ridges and the two valley lines. Using the same cuts
    # on the perimeter gives each gable wall the exact roof profile above it.
    valley_v = ridge_v + (main_top - wing_top) / main_slope
    valley_grade = wing_slope / main_slope
    creases = [
        (0.0, 1.0, -ridge_v),
        (1.0, 0.0, -wing_u),
        (-valley_grade, 1.0, valley_grade * wing_u - valley_v),
        (valley_grade, 1.0, -valley_grade * wing_u - valley_v),
    ]

    regions = [outline]
    reach = 4 * outline.length
    for a, c, d in creases:
        norm = hypot(a, c)
        u0, v0 = -a * d / norm**2, -c * d / norm**2
        du, dv = c * reach / norm, -a * reach / norm
        cutter = LineString([(u0 - du, v0 - dv), (u0 + du, v0 + dv)])
        regions = [
            child
            for region in regions
            for child in split(region, cutter).geoms
            if child.area > 1e-8
        ]

    for region in regions:
        boundary = list(orient(region, sign=1).exterior.coords)[:-1]
        points = np.array([xyz(u, v, height(u, v)) for u, v in boundary])
        for tri in ears(points, np.array([0.0, 0.0, 1.0])):
            m.poly(points[list(tri)], "roof_asphalt", ROOF)

    for start, end in zip(ring, ring[1:] + ring[:1]):
        u, v = start
        du, dv = end[0] - u, end[1] - v
        cuts = {0.0, 1.0}
        for a, c, d in creases:
            delta = a * du + c * dv
            if abs(delta) > 1e-10:
                t = -(a * u + c * v + d) / delta
                if 1e-8 < t < 1 - 1e-8:
                    cuts.add(round(t, 10))

        cuts = sorted(cuts)
        for t0, t1 in zip(cuts, cuts[1:]):
            p = (u + t0 * du, v + t0 * dv)
            q = (u + t1 * du, v + t1 * dv)
            hp, hq = height(*p), height(*q)

            def band(low_p, low_q, high_p, high_q, slot, color):
                m.poly(
                    [
                        xyz(*p, low_p), xyz(*q, low_q),
                        xyz(*q, high_q), xyz(*p, high_p),
                    ],
                    slot, color,
                )

            band(-1.2, -1.2, 0.16, 0.16, "concrete", BASE)
            band(0.16, 0.16, hp - 0.13, hq - 0.13, "clapboard", SIDING)
            band(hp - 0.13, hq - 0.13, hp, hq, "paint", FASCIA)

    # The source ring is counterclockwise. Each kit piece faces local -Y,
    # so alignment with the directed wall edge places its face outdoors.
    def place(edge, fraction, name, sill=0.04, sx=1.0, sz=1.0):
        wall = b["ring"]
        x0, y0 = wall[edge]
        x1, y1 = wall[(edge + 1) % len(wall)]
        dx, dy = x1 - x0, y1 - y0
        anchor = (x0 + fraction * dx, y0 + fraction * dy, sill)
        m.add(fitting(name, lod), at=anchor, yaw=atan2(dy, dx),
              scale=(sx, 1.0, sz))

    # North projection, flanking north walls, east end, south wall, west end.
    place(4, 0.50, "entry_glass", sx=0.88, sz=0.96)
    for edge in (2, 6):
        for fraction in (0.30, 0.72):
            place(edge, fraction, "win_slider", sill=1.02)
    place(1, 0.40, "win_slider", sill=1.08)
    place(1, 0.73, "win_slider", sill=1.08)
    for fraction in (0.15, 0.35, 0.56, 0.78):
        place(10, fraction, "win_slider", sill=0.98, sx=1.15)
    place(7, 0.32, "service_door")
    place(7, 0.72, "win_slider", sill=1.24, sx=0.80)


    if lod == 0:
        # Follow the long low eave and the two short runs flanking
        # the entrance. The sloped rake boards remain free of gutters.
        for edge in (2, 6, 10):
            a = ring[edge]
            b1 = ring[(edge + 1) % len(ring)]
            run = hypot(b1[0] - a[0], b1[1] - a[1])
            dx, dy = (b1[0] - a[0]) / run, (b1[1] - a[1]) / run

            def edge_point(t, drop):
                u = a[0] + dx * t
                v = a[1] + dy * t
                return xyz(u + 0.068 * dy, v - 0.068 * dx, height(u, v) - drop)

            m.tube(edge_point(0.12, 0.09), edge_point(run-0.12, 0.09),
                   0.072, n=8, slot="metal", color=FASCIA)
            primary_end = 0.27 if edge == 2 else run - 0.27
            top = edge_point(primary_end, 0.12)
            foot = (*top[:2], 0.10)
            m.tube(foot, top, 0.054, n=8, slot="metal", color=FASCIA)
