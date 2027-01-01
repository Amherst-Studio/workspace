"""Raised ranch with a lower southern gable and two eastern shed roofs.

MEASURED
    records/buildings.json: footprint, stairs, 1969 raised ranch.
    records/roofs.json: two parallel gables and two east-facing sheds.
    Main eave/ridge 4.43/6.30 m, southern eave/ridge 1.90/3.75 m.
    Shed eave/high edges 4.61/4.92 and 4.39/4.79 m.

FOUND
    Supplied MassGIS 2023 aerial and USGS 2015 comparison.
    The southern roof is substantially below the main roof.

INFERRED
    Southern garage, west split-level entrance, east secondary entrance.
    Eastern shed planes continue inward to meet the main roof.

MADE UP
    Siding, colours, fenestration, garage doors, entrance details,
    gutters and trim. No verified facade photographs. LOOKS UNPROVEN.
"""

import math
import os

from mesh import Mesh
from kit import G, module


NAME = "codex_raised_ranch_459"
IDS = ["toa-459"]

ANGLE = -math.atan2(0.0331, 0.9995)
C = math.cos(ANGLE)
S = math.sin(ANGLE)

SIDING = "#b6b5a8"
SIDING_ALT = "#aaada2"
FOUNDATION = "#918e83"
TRIM = "#deddd1"
ROOF = "#797a73"
SHED = "#babbb3"
FASCIA = "#c9c9bd"
METAL = "#999e99"
DOOR = "#455951"
GARAGE = "#d0d0c5"
DARK = "#454a48"

MAIN_X = -1.09
MAIN_Z = 6.30
MAIN_SLOPE = math.tan(math.radians(21.6))

LOW_X = -0.716
LOW_Z = 3.75
LOW_SLOPE = math.tan(math.radians(22.2))

ROOF_DEPTH = 0.115

# Coordinates in the orthogonal roof frame.
WEST = -5.785
EAST = 3.747
SOUTH = -5.655
NORTH = 10.895
LOW_WEST = -4.915
LOW_EAST = 3.481
LOW_SOUTH = -12.671

MID_START = -5.441
MID_END = 2.864
MID_OUT = 6.051

NE_START = 5.296
NE_OUT = 7.276


def aligned(x, y):
    return C * x + S * y, -S * x + C * y


def main_height(x):
    return MAIN_Z - MAIN_SLOPE * abs(x - MAIN_X)


def low_height(x):
    return LOW_Z - LOW_SLOPE * abs(x - LOW_X)


def shed_spec(outer, eave, pitch):
    slope = math.tan(math.radians(pitch))
    # Intersection of the declining main east plane and shed.
    join = (
        MAIN_Z + MAIN_SLOPE * MAIN_X - eave - slope * outer
    ) / (MAIN_SLOPE - slope)
    return outer, eave, slope, join


MID = shed_spec(MID_OUT, 4.61, 7.3)
NE = shed_spec(NE_OUT, 4.39, 6.3)


def shed_height(x, spec):
    outer, eave, slope, join = spec
    return eave + slope * (outer - x)


