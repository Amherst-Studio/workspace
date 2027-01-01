"""Amherst exterior proposal for toa-5254.

MEASURED
    Public footprint, two fitted gables, two side roofs and chimney.
FOUND
    Supplied MassGIS aerial and USGS comparison.
INFERRED
    Raised intermediate gable at the widened northern junction.
MADE UP
    Exterior palette, sash and door layouts, trim, steps, drainage,
    vent and intermediate roof heights. LOOKS UNPROVEN.

Local coordinates are metres, X east, Y north, Z up.
"""

import math
from mesh import Mesh

NAME = "codex_raised_ell"
IDS = ["toa-5254"]
SCHEME = 0

ANGLE = math.atan2(0.1108, 0.9938)
C = math.cos(ANGLE)
S = math.sin(ANGLE)

WALL = "#c3c0ad"
ELL = "#b9b9ac"
LOW = "#b2b4a9"
TRIM = "#e4e1d5"
SASH = "#d9d9ce"
GLASS = "#35434a"
DARK = "#39433f"
ROOF = "#585852"
SECONDARY = "#606058"
MEMBRANE = "#666661"
FLASH = "#777b77"
BASE = "#918d81"
BRICK = "#875d49"
CAP = "#a59b88"
DOOR = "#465a50"

# Heights of the unmeasured intermediate roof.
LINK_EAVE = 5.05
LINK_RIDGE = 7.05


def uv(x, y):
    return C * x + S * y, -S * x + C * y


def xy(u, v):
    return C * u - S * v, S * u + C * v


def face(m, points, slot, color):
    m.poly(points, slot, color)


def panel(m, x0, x1, z0, z1, y, slot, color):
    if x1 - x0 > 0.001 and z1 - z0 > 0.001:
        face(m, [(x0, y, z0), (x1, y, z0),
                 (x1, y, z1), (x0, y, z1)], slot, color)


