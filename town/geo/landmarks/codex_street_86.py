"""Measured asymmetric-roof duplex, Amherst.

MEASURED
    toa-10570 in records/buildings.json and records/roofs.json.
    Twelve-corner footprint, recorded deck and stair, five roof fits.
    Main roof faces have substantially different slopes.

FOUND
    The supplied MassGIS aerial partially clips the target.
    The supplied north-up USGS comparison supports a steep eastern
    roof face and distinct lower southern wing.

INFERRED
    Shared main ridge at 7.00 m. Southern gable continued over the
    narrow western footprint strip omitted from its fitted polygon.
    Small roof-height discontinuities closed vertically.

MADE UP
    All facade finishes, window and door layouts, deck elevation,
    stair construction, handrails and trim. LOOKS UNPROVEN.
"""

import math
from mesh import Mesh

NAME = "Amherst asymmetric roof duplex"
IDS = ["toa-10570"]
SCHEME = 0

WALL = "#aaa99b"
WALL_ALT = "#a3a396"
TRIM = "#dedbd0"
FASCIA = "#c8c6ba"
BASE = "#85847d"
ROOF = "#48494a"
ROOF_LOW = "#505152"
GLASS = "#35434a"
DOOR = "#52635a"
TIMBER = "#897761"
METAL = "#575b59"

# Horizontal coordinates are rotated into the measured roof frame.
ANGLE = math.atan2(-0.2002, 0.9798)
C = math.cos(ANGLE)
S = math.sin(ANGLE)

# Principal footprint stations, in metres, rounded from the ring.
L = -6.685
W = -5.46
A = -2.555
N = -0.785
E = 0.715
R = 2.10
B = 6.75

SOUTH = -12.64
SOUTH_RIDGE = -8.76
JOIN = -6.395
STEP = -5.39
MAIN = -2.23
WEST_RIDGE = 0.30
WEST_END = 2.83
NOTCH = 10.59
NORTH = 11.27
LINK_RIDGE = (W + E) / 2.0


def xy(u, v):
    return C * u - S * v, S * u + C * v


def main_z(u, v):
    if u <= R:
        return 6.03 + (7.00 - 6.03) * (u - A) / (R - A)
    return 7.00 - (7.00 - 3.21) * (u - R) / (B - R)


def south_z(u, v):
    return 4.24 - abs(v - SOUTH_RIDGE) * math.tan(
        math.radians(17.6)
    )


def link_z(u, v):
    return 3.87 - 0.44 * abs(u - LINK_RIDGE) / (
        (E - W) / 2.0
    )


def west_z(u, v):
    # The fitted patch is narrower than the complete nominal
    # gable span. Preserve its measured ridge and eave.
    if v <= WEST_RIDGE:
        return 3.40 + 0.56 * (
            (v - MAIN) / (WEST_RIDGE - MAIN)
        )
    return 3.96 - 0.56 * (
        (v - WEST_RIDGE) / (WEST_END - WEST_RIDGE)
    )