def build(b, lod, m, pieces):
    if b.get("protected"):
        raise ValueError("Protected building")
    if b.get("id") != IDS[0]:
        raise ValueError("Unexpected building record")

    house = Mesh(NAME)
    ring = [aligned(x, y) for x, y in b["ring"]]
    near = lod == 0
    cache = {}

    def kit_piece(name, x, y, z, yaw=0.0, sx=1.0, sz=1.0,
                  door_colour=DOOR):
        key = (name, lod)
        if key not in cache:
            k = module(os.path.join(G, "kit", name + ".py"))
            part = Mesh(name)
            (k.lod0 if near else k.lod1)(part)
            cache[key] = part
        house.add(
            cache[key],
            at=(x, y, z),
            yaw=yaw,
            scale=(sx, 1.0, sz),
            recolor={
                "trim": TRIM,
                "sash": TRIM,
                "accent": METAL,
                "door": door_colour,
            },
        )

    def wall(a, d, za, zd, base=-1.2, colour=SIDING,
             foundation=1.14):
        x0, y0 = a
        x1, y1 = d
        if math.hypot(x1 - x0, y1 - y0) < 0.001:
            return
        split = min(foundation, za - 0.01, zd - 0.01)
        if split > base + 0.01:
            house.poly(
                [(x0, y0, base), (x1, y1, base),
                 (x1, y1, split), (x0, y0, split)],
                "concrete", FOUNDATION,
            )
        else:
            split = base
        house.poly(
            [(x0, y0, split), (x1, y1, split),
             (x1, y1, zd), (x0, y0, za)],
            "clapboard", colour,
        )

    def profiled_wall(a, d, height, breaks=(), **kwargs):
        x0, y0 = a
        x1, y1 = d
        values = [0.0, 1.0]
        if abs(x1 - x0) > 0.0001:
            for x in breaks:
                t = (x - x0) / (x1 - x0)
                if 0.0001 < t < 0.9999:
                    values.append(t)
        values.sort()
        for t0, t1 in zip(values, values[1:]):
            p = (x0 + (x1 - x0) * t0,
                 y0 + (y1 - y0) * t0)
            q = (x0 + (x1 - x0) * t1,
                 y0 + (y1 - y0) * t1)
            wall(p, q, height(p[0]) - 0.075,
                 height(q[0]) - 0.075, **kwargs)

    def roof_strip(x0, x1, y0, y1, height, slot, colour,
                   south_edge=False, north_edge=False,
                   west_edge=False, east_edge=False):
        z0 = height(x0)
        z1 = height(x1)
        top = [
            (x0, y0, z0), (x1, y0, z1),
            (x1, y1, z1), (x0, y1, z0),
        ]
        bottom = [(x, y, z - ROOF_DEPTH) for x, y, z in top]
        house.poly(top, slot, colour)
        house.poly(bottom[::-1], "paint", FASCIA)
        for i, visible in enumerate(
            (south_edge, east_edge, north_edge, west_edge)
        ):
            if visible:
                j = (i + 1) % 4
                house.poly(
                    [bottom[i], bottom[j], top[j], top[i]],
                    "paint", FASCIA,
                )

    def transition(y, spec, facing_south):
        # Vertical infill where a shed begins or ends above the
        # ordinary main east slope.
        join = spec[3]
        x1 = EAST + 0.19
        if x1 <= join:
            return
        pts = [
            (join, y, main_height(join) - ROOF_DEPTH),
            (x1, y, main_height(x1) - ROOF_DEPTH),
            (x1, y, shed_height(x1, spec) - ROOF_DEPTH),
        ]
        if not facing_south:
            pts.reverse()
        house.poly(pts, "clapboard", SIDING_ALT)

    def main_band(y0, y1, spec=None, south=False, north=False):
        end = spec[3] if spec else EAST + 0.19
        roof_strip(
            MAIN_X, end, y0, y1, main_height,
            "roof_asphalt", ROOF,
            south_edge=south, north_edge=north,
            east_edge=spec is None,
        )
        if spec:
            outer = spec[0] + 0.19
            roof_strip(
                end, outer, y0, y1,
                lambda x: shed_height(x, spec),
                "roof_membrane", SHED,
                south_edge=True, north_edge=True, east_edge=True,
            )

    # All twelve surveyed ring corners are retained for the walls.
    # The south wing is lower than the body of the raised ranch.
    profiled_wall(ring[0], ring[1], low_height,
                  foundation=0.32, colour=SIDING_ALT)
    profiled_wall(ring[1], ring[2], low_height, (LOW_X,),
                  foundation=0.32, colour=SIDING_ALT)
    profiled_wall(ring[2], ring[3], low_height,
                  foundation=0.32, colour=SIDING_ALT)

    mid_h = lambda x: shed_height(x, MID)
    ne_h = lambda x: shed_height(x, NE)

    profiled_wall(ring[3], ring[4], mid_h)
    profiled_wall(ring[4], ring[5], mid_h, colour=SIDING_ALT)
    profiled_wall(ring[5], ring[6], mid_h)
    profiled_wall(ring[6], ring[7], main_height)
    profiled_wall(ring[7], ring[8], ne_h)
    profiled_wall(ring[8], ring[9], ne_h, colour=SIDING_ALT)

    def rear_height(x):
        return main_height(x) if x < NE[3] else ne_h(x)

    profiled_wall(ring[9], ring[10], rear_height,
                  (NE[3], MAIN_X))
    profiled_wall(ring[10], ring[11], main_height)
    profiled_wall(ring[11], ring[0], main_height)

    # Main south gable. Exposed above the attached garage.
    # The lower part is internal and omitted over the shared width.
    def upper_south(x0, x1, bottom0, bottom1):
        house.poly(
            [(x0, SOUTH, bottom0), (x1, SOUTH, bottom1),
             (x1, SOUTH, main_height(x1) - 0.075),
             (x0, SOUTH, main_height(x0) - 0.075)],
            "clapboard", SIDING,
        )

    cuts = [LOW_WEST, MAIN_X, LOW_X, LOW_EAST]
    for a, d in zip(cuts, cuts[1:]):
        upper_south(a, d, low_height(a) - 0.09,
                    low_height(d) - 0.09)

    profiled_wall((LOW_EAST, SOUTH), (EAST, SOUTH),
                  main_height)
    wall((EAST, SOUTH), (EAST, MID_START),
         main_height(EAST) - 0.075,
         main_height(EAST) - 0.075)

    # Unbroken west slope and segmented east slope.
    roof_strip(
        WEST - 0.21, MAIN_X, SOUTH - 0.16, NORTH + 0.19,
        main_height, "roof_asphalt", ROOF,
        south_edge=True, north_edge=True, west_edge=True,
    )

    main_band(SOUTH - 0.16, MID_START, south=True)
    main_band(MID_START, MID_END, MID)
    main_band(MID_END, NE_START)
    main_band(NE_START, NORTH + 0.19, NE, north=True)

    transition(MID_START, MID, True)
    transition(MID_END, MID, False)
    transition(NE_START, NE, True)

    # Lower gable has its own centreline and pitch.
    roof_strip(
        LOW_WEST - 0.18, LOW_X,
        LOW_SOUTH - 0.20, SOUTH,
        low_height, "roof_asphalt", ROOF,
        south_edge=True, west_edge=True,
    )
    roof_strip(
        LOW_X, LOW_EAST + 0.18,
        LOW_SOUTH - 0.20, SOUTH,
        low_height, "roof_asphalt", ROOF,
        south_edge=True, east_edge=True,
    )

    # Small east-side return between the almost coincident surveyed
    # south boundaries of the garage and middle extension.
    wall((LOW_EAST, SOUTH), (LOW_EAST, MID_START),
         main_height(LOW_EAST) - 0.10,
         mid_h(LOW_EAST) - 0.10,
         base=low_height(LOW_EAST) - 0.10)

    # Wall-mounted kit geometry, oriented in the aligned frame.
    west_yaw = -math.pi / 2
    east_yaw = math.pi / 2
    rear_yaw = math.pi

    def west(name, y, z, sx=1.0, sz=1.0):
        kit_piece(name, WEST - 0.012, y, z,
                  west_yaw, sx, sz)

    def east(name, x, y, z, sx=1.0, sz=1.0):
        kit_piece(name, x + 0.012, y, z,
                  east_yaw, sx, sz)

    def rear(name, x, z, sx=1.0, sz=1.0):
        kit_piece(name, x, NORTH + 0.012, z,
                  rear_yaw, sx, sz)

    # West entrance uses the recorded stair centre.
    west("door_panel", 3.73, 0.34, 1.02, 1.024)
    west("win_picture_flank", -2.66, 2.38)
    west("win_slider", 0.56, 2.62)
    west("win_slider", 6.56, 2.62)
    west("win_slider", 9.13, 2.62, 0.91)

    for y in (-3.32, -1.84, 0.58, 6.56, 9.13):
        west("win_awning_low", y, 0.51, 1.04)

    # Garage openings are kept toward the centre of each slope
    # to leave sufficient headroom beneath the low gable.
    for x in (-2.43, 1.00):
        kit_piece(
            "garage_one", x, LOW_SOUTH - 0.012, 0.035,
            0.0, 0.98, 0.975, GARAGE,
        )

    # Side openings of the lower wing.
    for y in (-10.27, -7.64):
        kit_piece(
            "win_awning_low", LOW_WEST - 0.012, y, 1.03,
            west_yaw, 1.10, 1.0,
        )
    east("win_awning_low", LOW_EAST, -9.10, 1.02, 1.16)

    # East recess and the two independently sized shed wings.
    # The secondary door is on the south wall of the northeast
    # projection, directly above the surveyed east stair.
    kit_piece("door_half_glass", 4.96, NE_START - 0.012,
              0.34, 0.0, 1.0, 1.024)

    for y in (-3.41, -0.40, 1.62):
        east("win_slider", MID_OUT, y, 2.55, 0.91)

    east("win_picture_flank", NE_OUT, 8.10, 2.28, 0.92)
    east("win_awning_low", MID_OUT, -3.41, 0.54)
    east("win_awning_low", MID_OUT, -0.40, 0.54)
    east("win_awning_low", NE_OUT, 8.10, 0.54)

    # North elevation has a different bay rhythm.
    rear("win_slider", -4.17, 2.62, 0.90)
    rear("win_picture_flank", -0.88, 2.36, 0.94)
    rear("win_slider", 2.17, 2.62, 0.87)
    rear("win_slider", 5.42, 2.56, 0.97)
    for x in (-4.17, -0.87, 5.42):
        rear("win_awning_low", x, 0.53)

    # Low steps follow the two recorded stair footprints.
    house.box(-6.32, -6.045, 2.88, 4.58,
              -0.24, 0.155, "concrete", FOUNDATION, skip="d")
    house.box(-6.045, WEST + 0.015, 2.88, 4.58,
              -0.24, 0.315, "concrete", "#aaa79d", skip="dl")

    house.box(3.76, 6.17, 4.47, 4.86,
              -0.24, 0.155, "concrete", FOUNDATION, skip="d")
    house.box(3.76, 6.17, 4.86, NE_START + 0.01,
              -0.24, 0.315, "concrete", "#aaa79d", skip="df")

    if near:
        west("sconce", 4.53, 1.99)
        kit_piece("sconce", 5.76, NE_START - 0.017, 2.00)
        kit_piece("sconce", -0.71, LOW_SOUTH - 0.017, 2.10)

        # Modest foundation cap, interrupted at the west entrance.
        for a, d in ((-5.60, 3.08), (4.37, 10.84)):
            house.box(
                WEST - 0.045, WEST + 0.012, a, d,
                1.125, 1.185, "paint", TRIM,
                skip="r",
            )

        for x, a, d in (
            (MID_OUT, MID_START + 0.05, MID_END - 0.05),
            (NE_OUT, NE_START + 0.05, NORTH - 0.05),
        ):
            house.box(
                x - 0.012, x + 0.045, a, d,
                1.125, 1.185, "paint", TRIM,
                skip="l",
            )

        # Corner boards on exposed outside corners.
        for x, y, height in (
            (WEST, SOUTH, main_height(WEST)),
            (WEST, NORTH, main_height(WEST)),
            (MID_OUT, MID_START, 4.61),
            (MID_OUT, MID_END, 4.61),
            (NE_OUT, NE_START, 4.39),
            (NE_OUT, NORTH, 4.39),
        ):
            house.box(
                x - 0.057, x + 0.057, y - 0.057, y + 0.057,
                1.19, height - 0.14, "paint", TRIM,
                skip="du",
            )

        # Eave gutters sit below the roof edge rather than on top.
        def gutter(x, a, d, z):
            house.box(
                x - 0.055, x + 0.055, a, d,
                z - 0.165, z - 0.079,
                "metal", METAL,
            )

        gutter(WEST - 0.226, SOUTH - 0.14, NORTH + 0.17,
               main_height(WEST - 0.21))
        gutter(MID_OUT + 0.205, MID_START + 0.015,
               MID_END - 0.015, mid_h(MID_OUT + 0.19))
        gutter(NE_OUT + 0.205, NE_START + 0.015,
               NORTH + 0.16, ne_h(NE_OUT + 0.19))
        gutter(LOW_WEST - 0.195, LOW_SOUTH - 0.18,
               SOUTH - 0.02, low_height(LOW_WEST - 0.18))
        gutter(LOW_EAST + 0.195, LOW_SOUTH - 0.18,
               SOUTH - 0.02, low_height(LOW_EAST + 0.18))

        def downpipe(x, y, high, direction):
            wall_x = x + direction * 0.066
            roof_x = x + direction * 0.205
            route = [
                (roof_x, y, high - 0.12),
                (roof_x, y, high - 0.26),
                (wall_x, y, high - 0.44),
                (wall_x, y, 0.24),
                (x + direction * 0.23, y, 0.115),
            ]
            for a, d in zip(route, route[1:]):
                house.tube(
                    a, d, 0.037, n=8, slot="metal",
                    color=METAL, caps=False,
                )

        downpipe(WEST, 10.59, main_height(WEST - 0.21), -1)
        downpipe(WEST, -5.29, main_height(WEST - 0.21), -1)
        downpipe(MID_OUT, 2.58, mid_h(MID_OUT + 0.19), 1)
        downpipe(NE_OUT, 10.57, ne_h(NE_OUT + 0.19), 1)
        downpipe(LOW_WEST, -12.35,
                 low_height(LOW_WEST - 0.18), -1)

        # Narrow ridge caps on the two measured ridges.
        for x, a, d, z in (
            (MAIN_X, SOUTH - 0.155, NORTH + 0.185, MAIN_Z),
            (LOW_X, LOW_SOUTH - 0.195, SOUTH - 0.008, LOW_Z),
        ):
            house.tube(
                (x, a, z - 0.015), (x, d, z - 0.015),
                0.047, n=8, slot="roof_asphalt", color=ROOF,
            )

    # Transform from the roof-aligned construction frame back into
    # the exact local coordinate convention expected by landmark.py.
    m.add(house, yaw=ANGLE)