def wall(m, a, b, height, openings, lod, color=WALL,
         bottom=-1.2, foundation=True):
    """Wall with true openings. Distances run from a toward b."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = math.hypot(dx, dy)
    yaw = math.atan2(dy, dx)
    w = Mesh()
    cut = []

    for centre, sill, width, h, kind in openings:
        x0, x1 = centre - width / 2, centre + width / 2
        if x0 < 0.08 or x1 > length - 0.08:
            continue
        if sill < bottom or sill + h > height - 0.06:
            continue
        cut.append((x0, x1, sill, sill + h, kind))

    levels = {bottom, height}
    if foundation and bottom < 0.24 < height:
        levels.add(0.24)
    for x0, x1, z0, z1, kind in cut:
        levels.update((z0, z1))

    levels = sorted(levels)
    for z0, z1 in zip(levels, levels[1:]):
        mid = (z0 + z1) * 0.5
        gaps = sorted((l, r) for l, r, lo, hi, kind in cut
                      if lo < mid < hi)
        slot = "concrete" if foundation and mid < 0.24 else "clapboard"
        col = BASE if slot == "concrete" else color
        cursor = 0.0
        for l, r in gaps:
            panel(w, cursor, l, z0, z1, 0, slot, col)
            cursor = max(cursor, r)
        panel(w, cursor, length, z0, z1, 0, slot, col)

    for l, r, lo, hi, kind in cut:
        door = kind == "door"
        depth = 0.105 if door else 0.085
        col = DOOR if door else GLASS
        slot = "paint" if door else "glass"
        panel(w, l, r, lo, hi, depth, slot, col)

        # Four returned surfaces close the opening at the wall.
        face(w, [(l, 0, lo), (l, depth, lo),
                 (l, depth, hi), (l, 0, hi)], "paint", TRIM)
        face(w, [(r, depth, lo), (r, 0, lo),
                 (r, 0, hi), (r, depth, hi)], "paint", TRIM)
        face(w, [(l, 0, lo), (r, 0, lo),
                 (r, depth, lo), (l, depth, lo)], "paint", TRIM)
        face(w, [(l, depth, hi), (r, depth, hi),
                 (r, 0, hi), (l, 0, hi)], "paint", TRIM)

        if lod:
            continue

        casing = 0.105 if door else 0.079
        for p, q in ((l - casing, l), (r, r + casing)):
            w.box(p, q, -0.048, 0, lo, hi, "paint", TRIM, skip="b")
        w.box(l - casing, r + casing, -0.060, 0,
              hi, hi + 0.112, "paint", TRIM, skip="b")
        w.box(l - casing - 0.025, r + casing + 0.025,
              -0.091, 0, hi + 0.112, hi + 0.139,
              "paint", TRIM, skip="bd")

        if door:
            w.box(l - 0.10, r + 0.10, -0.155, 0.10,
                  lo - 0.056, lo, "stone", BASE, skip="u")
            mid = (l + r) * 0.5

            for p, q in ((l + 0.085, mid - 0.035),
                         (mid + 0.035, r - 0.085)):
                for z0, z1 in ((lo + 0.18, lo + 0.84),
                               (lo + 1.00, hi - 0.16)):
                    w.box(p, q, 0.073, 0.104, z0, z1,
                          "paint", "#52665b", skip="b")
            w.box(r - 0.125, r - 0.068, 0.030, 0.092,
                  lo + 0.93, lo + 1.046, "metal", "#aa915d")
            w.tube((r - 0.096, 0.032, lo + 1.0),
                   (r - 0.096, -0.018, lo + 1.0),
                   0.025, n=8, slot="metal", color="#b19b68")
        else:
            mid = (lo + hi) * 0.5
            centre = (l + r) * 0.5
            w.box(l - 0.115, r + 0.115, -0.108, 0.016,
                  lo - 0.062, lo, "paint", TRIM, skip="b")
            for p, q in ((l, l + 0.040), (r - 0.040, r)):
                w.box(p, q, 0.035, 0.080, lo, hi,
                      "paint", SASH, skip="b")
            for z in (lo + 0.022, mid, hi - 0.022):
                w.box(l + 0.040, r - 0.040, 0.028, 0.079,
                      z - 0.022, z + 0.022, "paint", SASH, skip="b")
            if kind == "sash":
                w.box(centre - 0.012, centre + 0.012,
                      0.047, 0.078, lo + 0.044, hi - 0.044,
                      "paint", SASH, skip="b")
                for z in ((lo + mid) / 2, (mid + hi) / 2):
                    w.box(l + 0.04, r - 0.04, 0.043, 0.078,
                          z - 0.012, z + 0.012,
                          "paint", SASH, skip="b")

    m.add(w, at=(a[0], a[1], 0), yaw=yaw)


def gable_end(m, left, right, y, eave, ridge, north, color):
    mid = (left + right) / 2
    pts = [(left, y, eave), (right, y, eave), (mid, y, ridge)]
    if north:
        pts.reverse()
    face(m, pts, "clapboard", color)


def roof_plane(m, corners, color, thickness=0.125,
               slot="roof_asphalt", edges=(0, 1, 2, 3)):
    """One planar roof surface, with closed underside and selected fascia."""
    lower = [(x, y, z - thickness) for x, y, z in corners]
    face(m, corners, slot, color)
    face(m, list(reversed(lower)), "paint", "#9b9b90")
    for i in edges:
        j = (i + 1) % len(corners)
        face(m, [lower[i], lower[j], corners[j], corners[i]],
             "paint", TRIM)


def gable(m, left, right, south, north, eave, ridge, color,
          over=0.18, front_over=0.15, back_over=0.15):
    mid = (left + right) / 2
    slope = (ridge - eave) / ((right - left) / 2)
    outer = eave - slope * over
    a, b = south - front_over, north + back_over
    roof_plane(m, [(left - over, a, outer), (mid, a, ridge),
                   (mid, b, ridge), (left - over, b, outer)],
               color, edges=(0, 2, 3))
    roof_plane(m, [(mid, a, ridge), (right + over, a, outer),
                   (right + over, b, outer), (mid, b, ridge)],
               color, edges=(0, 1, 2))


def gutter(m, x, y0, y1, z, pipe_y, foot=0.18):
    m.box(x - 0.055, x + 0.055, y0, y1, z - 0.09, z,
          "metal", FLASH, skip="u")
    m.tube((x, pipe_y, foot), (x, pipe_y, z - 0.045),
           0.037, n=8, slot="metal", color=FLASH)


def stairs(m, x, y, width=1.53):
    for i in range(2):
        front = y - 0.84 + i * 0.32
        back = front + 0.32 if i == 0 else y - 0.012
        m.box(x - width / 2, x + width / 2, front, back,
              -0.35, 0.13 * (i + 1), "stone", "#99968a",
              skip="db")


def vent(m, x, y, z, north=False):
    v = Mesh()
    v.box(-0.33, 0.33, -0.059, 0, -0.30, 0.30,
          "paint", TRIM, skip="b")
    v.box(-0.25, 0.25, -0.072, -0.059, -0.225, 0.225,
          "metal", DARK, skip="b")
    for i in range(5):
        h = -0.18 + 0.085 * i
        v.box(-0.25, 0.25, -0.098, -0.072, h, h + 0.025,
              "paint", SASH, skip="b")
    m.add(v, at=(x, y, z), yaw=math.pi if north else 0)


def build(b, lod, m, pieces):
    if b.get("id") != IDS[0] or b.get("protected"):
        raise ValueError("Unexpected or protected building record")

    ring = [uv(x, y) for x, y in b["ring"]]
    if len(ring) != 16:
        raise ValueError("Expected the surveyed sixteen-corner outline")

    q = Mesh(NAME)

    # Rectify the surveyed almost-parallel wall lines in the roof frame.
    # The final rotation restores the original east/north coordinates.
    left = (ring[0][0] + ring[1][0]) / 2
    right = (ring[2][0] + ring[3][0]) / 2
    south = (ring[1][1] + ring[2][1]) / 2
    west = (ring[14][0] + ring[15][0]) / 2
    east = (ring[4][0] + ring[5][0]) / 2
    wing_l = (ring[12][0] + ring[13][0]) / 2
    wing_r = (ring[10][0] + ring[11][0]) / 2
    north = (ring[11][1] + ring[12][1]) / 2
    link_r = (ring[8][0] + ring[9][0]) / 2
    link_n = (ring[9][1] + ring[10][1]) / 2
    main_n = -1.04
    west_s = (ring[0][1] + ring[15][1]) / 2
    west_n = (ring[13][1] + ring[14][1]) / 2
    east_s = (ring[3][1] + ring[4][1]) / 2
    east_n = (ring[5][1] + ring[6][1]) / 2

    r = b.get("roof") or {}
    parts = r.get("parts", [])
    main_e, main_h = 6.17, 8.88
    wing_e, wing_h = 3.58, 5.17
    shed_e, shed_h, flat_h = 3.79, 4.00, 3.77
    if len(parts) == 4:
        p0, p1, p2, p3 = parts
        if [p["kind"] for p in parts] == [
                "gable", "gable", "shed", "flat"]:
            main_e, main_h = p0["eave"], p0["ridge"]
            wing_e, wing_h = p1["eave"], p1["ridge"]
            shed_e, shed_h, flat_h = (
                p2["eave"], p2["ridge"], p3["eave"])

    def sash(x, z=0.91, width=0.90, h=1.44):
        return (x, z, width, h, "sash")

    def door(x):
        return (x, 0.29, 0.94, 2.10, "door")

    # The roof thickness is below the fitted upper surface.
    me = main_e - 0.125
    we = wing_e - 0.125
    le = LINK_EAVE - 0.125
    main_width = right - left
    main_mid = (left + right) / 2

    # South-facing principal gable and entry.
    front = [sash(1.38), sash(3.02), door(main_width / 2),
             sash(main_width - 3.02), sash(main_width - 1.38)]
    front += [sash(x, 3.78, 0.89, 1.37)
              for x in (1.45, 3.14, main_width / 2,
                        main_width - 3.14, main_width - 1.45)]
    wall(q, (left, south), (right, south), me, front, lod)
    gable_end(q, left, right, south, me, main_h - 0.125,
              False, WALL)
    stairs(q, main_mid, south)

    # Principal east wall. The lower shed conceals its centre.
    east_windows = [sash(1.12)]
    east_windows += [sash(t, 4.21, 0.88, 1.28)
                     for t in (1.16, 3.36, 5.83, 8.32, 10.63)]
    wall(q, (right, south), (right, main_n), me,
         east_windows, lod)

    # Principal west wall. The low side wing covers the northern bays.
    west_windows = [sash(8.02), sash(10.50)]
    west_windows += [sash(t, 4.04, 0.88, 1.34)
                     for t in (1.34, 3.75, 6.11, 8.48, 10.67)]
    wall(q, (left, main_n), (left, south), me,
         west_windows, lod)

    # Exposed rear gable above and beside the intermediate volume.
    wall(q, (right, main_n), (left, main_n), me, [], lod)
    gable_end(q, left, right, main_n, me, main_h - 0.125,
              True, WALL)
    gable(q, left, right, south, main_n, main_e, main_h,
          ROOF, over=0.17, front_over=0.18, back_over=0.04)

    # Intermediate raised ell. Keep this distinct from the low wing.
    wall(q, (link_r, main_n), (link_r, link_n), le,
         [sash(2.30, 1.05), sash(4.80, 1.05)], lod, ELL)
    wall(q, (link_r, link_n), (wing_l, link_n), le,
         [], lod, ELL)
    wall(q, (wing_l, link_n), (wing_l, main_n), le,
         [sash(1.43, 1.07)], lod, ELL)
    gable_end(q, wing_l, link_r, link_n, le, LINK_RIDGE - 0.125,
              True, ELL)
    gable(q, wing_l, link_r, main_n, link_n, LINK_EAVE,
          LINK_RIDGE, SECONDARY, over=0.14,
          front_over=0.025, back_over=0.13)

    # Low eastern shoulder at the main/ell junction.
    # The diagonal outer wall follows the surveyed return.
    # Use the section of the diagonal north of the main gable only.
    a, d = ring[6], ring[7]
    t = (main_n - a[1]) / (d[1] - a[1])
    corner = (a[0] + t * (d[0] - a[0]), main_n)
    shoulder = [(link_r, main_n), corner, ring[7], ring[8]]

    def shoulder_z(x):
        return 4.16 - 0.13 * (x - link_r)

    for a, d in zip(shoulder[1:3], shoulder[2:4]):
        za, zd = shoulder_z(a[0]) - 0.11, shoulder_z(d[0]) - 0.11
        face(q, [(a[0], a[1], -1.2), (d[0], d[1], -1.2),
                 (d[0], d[1], zd), (a[0], a[1], za)],
             "clapboard", ELL)
    roof_plane(q, [(x, y, shoulder_z(x)) for x, y in shoulder],
               MEMBRANE, thickness=0.11, slot="roof_membrane")

    # Long northern single-storey wing.
    wing_length = north - link_n
    wall(q, (wing_r, link_n), (wing_r, north), we,
         [sash(t, 0.92, 0.86, 1.33)
          for t in (1.48, 4.07, 6.62, 10.72)], lod, LOW)
    wall(q, (wing_r, north), (wing_l, north), we,
         [sash(1.40, 1.00, 0.82, 1.23),
          sash(4.20, 1.00, 0.82, 1.23)], lod, LOW)
    wall(q, (wing_l, north), (wing_l, link_n), we,
         [sash(t, 0.95, 0.87, 1.29)
          for t in (1.72, 5.02, 8.68, wing_length - 1.47)],
         lod, LOW)
    gable_end(q, wing_l, wing_r, north, we, wing_h - 0.125,
              True, LOW)
    gable(q, wing_l, wing_r, link_n, north, wing_e,
          wing_h, SECONDARY, over=0.16,
          front_over=0.025, back_over=0.16)

    # Measured eastern lean-to, rising toward the main wall.
    shed_inner = right - 0.015
    shed_outer = east + 0.075
    shed_s, shed_n = east_s - 0.055, east_n + 0.055
    wall(q, (right, east_s), (east, east_s), shed_e - 0.11,
         [], lod, LOW)
    wall(q, (east, east_s), (east, east_n), shed_e - 0.11,
         [sash(1.42, 1.04, 0.84, 1.23),
          sash(3.59, 1.04, 0.84, 1.23),
          sash(5.74, 1.04, 0.84, 1.23)], lod, LOW)
    wall(q, (east, east_n), (right, east_n), shed_e - 0.11,
         [], lod, LOW)
    for y, reverse in ((east_s, False), (east_n, True)):
        pts = [(right, y, shed_e - 0.11),
               (east, y, shed_e - 0.11),
               (right, y, shed_h - 0.11)]
        face(q, list(reversed(pts)) if reverse else pts,
             "clapboard", LOW)
    roof_plane(q, [(shed_inner, shed_s, shed_h),
                   (shed_outer, shed_s, shed_e),
                   (shed_outer, shed_n, shed_e),
                   (shed_inner, shed_n, shed_h)],
               MEMBRANE, thickness=0.11, slot="roof_seam")

    # Low western projection. Ground plan retains the measured return.
    flat_e = flat_h - 0.125
    wall(q, (west, west_s), (left, west_s), flat_e, [], lod, LOW)
    wall(q, (wing_l, west_n), (west, west_n), flat_e, [], lod, LOW)
    wall(q, (west, west_n), (west, west_s), flat_e,
         [sash(1.62, 1.11, 0.76, 1.19),
          sash(4.10, 1.11, 0.76, 1.19),
          door(7.53)], lod, LOW)
    roof_plane(q, [(west - 0.075, west_s - 0.065, flat_h),
                   (wing_l + 0.055, west_s - 0.065, flat_h),
                   (wing_l + 0.055, west_n + 0.065, flat_h),
                   (west - 0.075, west_n + 0.065, flat_h)],
               MEMBRANE, slot="roof_membrane")

    # Short steps at the secondary doorway, facing west.
    service = Mesh()
    stairs(service, 0, 0, 1.29)
    q.add(service, at=(west, west_n - 7.53, 0),
          yaw=-math.pi / 2)

    # One chimney supported by the fitted record.
    chimney = r.get("chimney") or [1.98, -8.83, 10.8]
    cx, cy = uv(chimney[0], chimney[1])
    top = chimney[2]
    roof_z = main_h - abs(cx - main_mid) * (
        main_h - main_e) / (main_width / 2)
    q.box(cx - 0.34, cx + 0.34, cy - 0.43, cy + 0.43,
          roof_z - 0.48, top - 0.14, "brick", BRICK, skip="d")
    q.box(cx - 0.395, cx + 0.395, cy - 0.485, cy + 0.485,
          top - 0.14, top, "stone", CAP, skip="d")

    if not lod:
        # Restrained residential detailing, all provisional.
        vent(q, main_mid, south, 6.92)
        vent(q, (wing_l + wing_r) / 2, north, 4.01, north=True)

        # Main entry head moulding and short projecting drip.
        q.box(main_mid - 0.76, main_mid + 0.76,
              south - 0.155, south - 0.010,
              2.57, 2.69, "paint", TRIM, skip="b")
        q.box(main_mid - 0.81, main_mid + 0.81,
              south - 0.225, south - 0.008,
              2.69, 2.745, "metal", FLASH, skip="bd")

        # Corner boards stop below the plane of each roof.
        for x in (left, right):
            q.box(x - 0.051, x + 0.051, south - 0.035,
                  south + 0.045, 0.25, me - 0.12,
                  "paint", TRIM, skip="du")
        for x in (wing_l, wing_r):
            q.box(x - 0.045, x + 0.045, north - 0.045,
                  north + 0.032, 0.25, we - 0.10,
                  "paint", TRIM, skip="du")

        gutter(q, right + 0.165, south + 0.10, main_n - 0.10,
               main_e - 0.135, south + 0.38)
        gutter(q, wing_r + 0.155, link_n + 0.20, north - 0.10,
               wing_e - 0.13, north - 0.42)
        gutter(q, wing_l - 0.155, link_n + 0.20, north - 0.10,
               wing_e - 0.13, link_n + 0.55)
        gutter(q, east + 0.075, east_s + 0.05, east_n - 0.05,
               shed_e - 0.115, east_n - 0.33)

        # Small chimney crown opening, within the recorded top.
        q.box(cx - 0.17, cx + 0.17, cy - 0.235, cy + 0.235,
              top, top + 0.012, "metal", "#494641", skip="d")

        # Existing kit lamp, transformed into the original local frame.
        lx, ly = xy(main_mid + 0.88, south - 0.012)
        pieces.append(("sconce", lx, ly, 1.75, ANGLE, 1.0, 1.0))

    m.add(q, yaw=ANGLE)
