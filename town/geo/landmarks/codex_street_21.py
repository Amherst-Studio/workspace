"""Amherst exterior study, toa-16062.

MEASURED
    Six-corner footprint, recorded front stairs, two fitted gables.
    Main eave/ridge 5.39/6.90 m. West eave/ridge 2.85/4.10 m.
FOUND
    Public game building and roof records, supplied MassGIS aerial
    and USGS comparison.
INFERRED
    Move the high-to-low junction to the footprint step.
    Lower western volume is an attached garage.
MADE UP
    Unverified elevations, siding and trim colours, openings,
    sash patterns, entrance detailing and rainwater fittings.
"""

import math

from mesh import Mesh


NAME = "codex_amherst_16062"
IDS = ["toa-16062"]

ANGLE = math.atan2(-0.0134, 0.9999)
C = math.cos(ANGLE)
S = math.sin(ANGLE)

SIDING = "#b4b5aa"
SIDING_ALT = "#afb1a7"
TRIM = "#deddd2"
SASH = "#d0d1ca"
FOUNDATION = "#878780"
SHINGLE = "#55585a"
WING_SHINGLE = "#595b5c"
FASCIA = "#c8c9c1"
GLASS = "#344650"
GLASS_ALT = "#40515a"
DOOR = "#465b58"
GARAGE = "#c2c4bb"
IRON = "#404546"
BRASS = "#9c8555"
SHADOW = "#505552"

# Coordinates projected onto the measured ridge axis.
WEST = -9.258
JOIN = -2.596
EAST = 8.504
BACK = 4.315
FRONT = -4.825
WING_FRONT = -3.275

MAIN_EAVE = 5.39
MAIN_RIDGE = 6.90
WING_EAVE = 2.85
WING_RIDGE = 4.10

ENTRY = 0.300


def world(x, y):
    return C * x - S * y, S * x + C * y