def build(b, lod, m, pieces):
    g = Mesh("toa-10570-local")
    near = lod == 0

    def face(points, slot, colour):
        g.poly(points, slot, colour)

    def box(x0, x1, y0, y1, z0, z1,
            slot="paint", colour=TRIM, skip=""):
        if min(abs(x1 - x0), abs(y1 - y0),
               abs(z1 - z0)) > 0.0001:
            g.box(x0, x1, y0, y1, z0, z1,
                  slot, colour, skip=skip)

    def roof_rect(x0, x1, y0, y1, height, colour=ROOF):
        corners = [
            (x0, y0), (x1, y0),
            (x1, y1), (x0, y1)
        ]
        face([(x, y, height(x, y)) for x, y in corners],
             "roof_asphalt", colour)

    def vertical(a, d, za, zd, ba, bd, slot, colour):
        # Exterior lies to the right of the directed segment.
        p = [
            (a[0], a[1], ba),
            (d[0], d[1], bd),
            (d[0], d[1], zd),
            (a[0], a[1], za)
        ]
        if abs(za - ba) < 0.00001:
            p.pop(3)
        if abs(zd - bd) < 0.00001:
            p.pop(2)
        if len(p) >= 3:
            face(p, slot, colour)

    def junction(a, d, first, second):
        # first is the roof on the left of the directed segment.
        # Clip at crossings so that normals remain outward.
        h0 = first(*a) - second(*a)
        h1 = first(*d) - second(*d)

        if max(abs(h0), abs(h1)) < 0.00001:
            return

        if h0 * h1 < -1e-9:
            t = h0 / (h0 - h1)
            q = (
                a[0] + t * (d[0] - a[0]),
                a[1] + t * (d[1] - a[1])
            )
            junction(a, q, first, second)
            junction(q, d, first, second)
            return

        if h0 + h1 >= 0:
            vertical(a, d, first(*a), first(*d),
                     second(*a), second(*d),
                     "clapboard", WALL_ALT)
        else:
            vertical(d, a, second(*d), second(*a),
                     first(*d), first(*a),
                     "clapboard", WALL_ALT)

    # ----------------------------------------------------------
    # Roofs. The two main faces share a single surveyed ridge.
    # The northwest notch is retained rather than filled.
    # ----------------------------------------------------------

    roof_rect(A, N, MAIN, NOTCH, main_z)
    roof_rect(N, R, MAIN, NORTH, main_z)
    roof_rect(R, B, MAIN, NORTH, main_z)

    # Southern transverse gable, including the footprint's
    # additional western strip up to the recorded step.
    roof_rect(L, E, SOUTH, SOUTH_RIDGE, south_z, ROOF_LOW)
    roof_rect(L, E, SOUTH_RIDGE, JOIN, south_z, ROOF_LOW)
    roof_rect(L, W, JOIN, STEP, south_z, ROOF_LOW)

    # Low longitudinal connector.
    roof_rect(W, LINK_RIDGE, JOIN, MAIN, link_z, ROOF_LOW)
    roof_rect(LINK_RIDGE, E, JOIN, MAIN, link_z, ROOF_LOW)

    # Shallow western projection.
    roof_rect(W, A, MAIN, WEST_RIDGE, west_z, ROOF_LOW)
    roof_rect(W, A, WEST_RIDGE, WEST_END, west_z, ROOF_LOW)

    # Junctions between independent measured planes.
    junction((W, JOIN), (LINK_RIDGE, JOIN), link_z, south_z)
    junction((LINK_RIDGE, JOIN), (E, JOIN), link_z, south_z)
    junction((W, JOIN), (W, STEP), south_z, link_z)

    junction((W, MAIN), (A, MAIN), west_z, link_z)
    junction((A, MAIN), (LINK_RIDGE, MAIN), main_z, link_z)
    junction((LINK_RIDGE, MAIN), (E, MAIN), main_z, link_z)

    junction((A, WEST_END), (A, WEST_RIDGE), main_z, west_z)
    junction((A, WEST_RIDGE), (A, MAIN), main_z, west_z)

    # ----------------------------------------------------------
    # Exterior walls and openings.
    #
    # Each wall uses its own tangent frame. +local Y points in.
    # Openings are removed from the siding and receive a recessed
    # backing, four reveals and projecting kit trim at near LOD.
    # ----------------------------------------------------------

    def wall(a, d, height, openings=(), colour=WALL):
        dx = d[0] - a[0]
        dy = d[1] - a[1]
        length = math.hypot(dx, dy)
        ux, uy = dx / length, dy / length
        yaw = math.atan2(uy, ux)
        w = Mesh("wall")

        def panel(x0, x1, z0, z1, depth=0.0,
                  slot="clapboard", col=colour):
            if x1 - x0 < 0.0001 or z1 - z0 < 0.0001:
                return
            w.poly([
                (x0, depth, z0), (x1, depth, z0),
                (x1, depth, z1), (x0, depth, z1)
            ], slot, col)

        def top(t):
            return height(a[0] + ux * t, a[1] + uy * t)

        def embed(t, z, kind, width, h):
            x = a[0] + ux * t
            y = a[1] + uy * t
            # Kit faces are oriented outward along local -Y.
            # A small inset seats them inside the wall reveals.
            px, py = xy(x - uy * 0.028, y + ux * 0.028)
            nominal = {
                "win_dh_1x1": (0.92, 1.42),
                "win_dh_pair": (1.85, 1.42),
                "door_panel": (0.91, 2.05),
                "door_half_glass": (0.91, 2.05)
            }
            kw, kh = nominal[kind]
            pieces.append((
                kind, px, py, z, ANGLE + yaw,
                width / kw, h / kh
            ))

        cuts = [0.0, length]
        valid = []

        for t, z, width, h, kind in openings:
            left = t - width / 2.0
            right = t + width / 2.0

            if left < 0.07 or right > length - 0.07:
                continue
            if z + h > min(top(left), top(right)) - 0.15:
                continue

            valid.append((left, right, z, z + h, kind))
            cuts.extend((left, right))

        cuts = sorted(set(cuts))

        # Foundation below the visible siding.
        panel(0, length, -1.20, 0.0, 0,
              "concrete", BASE)

        for left, right in zip(cuts, cuts[1:]):
            mid = (left + right) / 2.0
            holes = sorted(
                (z0, z1)
                for l, r, z0, z1, kind in valid
                if l < mid < r
            )
            bottom = 0.0

            for z0, z1 in holes:
                panel(left, right, bottom, z0)
                bottom = max(bottom, z1)

            h0 = top(left) - 0.115
            h1 = top(right) - 0.115
            if min(h0, h1) > bottom:
                w.poly([
                    (left, 0, bottom),
                    (right, 0, bottom),
                    (right, 0, h1),
                    (left, 0, h0)
                ], "clapboard", colour)

        # Roof-edge board, following the true roof slope.
        z0, z1 = top(0), top(length)
        w.poly([
            (0, 0, z0 - 0.115),
            (length, 0, z1 - 0.115),
            (length, 0, z1),
            (0, 0, z0)
        ], "paint", FASCIA)

        if near:
            # Narrow drip edge immediately proud of fascia.
            w.poly([
                (0, -0.024, z0 - 0.035),
                (length, -0.024, z1 - 0.035),
                (length, -0.024, z1),
                (0, -0.024, z0)
            ], "metal", METAL)

            w.poly([
                (0, -0.024, z0),
                (length, -0.024, z1),
                (length, 0, z1),
                (0, 0, z0)
            ], "metal", METAL)

        for left, right, low, high, kind in valid:
            is_door = kind.startswith("door")
            width = right - left
            h = high - low
            centre = (left + right) / 2.0
            depth = 0.11 if near else 0.035

            # Recessed glass or painted door field.
            panel(left, right, low, high, depth,
                  "paint" if is_door else "glass",
                  DOOR if is_door else GLASS)

            # Left and right jambs.
            w.poly([
                (left, 0, low), (left, depth, low),
                (left, depth, high), (left, 0, high)
            ], "paint", TRIM)
            w.poly([
                (right, depth, low), (right, 0, low),
                (right, 0, high), (right, depth, high)
            ], "paint", TRIM)

            # Head and sill returns.
            w.poly([
                (left, depth, high), (right, depth, high),
                (right, 0, high), (left, 0, high)
            ], "paint", TRIM)
            w.poly([
                (left, 0, low), (right, 0, low),
                (right, depth, low), (left, depth, low)
            ], "paint", TRIM)

            if near:
                embed(centre, low, kind, width, h)

                # Outer casings sit ahead of the recessed kit.
                for x0, x1 in (
                    (left - 0.065, left),
                    (right, right + 0.065)
                ):
                    w.box(x0, x1, -0.045, 0.012,
                          low, high, "paint", TRIM, skip="b")

                w.box(left - 0.075, right + 0.075,
                      -0.056, 0.012, high, high + 0.072,
                      "paint", TRIM, skip="b")

                if is_door:
                    w.box(left - 0.06, right + 0.06,
                          -0.155, 0.04, low - 0.035, low + 0.014,
                          "metal", "#8b8980", skip="b")
                else:
                    w.box(left - 0.085, right + 0.085,
                          -0.105, 0.012, low - 0.055, low,
                          "paint", TRIM, skip="b")
            else:
                # Readable trim and sash at distance.
                panel(left - 0.055, left, low, high,
                      -0.012, "paint", TRIM)
                panel(right, right + 0.055, low, high,
                      -0.012, "paint", TRIM)
                panel(left - 0.055, right + 0.055,
                      high, high + 0.055, -0.012,
                      "paint", TRIM)

                if not is_door:
                    mid = (low + high) / 2
                    panel(left, right, mid - 0.023,
                          mid + 0.023, -0.012,
                          "paint", TRIM)
                    if kind == "win_dh_pair":
                        panel(centre - 0.029, centre + 0.029,
                              low, high, -0.020,
                              "paint", TRIM)

        g.add(w, at=(a[0], a[1], 0), yaw=yaw)

    def window(t, z=0.88, width=0.92, h=1.34):
        return (t, z, width, h, "win_dh_1x1")

    def pair(t, z=0.85):
        return (t, z, 1.85, 1.38, "win_dh_pair")

    def entrance(t, z=0.15, glazed=False):
        return (
            t, z, 0.91, 2.05,
            "door_half_glass" if glazed else "door_panel"
        )

    # South wall of the southern wing.
    wall((L, SOUTH), (E, SOUTH), south_z, [
        pair(1.78),
        window(4.13, 1.08, 0.81, 1.08),
        window(6.05)
    ], WALL_ALT)

    # East side of the southern gable and connector.
    wall((E, SOUTH), (E, SOUTH_RIDGE), south_z, [
        window(1.92)
    ], WALL_ALT)

    wall((E, SOUTH_RIDGE), (E, JOIN), south_z, [
        window(1.15, 1.08, 0.78, 1.08)
    ], WALL_ALT)

    wall((E, JOIN), (E, MAIN), link_z, [
        pair(2.10)
    ])

    # South-facing exposed end of the taller main roof.
    wall((E, MAIN), (R, MAIN), main_z, [
        window(0.68, 3.67, 0.73, 1.16)
    ])

    wall((R, MAIN), (B, MAIN), main_z, [
        pair(1.48),
        window(3.64, 0.98, 0.80, 1.16),
        window(0.90, 3.56, 0.90, 1.20)
    ])

    # Recorded front edge, divided into two inferred entries.
    wall((B, MAIN), (B, NORTH), main_z, [
        pair(1.58),
        entrance(3.73),
        window(5.45),
        window(7.84),
        entrance(9.62),
        pair(11.91)
    ])

    # North end of the main block.
    wall((B, NORTH), (R, NORTH), main_z, [
        window(1.17),
        pair(3.05),
        window(3.48, 3.60, 0.87, 1.17)
    ])

    wall((R, NORTH), (N, NORTH), main_z, [
        pair(1.44),
        window(1.44, 3.68, 0.94, 1.28)
    ])

    # Northwest recessed corner.
    wall((N, NORTH), (N, NOTCH), main_z, [], WALL_ALT)

    wall((N, NOTCH), (A, NOTCH), main_z, [
        window(0.88, 1.12, 0.76, 1.05),
        window(0.88, 3.72, 0.76, 1.08)
    ], WALL_ALT)

    # Tall western eave.
    wall((A, NOTCH), (A, WEST_END), main_z, [
        pair(1.63),
        window(4.09, 1.08, 0.82, 1.04),
        pair(6.19),
        window(1.57, 3.64),
        window(3.89, 3.64),
        window(6.22, 3.64)
    ], WALL_ALT)

    # Low western projection, including its exposed gable end.
    wall((A, WEST_END), (W, WEST_END), west_z, [
        window(1.43)
    ], WALL_ALT)

    wall((W, WEST_END), (W, WEST_RIDGE), west_z, [
        window(1.23, 0.98, 0.84, 1.20)
    ], WALL_ALT)

    wall((W, WEST_RIDGE), (W, MAIN), west_z, [
        window(1.27, 0.98, 0.84, 1.20)
    ], WALL_ALT)

    # The deck is recorded against this section of wall.
    wall((W, MAIN), (W, STEP), link_z, [
        entrance(2.44, 0.96, True),
        window(0.78, 1.18, 0.75, 1.04)
    ], WALL_ALT)

    # Exposed step on the northeast corner of the south wing.
    wall((W, STEP), (L, STEP), south_z, [], WALL_ALT)

    wall((L, STEP), (L, SOUTH_RIDGE), south_z, [
        window(1.68, 1.18, 0.77, 1.02)
    ], WALL_ALT)

    wall((L, SOUTH_RIDGE), (L, SOUTH), south_z, [
        pair(1.94)
    ], WALL_ALT)

    # ----------------------------------------------------------
    # Inferred front thresholds, kept small and building-attached.
    # ----------------------------------------------------------

    for centre in (MAIN + 3.73, MAIN + 9.62):
        box(B, B + 0.68, centre - 0.66, centre + 0.66,
            -0.18, 0.115, "concrete", "#97958b", "l")

        if near:
            box(B + 0.68, B + 0.88,
                centre - 0.68, centre + 0.68,
                -0.11, 0.035, "concrete", "#898880", "l")

            # A modest projecting drip cap over each entrance.
            box(B + 0.045, B + 0.29,
                centre - 0.67, centre + 0.67,
                2.32, 2.39, "paint", FASCIA)

    # ----------------------------------------------------------
    # Recorded rear deck and stair.
    # The deck outline rotates to approximately
    # U [-7.80,-5.46], V [-5.39,-3.95].
    # The stair tapers slightly along its recorded run.
    # ----------------------------------------------------------

    deck_left = -7.80
    deck_right = W
    deck_front = STEP
    deck_back = -3.95
    deck_z = 0.96

    box(deck_left, deck_right, deck_front, deck_back,
        deck_z - 0.16, deck_z, "wood", TIMBER, "r")

    for x, y in (
        (-7.70, -5.29),
        (-7.70, -4.05),
        (-5.64, -5.29),
        (-5.64, -4.05)
    ):
        box(x - 0.065, x + 0.065,
            y - 0.065, y + 0.065,
            -0.40, deck_z - 0.16,
            "wood", "#756654", "u")

    # Stair endpoints follow the recorded quadrilateral.
    # Six risers are an inference, pending terrain validation.
    stair_outer_bottom = (-7.50, -8.34)
    stair_inner_bottom = (-6.69, -8.37)
    stair_outer_top = (-7.80, STEP)
    stair_inner_top = (-6.69, STEP)

    def lerp(p, q, t):
        return (
            p[0] + (q[0] - p[0]) * t,
            p[1] + (q[1] - p[1]) * t
        )

    def stair_at(t):
        return (
            lerp(stair_outer_bottom, stair_outer_top, t),
            lerp(stair_inner_bottom, stair_inner_top, t)
        )

    count = 6
    for i in range(count):
        outer0, inner0 = stair_at(i / count)
        outer1, inner1 = stair_at((i + 1) / count)
        high = deck_z * (i + 1) / count
        low = high - 0.16
        col = TIMBER if i % 2 == 0 else "#82705c"

        face([
            (*outer0, high), (*inner0, high),
            (*inner1, high), (*outer1, high)
        ], "wood", col)

        vertical(outer0, inner0, high, high, low, low,
                 "wood", "#74634f")

        vertical(outer1, outer0, high, high, -0.12, -0.12,
                 "wood", "#7b6a56")
        vertical(inner0, inner1, high, high, -0.12, -0.12,
                 "wood", "#7b6a56")

    if near:
        # Deck guard on the open outer and northern edges.
        def post(x, y, z):
            box(x - 0.045, x + 0.045,
                y - 0.045, y + 0.045,
                z, z + 0.92, "wood", "#82715e")

        def rail(p, q, z0, z1, radius=0.033):
            g.tube((p[0], p[1], z0),
                   (q[0], q[1], z1),
                   radius, n=8, slot="wood", color=TIMBER)

        for p, q in (
            ((-7.75, -5.34), (-7.75, -4.00)),
            ((-7.75, -4.00), (-5.55, -4.00)),
            ((-6.64, -5.34), (-5.55, -5.34))
        ):
            rail(p, q, deck_z + 0.89, deck_z + 0.89)
            rail(p, q, deck_z + 0.17, deck_z + 0.17, 0.022)

            n = max(2, math.ceil(math.dist(p, q) / 0.16))
            for i in range(1, n):
                x, y = lerp(p, q, i / n)
                box(x - 0.015, x + 0.015,
                    y - 0.015, y + 0.015,
                    deck_z + 0.18, deck_z + 0.88,
                    "wood", "#8c7963")

        for x, y in (
            (-7.75, -5.34), (-7.75, -4.00),
            (-5.55, -4.00), (-6.64, -5.34),
            (-5.55, -5.34)
        ):
            post(x, y, deck_z)

        # Sloping timber handrail on the outer stair stringer.
        p0 = lerp(stair_outer_bottom, stair_outer_top, 0.05)
        p1 = lerp(stair_outer_bottom, stair_outer_top, 0.95)

        for t in (0.05, 0.50, 0.95):
            x, y = lerp(stair_outer_bottom, stair_outer_top, t)
            z = deck_z * t
            box(x - 0.036, x + 0.036,
                y - 0.036, y + 0.036,
                z, z + 0.91, "wood", TIMBER)

        rail(p0, p1, 0.91 + deck_z * 0.05,
             0.91 + deck_z * 0.95)

        # Restrained edge detailing along the two main eaves.
        box(B + 0.008, B + 0.108,
            MAIN + 0.06, NORTH - 0.06,
            3.055, 3.135, "metal", "#85867e")

        box(A - 0.108, A - 0.008,
            WEST_END + 0.06, NOTCH - 0.06,
            5.875, 5.955, "metal", "#85867e")

        for x, y, z in (
            (B + 0.064, MAIN + 0.20, 3.055),
            (B + 0.064, NORTH - 0.20, 3.055),
            (A - 0.064, NOTCH - 0.20, 5.875)
        ):
            g.tube((x, y, 0.18), (x, y, z),
                   0.037, n=8, slot="metal",
                   color="#92938b")

    # Rotate exactly once into the record's east/north/up frame.
    # The landmark loader supplies the map origin.
    m.add(g, yaw=ANGLE)
