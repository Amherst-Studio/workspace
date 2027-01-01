"""Amherst residential exterior, toa-9505.

MEASURED
    Public building ring, northern stair polygon, three stories.
    Four roof fits and one chimney from records/roofs.json.
FOUND
    Attached MassGIS 2023 aerial and USGS 2015 comparison.
INFERRED
    Continuous longitudinal ridge alignment, eastern slope extension,
    north entrance and lower residential wing.
MADE UP
    Clapboard, roofing finish, sash arrangement, doors, trim,
    rainwater goods, chimney finish and entrance construction.
    LOOKS UNPROVEN. No ground-level photograph verified.
"""

import math
from mesh import Mesh

NAME = "codex_toa_9505"
IDS = ["toa-9505"]

ANGLE = math.atan2(-0.0458, 0.9989)
C = math.cos(ANGLE)
S = math.sin(ANGLE)

WALL = "#c3c0b1"
WALL2 = "#b8b7aa"
TRIM = "#ddd9cb"
BASE = "#85847d"
GLASS = "#394953"
DOOR = "#465952"
ROOF = "#898a82"
WING_ROOF = "#93938b"
METAL = "#858781"
IRON = "#424845"
BRICK = "#885c4b"


def local(x, y):
    return C * x + S * y, -S * x + C * y


def world(u, v):
    return C * u - S * v, S * u + C * v