def build(b, lod, m, pieces):
    if b.get("protected"):
        raise ValueError("Protected building")
    if b["id"] not in IDS:
        raise ValueError("Unexpected building record")

    near = lod == 0
    house = Mesh("measured_house")

    def box(x0, x1, y0, y1, z0, z1, slot, colour, skip=""):
        house.box(x0, x1, y0, y1, z0, z1, slot, colour, skip=skip)

    def kit(name, x, y, z, yaw=0.0, sx=1.0, sz=1.0):
        if near:
            wx, wy = world(x, y)
            pieces.append((name, wx, wy, z, ANGLE + yaw, sx, sz))

    def roof(x0, x1, y0, y1, eave, ridge, colour, left, right):
        """Two continuous planes with measured heights at wall lines."""
        center = (y0 + y1) * 0.5
        slope = (ridge - eave) / (center - y0)
        over = 0.245
        lo = y0 - over
        hi = y1 + over
        edge_z = eave - slope * over
        a = x0 - left
        d = x1 + right
        thickness = 0.105

        def face(vertices, slot, col):
            house.poly(vertices, slot, col)

        face(
            [(a, lo, edge_z), (d, lo, edge_z),
             (d, center, ridge), (a, center, ridge)],
            "roof_asphalt", colour,
        )
        face(
            [(a, center, ridge), (d, center, ridge),
             (d, hi, edge_z), (a, hi, edge_z)],
            "roof_asphalt", colour,
        )

        # Eave fascia and exposed soffits.
        for y, wall_y, sign in ((lo, y0, -1), (hi, y1, 1)):
            low = edge_z - thickness
            pts = [(a, y, low), (d, y, low),
                   (d, y, edge_z), (a, y, edge_z)]
            if sign > 0:
                pts.reverse()
            face(pts, "paint", FASCIA)

            soffit = [(a, y, low), (a, wall_y, eave - thickness),
                      (d, wall_y, eave - thickness), (d, y, low)]
            if sign > 0:
                soffit.reverse()
            face(soffit, "paint", TRIM)

            if near:
                gy = y + sign * 0.032
                box(a, d, gy - 0.044, gy + 0.044,
                    low - 0.047, low + 0.028,
                    "metal", "#aaaead", skip="b" if sign < 0 else "f")

        # Close the gable ends and rake edges.
        for x, end, sign, extension in (
            (x0, a, -1, left),
            (x1, d, 1, right),
        ):
            triangle = [(x, y0, eave - thickness),
                        (x, y1, eave - thickness),
                        (x, center, ridge - thickness)]
            if sign < 0:
                triangle.reverse()
            face(triangle, "clapboard", SIDING_ALT)

            for ya, za, yb, zb in (
                (lo, edge_z, center, ridge),
                (center, ridge, hi, edge_z),
            ):
                rake = [(end, ya, za - thickness),
                        (end, yb, zb - thickness),
                        (end, yb, zb), (end, ya, za)]
                if sign < 0:
                    rake.reverse()
                face(rake, "paint", FASCIA)

                if extension > 0.001:
                    under = [(x, ya, za - thickness),
                             (x, yb, zb - thickness),
                             (end, yb, zb - thickness),
                             (end, ya, za - thickness)]
                    if sign < 0:
                        under.reverse()
                    face(under, "paint", TRIM)

        if near:
            # A narrow ridge cap follows the actual pitch.
            cap = 0.105
            profile = [
                (center - cap, ridge - slope * cap + 0.009),
                (center, ridge + 0.009),
                (center + cap, ridge - slope * cap + 0.009),
                (center + cap, ridge - slope * cap + 0.036),
                (center, ridge + 0.036),
                (center - cap, ridge - slope * cap + 0.036),
            ]
            house.extrude(profile, a, d, "roof_asphalt", "#4c5052")

    def wall(start, yaw, length, height, openings, colour=SIDING):
        """Build a wall in its own frame, facing local negative Y.

        Each opening is (center, width, sill, top, type).
        The surface is split around the openings to form real reveals.
        """
        w = Mesh("wall")
        recess = 0.115 if near else 0.035

        def panel(x0, x1, bottom, top, depth, slot, col):
            if x1 - x0 < 0.0001 or top - bottom < 0.0001:
                return
            w.poly([(x0, depth, bottom), (x1, depth, bottom),
                    (x1, depth, top), (x0, depth, top)], slot, col)

        def detail(x0, x1, y0, y1, z0, z1, col=TRIM, slot="paint"):
            if x1 > x0 and z1 > z0:
                w.box(x0, x1, y0, y1, z0, z1,
                      slot, col, skip="b")

        holes = []
        for cx, width, sill, top, kind in openings:
            left = cx - width * 0.5
            right = cx + width * 0.5
            if not (0 <= left < right <= length and
                    -1.2 < sill < top <= height):
                raise ValueError("Opening outside wall")
            holes.append((left, right, sill, top, kind))

        levels = {-1.2, 0.235, height}
        for left, right, sill, top, kind in holes:
            levels.update((sill, top))
        levels = sorted(levels)

        for z0, z1 in zip(levels, levels[1:]):
            mid = (z0 + z1) * 0.5
            cuts = sorted((left, right)
                          for left, right, sill, top, kind in holes
                          if sill < mid < top)
            slot = "concrete" if mid < 0.235 else "clapboard"
            col = FOUNDATION if mid < 0.235 else colour
            cursor = 0.0
            for left, right in cuts:
                panel(cursor, left, z0, z1, 0.0, slot, col)
                cursor = max(cursor, right)
            panel(cursor, length, z0, z1, 0.0, slot, col)

        for left, right, sill, top, kind in holes:
            cx = (left + right) * 0.5
            width = right - left
            h = top - sill

            if near:
                # Left and right jambs face into the opening.
                w.poly([(left, 0, sill), (left, recess, sill),
                        (left, recess, top), (left, 0, top)],
                       "paint", TRIM)
                w.poly([(right, recess, sill), (right, 0, sill),
                        (right, 0, top), (right, recess, top)],
                       "paint", TRIM)
                w.poly([(left, 0, sill), (right, 0, sill),
                        (right, recess, sill), (left, recess, sill)],
                       "paint", TRIM)
                w.poly([(left, recess, top), (right, recess, top),
                        (right, 0, top), (left, 0, top)],
                       "paint", TRIM)

            if kind in ("window", "wide", "small"):
                panel(left, right, sill, top, recess,
                      "glass", GLASS_ALT if kind == "wide" else GLASS)

                if near:
                    # Casing, head flashing and projecting sill.
                    detail(left - 0.079, left, -0.047, 0,
                           sill - 0.025, top + 0.015)
                    detail(right, right + 0.079, -0.047, 0,
                           sill - 0.025, top + 0.015)
                    detail(left - 0.095, right + 0.095, -0.058, 0,
                           top + 0.015, top + 0.108)
                    detail(left - 0.115, right + 0.115, -0.085, 0,
                           top + 0.108, top + 0.133, FASCIA, "metal")
                    detail(left - 0.105, right + 0.105, -0.112, 0,
                           sill - 0.078, sill - 0.025)

                    for x in (left + 0.022, right - 0.022):
                        detail(x - 0.022, x + 0.022,
                               recess - 0.043, recess - 0.006,
                               sill, top, SASH)

                    for z in (sill + 0.024, top - 0.024):
                        detail(left + 0.044, right - 0.044,
                               recess - 0.044, recess - 0.006,
                               z - 0.024, z + 0.024, SASH)

                    mid = sill + h * 0.49
                    detail(left + 0.044, right - 0.044,
                           recess - 0.055, recess - 0.009,
                           mid - 0.027, mid + 0.027, SASH)

                    divisions = 2 if kind == "wide" else 1
                    if divisions == 2:
                        detail(cx - 0.034, cx + 0.034,
                               recess - 0.063, recess - 0.01,
                               sill + 0.048, top - 0.048, TRIM)

                    if kind != "small":
                        for bay in range(divisions):
                            a = left + width * bay / divisions
                            d = left + width * (bay + 1) / divisions
                            for f in (1 / 3, 2 / 3):
                                x = a + (d - a) * f
                                for za, zb in (
                                    (sill + 0.048, mid - 0.027),
                                    (mid + 0.027, top - 0.048),
                                ):
                                    detail(x - 0.008, x + 0.008,
                                           recess - 0.023,
                                           recess - 0.005,
                                           za, zb, SASH)
                        for f in (0.25, 0.75):
                            z = sill + h * f
                            detail(left + 0.044, right - 0.044,
                                   recess - 0.031, recess - 0.024,
                                   z - 0.009, z + 0.009, SASH)
                else:
                    panel(left, right, sill + h * 0.48,
                          sill + h * 0.52, recess - 0.012,
                          "paint", SASH)

            elif kind in ("entry", "rear"):
                panel(left, right, sill, top, recess,
                      "paint", DOOR if kind == "entry" else GARAGE)
                if near:
                    for a, d in ((left - 0.105, left),
                                 (right, right + 0.105)):
                        detail(a, d, -0.069, 0, sill, top + 0.012)
                    detail(left - 0.13, right + 0.13, -0.084, 0,
                           top + 0.012, top + 0.155)
                    detail(left - 0.16, right + 0.16, -0.123, 0,
                           top + 0.155, top + 0.191, FASCIA)
                    detail(left - 0.035, right + 0.035,
                           -0.085, recess - 0.012,
                           sill - 0.028, sill + 0.014,
                           "#96968a", "metal")

                    if kind == "entry":
                        for a, d in ((left + 0.095, cx - 0.048),
                                     (cx + 0.048, right - 0.095)):
                            for za, zb in (
                                (sill + 0.17, sill + 0.74),
                                (sill + 0.88, sill + 1.48),
                                (sill + 1.61, top - 0.115),
                            ):
                                detail(a, d, recess - 0.029,
                                       recess - 0.005,
                                       za, zb, "#526964")
                                panel(a + 0.028, d - 0.028,
                                      za + 0.032, zb - 0.032,
                                      recess - 0.035,
                                      "paint", DOOR)
                    else:
                        panel(left + 0.12, right - 0.12,
                              sill + 1.03, top - 0.16,
                              recess - 0.018, "glass", GLASS)
                        detail(cx - 0.016, cx + 0.016,
                               recess - 0.04, recess - 0.023,
                               sill + 1.03, top - 0.16, TRIM)

                    lock_x = right - 0.095
                    detail(lock_x - 0.032, lock_x + 0.032,
                           recess - 0.055, recess - 0.01,
                           sill + 0.86, sill + 1.045,
                           BRASS, "metal")
                    w.tube((lock_x, recess - 0.055, sill + 0.96),
                           (lock_x, recess - 0.133, sill + 0.96),
                           0.026, n=8, slot="metal", color=BRASS)

            elif kind == "garage":
                panel(left, right, sill, top, recess,
                      "paint", GARAGE)
                if near:
                    for a, d in ((left - 0.115, left),
                                 (right, right + 0.115)):
                        detail(a, d, -0.072, 0, sill, top + 0.01)
                    detail(left - 0.115, right + 0.115,
                           -0.081, 0, top + 0.01, top + 0.15)
                    for row in range(4):
                        za = sill + h * row / 4
                        zb = sill + h * (row + 1) / 4
                        if row:
                            panel(left, right, za - 0.009, za + 0.009,
                                  recess - 0.013, "paint", SHADOW)
                        for col in range(8):
                            a = left + width * col / 8 + 0.064
                            d = left + width * (col + 1) / 8 - 0.064
                            if row == 3:
                                panel(a, d, za + 0.115, zb - 0.115,
                                      recess - 0.019, "glass", GLASS)
                            else:
                                detail(a, d, recess - 0.032,
                                       recess - 0.006,
                                       za + 0.084, zb - 0.084,
                                       "#cbcdc4")
                    detail(cx - 0.085, cx + 0.085,
                           recess - 0.08, recess - 0.035,
                           sill + 0.47, sill + 0.505, IRON, "metal")

        if near:
            for x in (0.008, length - 0.100):
                detail(x, x + 0.092, -0.035, 0,
                       0.235, height, TRIM)

        house.add(w, at=(start[0], start[1], 0), yaw=yaw)

    def window(x, z=0.83, width=0.93, height=1.38, kind="window"):
        return (x, width, z, z + height, kind)

    main_width = EAST - JOIN
    wing_width = JOIN - WEST
    main_depth = BACK - FRONT
    wing_depth = BACK - WING_FRONT

    # South facade. The entry is centered on the recorded stairs.
    front_openings = [
        window(-1.36 - JOIN),
        (ENTRY - JOIN, 0.96, 0.34, 2.44, "entry"),
        window(2.54 - JOIN),
        window(4.68 - JOIN),
        window(6.93 - JOIN),
    ]
    front_openings += [
        window(x - JOIN, 3.30, 0.91, 1.32)
        for x in (-1.36, 0.30, 2.54, 4.68, 6.93)
    ]
    wall((JOIN, FRONT), 0, main_width, MAIN_EAVE - 0.105,
         front_openings)

    # The lower western volume opens towards the visible driveway.
    wall((WEST, WING_FRONT), 0, wing_width, WING_EAVE - 0.105,
         [(wing_width * 0.5, 4.88, 0.035, 2.175, "garage")],
         SIDING_ALT)

    # East gable wall.
    east_openings = [
        window(2.12, 0.86),
        window(6.87, 0.86),
        window(2.12, 3.33, 0.90, 1.29),
        window(6.87, 3.33, 0.90, 1.29),
    ]
    wall((EAST, FRONT), math.pi / 2, main_depth,
         MAIN_EAVE - 0.105, east_openings, SIDING_ALT)

    # Main rear elevation, running east to west.
    rear_openings = [
        window(EAST - 6.72, 0.94, 1.71, 1.22, "wide"),
        window(EAST - 3.82, 1.10, 0.88, 1.10, "small"),
        (EAST - 1.51, 0.91, 0.17, 2.27, "rear"),
        window(EAST + 0.95, 0.84),
    ]
    rear_openings += [
        window(EAST - x, 3.32, 0.90, 1.30)
        for x in (6.83, 4.15, 1.56, -0.98)
    ]
    wall((EAST, BACK), math.pi, main_width,
         MAIN_EAVE - 0.105, rear_openings)

    # Lower rear and west elevations.
    wall((JOIN, BACK), math.pi, wing_width, WING_EAVE - 0.105,
         [window(1.72, 1.03, 0.88, 1.06, "small"),
          window(4.91, 1.03, 0.88, 1.06, "small")],
         SIDING_ALT)
    wall((WEST, BACK), -math.pi / 2, wing_depth,
         WING_EAVE - 0.105,
         [window(2.08, 1.12, 0.84, 0.99, "small"),
          window(5.42, 1.12, 0.84, 0.99, "small")])

    # High west wall. The attached lower roof hides the central
    # portion below its own roofline. Keep no openings in that zone.
    wall((JOIN, BACK), -math.pi / 2, main_depth,
         MAIN_EAVE - 0.105, [], SIDING_ALT)

    roof(JOIN, EAST, FRONT, BACK, MAIN_EAVE, MAIN_RIDGE,
         SHINGLE, 0.155, 0.205)
    roof(WEST, JOIN, WING_FRONT, BACK, WING_EAVE, WING_RIDGE,
         WING_SHINGLE, 0.19, 0.0)

    # Recorded stair footprint in the aligned construction frame.
    stair_left = -0.795
    stair_right = 1.395
    landing_front = FRONT - 1.075
    stair_front = FRONT - 1.81

    box(stair_left, stair_right, landing_front, FRONT,
        -0.30, 0.315, "concrete", "#a4a39a", skip="bd")
    box(stair_left, stair_right, FRONT - 1.445, landing_front,
        -0.30, 0.210, "concrete", "#9c9d95", skip="bd")
    box(stair_left, stair_right, stair_front, FRONT - 1.445,
        -0.30, 0.105, "concrete", "#999b94", skip="bd")

    # Modest rear threshold.
    box(0.87, 2.15, BACK, BACK + 0.46,
        -0.24, 0.145, "concrete", "#96988f", skip="fd")

    if near:
        # Landing-edge handrails and sloping returns.
        for x in (stair_left + 0.085, stair_right - 0.085):
            posts = [
                (FRONT - 0.16, 0.315),
                (landing_front + 0.045, 0.315),
                (stair_front + 0.09, 0.105),
            ]
            for y, z in posts:
                box(x - 0.052, x + 0.052, y - 0.052, y + 0.052,
                    z, z + 0.035, "metal", IRON, skip="d")
                house.tube((x, y, z + 0.035), (x, y, z + 0.865),
                           0.022, n=8, slot="metal", color=IRON)
            for p, q in zip(posts, posts[1:]):
                for rise in (0.48, 0.87):
                    house.tube((x, p[0], p[1] + rise),
                               (x, q[0], q[1] + rise),
                               0.022 if rise > 0.5 else 0.014,
                               n=8, slot="metal", color=IRON)

        kit("sconce", ENTRY + 0.79, FRONT - 0.007, 1.78)

        # Rainwater fittings are attached to the building only.
        for x, y, z, sign in (
            (EAST - 0.145, FRONT, MAIN_EAVE, -1),
            (JOIN + 0.145, FRONT, MAIN_EAVE, -1),
            (EAST - 0.145, BACK, MAIN_EAVE, 1),
            (WEST + 0.145, WING_FRONT, WING_EAVE, -1),
            (WEST + 0.145, BACK, WING_EAVE, 1),
        ):
            wall_y = y + sign * 0.069
            top = z - 0.39
            house.tube((x, wall_y, 0.29), (x, wall_y, top),
                       0.038, n=8, slot="metal", color=FASCIA)
            house.tube((x, wall_y, top),
                       (x, y + sign * 0.275, z - 0.202),
                       0.038, n=8, slot="metal", color=FASCIA)
            house.tube((x, wall_y, 0.29),
                       (x, wall_y + sign * 0.145, 0.13),
                       0.038, n=8, slot="metal", color=FASCIA)

        def vent(x, y, z, direction):
            vent_mesh = Mesh("gable_vent")
            vent_mesh.box(-0.255, 0.255, -0.043, 0,
                          -0.225, 0.225, "paint", TRIM, skip="b")
            vent_mesh.box(-0.192, 0.192, -0.055, -0.044,
                          -0.165, 0.165, "metal", SHADOW, skip="b")
            for row in range(6):
                base = -0.153 + 0.053 * row
                vent_mesh.box(-0.18, 0.18, -0.081, -0.056,
                              base, base + 0.023,
                              "paint", FASCIA, skip="b")
            house.add(vent_mesh, at=(x, y, z),
                      yaw=direction * math.pi / 2)

        vent(EAST, (FRONT + BACK) * 0.5, 5.99, 1)
        vent(WEST, (WING_FRONT + BACK) * 0.5, 3.33, -1)

    # Transform once into the record's local X east, Y north frame.
    # The landmark loader supplies the game-map origin.
    m.add(house, yaw=ANGLE)