def build(b, lod, m, pieces):
    if b["id"] != IDS[0] or b.get("protected"):
        raise ValueError("Unexpected or protected record")

    q = Mesh(NAME)
    near = lod == 0
    ring = [local(x, y) for x, y in b["ring"]]

    # Ring-derived limits in an orthonormal roof frame.
    west = (ring[10][0] + ring[11][0]) / 2
    north_west = (ring[8][0] + ring[9][0]) / 2
    east = (ring[6][0] + ring[7][0]) / 2
    south_east = (ring[0][0] + ring[1][0]) / 2
    wing_east = (ring[4][0] + ring[5][0]) / 2
    shed_east = (ring[2][0] + ring[3][0]) / 2

    south = (ring[0][1] + ring[11][1]) / 2
    north = (ring[7][1] + ring[8][1]) / 2
    notch = (ring[9][1] + ring[10][1]) / 2
    wing_north = (ring[5][1] + ring[6][1]) / 2
    wing_south = (ring[3][1] + ring[4][1]) / 2
    shed_south = (ring[1][1] + ring[2][1]) / 2

    split = -3.14
    ridge_u = (west + east) / 2
    wing_ridge = (wing_south + wing_north) / 2

    def box(x0, x1, y0, y1, z0, z1, slot, colour, skip=""):
        if min(abs(x1-x0), abs(y1-y0), abs(z1-z0)) > 0.0001:
            q.box(x0, x1, y0, y1, z0, z1, slot, colour,
                  skip=skip)

    def face(points, slot, colour):
        q.poly(points, slot, colour)

    def main_height(u, northern):
        eave, peak = (10.52, 12.84) if northern else (9.99, 12.25)
        return peak - abs(u-ridge_u) * (
            (peak-eave) / (east-ridge_u)
        )

    def wing_height(v):
        return 7.46 - abs(v-wing_ridge) * (
            0.56 / (wing_north-wing_ridge)
        )

    def shed_height(v):
        return 3.85 + 1.15 * (
            (v-shed_south) / (wing_south-shed_south)
        )

    def add_piece(name, u, v, z, yaw, sx=1.0, sz=1.0):
        if near:
            x, y = world(u, v)
            pieces.append((name, x, y, z, ANGLE+yaw, sx, sz))

    # A wall runs from a to b with the exterior on its right.
    # Work in the wall's own frame, then rotate into the roof frame.
    def wall(a, end, top, windows=(), doors=(), colour=WALL):
        dx = end[0] - a[0]
        dy = end[1] - a[1]
        length = math.hypot(dx, dy)
        yaw = math.atan2(dy, dx)
        tx, ty = dx/length, dy/length
        f = Mesh("facade")

        def panel(x0, x1, z0, z1, depth=0.0,
                  slot="clapboard", col=colour):
            if x1-x0 < 0.001 or z1-z0 < 0.001:
                return
            f.poly([(x0, depth, z0), (x1, depth, z0),
                    (x1, depth, z1), (x0, depth, z1)],
                   slot, col)

        def trim_box(x0, x1, y0, y1, z0, z1, col=TRIM,
                     slot="paint"):
            f.box(x0, x1, y0, y1, z0, z1, slot, col,
                  skip="b")

        openings = []
        for x, z, width, height in windows:
            openings.append((x-width/2, x+width/2,
                             z, z+height, False))
        for x, z, width in doors:
            openings.append((x-width/2, x+width/2,
                             z, z+2.10, True))

        openings = [
            op for op in openings
            if op[0] > 0.10 and op[1] < length-0.10
            and op[3] < top-0.10
        ]

        panel(0, length, -1.20, 0.25, slot="stone", col=BASE)

        if near:
            # Cut real rectangular openings in the siding.
            levels = sorted(set(
                [0.25, top] +
                [z for op in openings for z in op[2:4]]
            ))
            for z0, z1 in zip(levels, levels[1:]):
                mid = (z0+z1)/2
                gaps = sorted(
                    (l, r) for l, r, low, high, _ in openings
                    if low < mid < high
                )
                cursor = 0.0
                for l, r in gaps:
                    panel(cursor, l, z0, z1)
                    cursor = max(cursor, r)
                panel(cursor, length, z0, z1)
        else:
            panel(0, length, 0.25, top)

        for l, r, low, high, is_door in openings:
            mid = (l+r)/2
            if not near:
                panel(l, r, low, high, -0.025,
                      "paint" if is_door else "glass",
                      DOOR if is_door else GLASS)
                continue

            # Side, soffit and bottom reveals.
            d = 0.12 if is_door else 0.105
            f.poly([(l, 0, low), (l, d, low),
                    (l, d, high), (l, 0, high)], "paint", TRIM)
            f.poly([(r, d, low), (r, 0, low),
                    (r, 0, high), (r, d, high)], "paint", TRIM)
            f.poly([(l, 0, high), (l, d, high),
                    (r, d, high), (r, 0, high)], "paint", TRIM)
            f.poly([(l, d, low), (l, 0, low),
                    (r, 0, low), (r, d, low)], "paint", TRIM)

            casing = 0.105 if is_door else 0.075
            for x0, x1 in ((l-casing, l), (r, r+casing)):
                trim_box(x0, x1, -0.055, 0.008,
                         low-0.025, high+0.035)
            trim_box(l-casing-0.025, r+casing+0.025,
                     -0.075, 0.008, high+0.035, high+0.15)

            if is_door:
                panel(l, r, low, high, d, "paint", DOOR)
                trim_box(l-0.06, r+0.06, -0.17, d,
                         low-0.075, low-0.012, BASE, "stone")

                for z0, z1 in ((0.16, 0.77), (0.91, 1.48)):
                    for x0, x1 in ((l+0.10, mid-0.045),
                                   (mid+0.045, r-0.10)):
                        trim_box(x0, x1, d-0.035, d-0.008,
                                 low+z0, low+z1,
                                 "#53665d")

                panel(l+0.12, r-0.12, low+1.60, high-0.11,
                      d-0.015, "glass", GLASS)
                trim_box(mid-0.018, mid+0.018,
                         d-0.047, d-0.020,
                         low+1.60, high-0.11)

                trim_box(r-0.135, r-0.080, d-0.095, d-0.035,
                         low+0.91, low+1.04,
                         "#a18a60", "metal")

                # Kit lantern beside the doorway.
                lx = mid + 0.82
                if lx < length-0.14:
                    add_piece("sconce",
                              a[0]+tx*lx+ty*0.012,
                              a[1]+ty*lx-tx*0.012,
                              low+1.76, yaw)
            else:
                panel(l, r, low, high, d, "glass", GLASS)
                trim_box(l-0.11, r+0.11, -0.125, 0.015,
                         low-0.065, low+0.012)
                for x0, x1 in ((l, l+0.045), (r-0.045, r)):
                    trim_box(x0, x1, 0.025, d-0.012,
                             low, high)
                for z in (low+0.035, (low+high)/2, high-0.035):
                    trim_box(l+0.045, r-0.045, 0.024, d-0.016,
                             z-0.026, z+0.026)
                for x in (l+(r-l)/3, l+2*(r-l)/3):
                    trim_box(x-0.010, x+0.010, 0.058, d-0.019,
                             low+0.065, high-0.065)
                for z in (low+(high-low)*0.25,
                          low+(high-low)*0.75):
                    trim_box(l+0.045, r-0.045, 0.053, 0.078,
                             z-0.010, z+0.010)

        if near:
            for x0, x1 in ((0.055, 0.160), (length-0.160, length-0.055)):
                trim_box(x0, x1, -0.042, 0.005, 0.26, top-0.13)
            trim_box(0.065, length-0.065, -0.060, 0.005,
                     top-0.13, top-0.025)

        q.add(f, at=(a[0], a[1], 0), yaw=yaw)

    def rows(xs, floors=3, width=0.92, height=1.48):
        sills = (0.96, 4.12, 7.28)
        return [(x, z, width, height)
                for z in sills[:floors] for x in xs]

    def end_gable(y, left, right, northern, outward):
        # Vertical closure from common eave datum to the roof.
        datum = min(main_height(left, northern),
                    main_height(right, northern))
        xs = sorted(set([left, right] +
                        ([ridge_u] if left < ridge_u < right else [])))
        for x0, x1 in zip(xs, xs[1:]):
            z0 = main_height(x0, northern)
            z1 = main_height(x1, northern)
            pts = [(x0, y, datum), (x1, y, datum)]
            if z1 > datum+0.001:
                pts.append((x1, y, z1))
            if z0 > datum+0.001:
                pts.append((x0, y, z0))
            if len(pts) >= 3:
                face(pts if outward < 0 else pts[::-1],
                     "clapboard", WALL)
        return datum

    # Principal north elevation, including recorded stair position.
    stairs = [local(x, y) for x, y in b["stairs"][0]]
    entry_u = sum(p[0] for p in stairs)/len(stairs)
    north_door = east-entry_u
    north_base = end_gable(north, north_west, east, True, 1)

    north_windows = rows([1.77, 4.24, 6.76])
    north_windows = [
        op for op in north_windows
        if not (op[1] < 2 and abs(op[0]-north_door) < 1.20)
    ]
    wall((east, north), (north_west, north), north_base,
         north_windows, [(north_door, 0.42, 1.03)])

    # North-west footprint step.
    notch_top = main_height(north_west, True)
    wall((north_west, north), (north_west, notch), notch_top,
         rows([1.17], 2, 0.74, 1.30))
    wall((north_west, notch), (west, notch), 10.52)
    face([(west, notch, 10.52),
          (north_west, notch, notch_top),
          (north_west, notch, 10.52)],
         "clapboard", WALL)

    # West elevation, split only where the roof level changes.
    wall((west, notch), (west, split), 10.52,
         rows([1.40, 4.22, 7.10, 10.01]))
    wall((west, split), (west, south), 9.99,
         rows([1.53, 4.96]), colour=WALL2)

    south_base = end_gable(south, west, south_east, False, -1)
    wall((west, south), (south_east, south), south_base,
         rows([1.34, 3.83, 6.30, 8.82]), colour=WALL2)

    # East principal wall above and beyond the lower structures.
    wall((east, wing_north), (east, north), 10.52,
         rows([1.46, 4.68]))
    wall((east, split), (east, wing_north), 10.52,
         [(x, 7.68, 0.83, 1.38) for x in (1.48, 4.05, 6.41)])

    south_side_top = main_height(south_east, False)
    wall((south_east, south), (south_east, shed_south),
         south_side_top, rows([1.12, 3.09], 3, 0.77, 1.33),
         colour=WALL2)

    # The widened southern block returns above the shed and wing.
    wall((south_east, shed_south), (south_east, split),
         south_side_top,
         [(1.24, 7.10, 0.77, 1.30)], colour=WALL2)

    wall((south_east, split), (east, split),
         south_side_top, colour=WALL2)
    face([(south_east, split, south_side_top),
          (east, split, 9.99),
          (east, split, south_side_top)],
         "clapboard", WALL2)

    # Vertical step between fitted longitudinal roof sections.
    for x0, x1 in ((west, ridge_u), (ridge_u, east)):
        face([(x0, split, main_height(x0, False)),
              (x1, split, main_height(x1, False)),
              (x1, split, main_height(x1, True)),
              (x0, split, main_height(x0, True))],
             "clapboard", WALL)

    # East wing and its shallow cross-gable.
    wall((wing_east, wing_north), (east, wing_north),
         6.90, rows([1.36, 3.72, 6.06], 2, 0.88, 1.37),
         colour=WALL2)
    wing_windows = rows([1.42, 4.09, 6.76], 2, 0.89, 1.38)
    wing_windows = [
        op for op in wing_windows
        if not (op[1] < 2 and abs(op[0]-4.09) < 0.6)
    ]
    wall((wing_east, wing_south), (wing_east, wing_north),
         6.90, wing_windows, [(4.09, 0.30, 0.95)], WALL2)
    face([(wing_east, wing_south, 6.90),
          (wing_east, wing_north, 6.90),
          (wing_east, wing_ridge, 7.46)],
         "clapboard", WALL2)

    wall((shed_east, wing_south), (wing_east, wing_south),
         6.90, rows([1.26], 2, 0.81, 1.32), colour=WALL2)
    wall((south_east, wing_south), (shed_east, wing_south),
         6.90, [(1.88, 5.25, 0.87, 1.13)], colour=WALL2)

    # Small southern shed, restricted to the exterior footprint.
    wall((south_east, shed_south), (shed_east, shed_south),
         3.85, [(0.98, 1.06, 0.86, 1.30),
                (2.88, 1.06, 0.86, 1.30)], colour=WALL2)
    wall((shed_east, shed_south), (shed_east, wing_south),
         3.85, [(0.99, 1.20, 0.69, 1.07)], colour=WALL2)
    face([(shed_east, shed_south, 3.85),
          (shed_east, wing_south, 3.85),
          (shed_east, wing_south, 5.00)],
         "clapboard", WALL2)

    # Roof planes. Each slope is a continuous thin slab with
    # its actual pitch, fascia and underside.
    def roof_plane(points, colour, thickness=0.115):
        under = [(x, y, z-thickness) for x, y, z in points]
        face(points, "roof_asphalt", colour)
        face(under[::-1], "paint", TRIM)
        for i in range(len(points)):
            j = (i+1) % len(points)
            face([under[i], under[j], points[j], points[i]],
                 "paint", TRIM)

    def main_roof(x0, x1, y0, y1, northern):
        for l, r in ((x0, ridge_u), (ridge_u, x1)):
            roof_plane([
                (l, y0, main_height(l, northern)),
                (r, y0, main_height(r, northern)),
                (r, y1, main_height(r, northern)),
                (l, y1, main_height(l, northern)),
            ], ROOF)

    main_roof(west-0.19, south_east+0.17,
              south-0.19, split, False)
    main_roof(west-0.19, east+0.19,
              split-0.09, notch+0.13, True)
    main_roof(north_west-0.18, east+0.19,
              notch+0.13, north+0.19, True)

    for v0, v1 in ((wing_south-0.16, wing_ridge),
                   (wing_ridge, wing_north+0.17)):
        roof_plane([
            (east-0.04, v0, wing_height(v0)),
            (wing_east+0.18, v0, wing_height(v0)),
            (wing_east+0.18, v1, wing_height(v1)),
            (east-0.04, v1, wing_height(v1)),
        ], WING_ROOF)

    roof_plane([
        (south_east-0.04, shed_south-0.14,
         shed_height(shed_south-0.14)),
        (shed_east+0.14, shed_south-0.14,
         shed_height(shed_south-0.14)),
        (shed_east+0.14, wing_south+0.02,
         shed_height(wing_south+0.02)),
        (south_east-0.04, wing_south+0.02,
         shed_height(wing_south+0.02)),
    ], WING_ROOF)

    # Recorded chimney centre and top in the unrotated local frame.
    cu, cv = local(-2.97, 2.83)
    box(cu-0.36, cu+0.36, cv-0.31, cv+0.31,
        11.87, 13.39, "brick", BRICK)
    box(cu-0.415, cu+0.415, cv-0.365, cv+0.365,
        13.39, 13.53, "stone", "#99948b")

    # Northern entry stairs follow the measured stair polygon.
    stair_l = min(p[0] for p in stairs)
    stair_r = max(p[0] for p in stairs)
    stair_end = max(p[1] for p in stairs)
    run = (stair_end-north)/3
    for i in range(3):
        box(stair_l, stair_r,
            north+i*run, north+(i+1)*run,
            -0.20, 0.42-0.14*i,
            "stone", "#999890", skip="d")

    # Secondary wing threshold and practical short stoop.
    ey = wing_south+4.09
    box(wing_east, wing_east+0.42, ey-0.69, ey+0.69,
        -0.18, 0.30, "concrete", "#98978f", skip="d")
    box(wing_east+0.42, wing_east+0.73, ey-0.69, ey+0.69,
        -0.18, 0.15, "concrete", "#98978f", skip="d")

    if near:
        # Narrow ridge cappings, kept clear of the roof surfaces.
        for start, finish, height in (
                (south-0.155, split-0.018, 12.25),
                (split-0.075, north+0.17, 12.84)):
            q.tube((ridge_u, start, height+0.017),
                   (ridge_u, finish, height+0.017),
                   0.062, n=8, slot="metal", color=METAL)

        q.tube((east, wing_ridge, 7.475),
               (wing_east+0.18, wing_ridge, 7.475),
               0.047, n=8, slot="metal", color=METAL)

        # Rain gutters and short returns, attached to the building.
        for x, y0, y1, z in (
                (west-0.19, south-0.15, split-0.03, 9.86),
                (west-0.19, split, notch, 10.39),
                (north_west-0.18, notch, north+0.14, 10.70),
                (east+0.19, wing_north, north+0.14, 10.39)):
            box(x-0.055, x+0.055, y0, y1,
                z-0.08, z+0.035, "metal", METAL)

        for x, y, top, direction in (
                (west, south+0.26, 9.85, -1),
                (west, notch-0.25, 10.38, -1),
                (east, north-0.29, 10.38, 1)):
            px = x+direction*0.075
            q.tube((px, y, 0.20), (px, y, top-0.17),
                   0.046, n=8, slot="metal", color=METAL)
            q.tube((px, y, top-0.17),
                   (x+direction*0.18, y, top),
                   0.046, n=8, slot="metal", color=METAL)
            q.tube((px, y, 0.20),
                   (px+direction*0.16, y, 0.10),
                   0.046, n=8, slot="metal", color=METAL)

        # Modest handrails contained within the stair width.
        for x in (stair_l+0.09, stair_r-0.09):
            y0 = north+0.10
            y1 = stair_end-0.08
            for y, base in ((y0, 0.42), (y1, 0.14)):
                q.tube((x, y, base), (x, y, base+0.86),
                       0.024, n=8, slot="metal", color=IRON)
            q.tube((x, y0, 1.28), (x, y1, 1.00),
                   0.032, n=8, slot="metal", color=IRON)

    # Return to the actual ring's east/north coordinate system.
    m.add(q, yaw=ANGLE)
