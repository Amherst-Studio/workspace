"""
toa-9111 — angular branch-bank exterior.

MEASURED
Nine-corner record footprint, one storey, 7.9 m recorded height.
Three northeast-rising roof fits around 26.4 degrees and one
southwest-rising fit of 27.2 degrees.

FOUND
Public game building and roof records, supplied MassGIS 2023
aerial and supplied USGS 2015 roof comparison.

INFERRED
Principal roof direction follows the long parallel footprint edges.
The northeastern roof is a lower reverse-pitched wing.
The continuous primary plane reconciles three similar fitted sheds.

INVENTED
Brick finish, bronze frames, doors, glazing rhythm, sills and trim.
Ground-level appearance is unverified.
"""

import math
from mesh import Mesh

NAME = "codex_angular_branch_9111"
IDS = ["toa-9111"]

BRICK = "#8c6250"
BRICK_DARK = "#7b5445"
BRICK_LIGHT = "#946c57"
BASE = "#827d72"
STONE = "#aaa393"
FRAME = "#403e38"
FRAME_LIGHT = "#625e52"
GLASS = "#34464b"
GLASS_ALT = "#3d5053"
ROOF = "#676862"
ROOF_WING = "#70716a"
FASCIA = "#464843"
FLASH = "#77776e"
HANDLE = "#b4aa91"
REVEAL = "#594c40"

WALL_HEAD = 2.90
FOUNDATION = -1.20
PLINTH = 0.18
ROOF_EDGE = 0.145


def build(b, lod, m, pieces):
    if b["id"] != IDS[0]:
        raise ValueError("Unexpected building record")
    if b.get("protected"):
        raise ValueError("Protected building")

    ring = [tuple(map(float, p)) for p in b["ring"]]
    if len(ring) != 9 or b.get("holes"):
        raise ValueError("Unexpected footprint topology")

    # The normal to edge 2 points northeast. Using its measured
    # direction makes the crest coincide with the real long wall.
    ax = ring[3][0] - ring[2][0]
    ay = ring[3][1] - ring[2][1]
    length = math.hypot(ax, ay)
    nx, ny = ay / length, -ax / length

    def u(p):
        return nx * p[0] + ny * p[1]

    crest = u(ring[3])
    primary_pitch = math.tan(math.radians(26.4))
    wing_pitch = math.tan(math.radians(27.2))

    # Plane intercepts reconciled from the individual fitted
    # roof-part elevations in the footprint-aligned frame.
    def primary(p):
        return 6.40 + primary_pitch * u(p)

    def wing(p):
        return 7.41 - wing_pitch * u(p)

    # The crest runs from corner 3 to its intersection with edge 6.
    # This partitions the exact footprint without replacing the
    # irregular southeast notch with a rectangular approximation.
    a, c = ring[6], ring[7]
    t = (crest - u(a)) / (u(c) - u(a))
    if not 0.0 < t < 1.0:
        raise ValueError("Crest does not intersect edge 6")

    q = (
        a[0] + t * (c[0] - a[0]),
        a[1] + t * (c[1] - a[1]),
    )

    main_outline = [
        ring[0], ring[1], ring[2], ring[3], q, ring[7], ring[8]
    ]
    wing_outline = [ring[3], ring[4], ring[5], ring[6], q]

    def roof_plane(outline, height, colour):
        m.poly(
            [(x, y, height((x, y))) for x, y in outline],
            "roof_asphalt",
            colour,
        )

    roof_plane(main_outline, primary, ROOF)
    roof_plane(wing_outline, wing, ROOF_WING)

    def vertical(p, r, low_p, low_r, high_p, high_r, slot, colour):
        m.poly(
            [
                (p[0], p[1], low_p),
                (r[0], r[1], low_r),
                (r[0], r[1], high_r),
                (p[0], p[1], high_p),
            ],
            slot,
            colour,
        )

    # Exposed high wall between the main shed and the low wing.
    # The main roof boundary runs from corner 3 toward q.
    p = ring[3]
    vertical(
        p, q,
        wing(p), wing(q),
        primary(p) - ROOF_EDGE, primary(q) - ROOF_EDGE,
        "metal_panel", FRAME,
    )
    vertical(
        p, q,
        primary(p) - ROOF_EDGE, primary(q) - ROOF_EDGE,
        primary(p), primary(q),
        "metal", FASCIA,
    )

    # Exterior roof edges and upper wall infill. Edge 6 is split
    # at the real intersection so neither roof bridges the step.
    segments = [
        (0, ring[0], ring[1], primary),
        (1, ring[1], ring[2], primary),
        (2, ring[2], ring[3], primary),
        (3, ring[3], ring[4], wing),
        (4, ring[4], ring[5], wing),
        (5, ring[5], ring[6], wing),
        (6, ring[6], q, wing),
        (6, q, ring[7], primary),
        (7, ring[7], ring[8], primary),
        (8, ring[8], ring[0], primary),
    ]

    for index, p, r, height in segments:
        hp, hr = height(p), height(r)
        colour = BRICK_DARK if index in (0, 1, 5) else BRICK
        vertical(
            p, r, WALL_HEAD, WALL_HEAD,
            hp - ROOF_EDGE, hr - ROOF_EDGE,
            "brick", colour,
        )
        vertical(
            p, r,
            hp - ROOF_EDGE, hr - ROOF_EDGE,
            hp, hr, "metal", FASCIA,
        )

    # An opening is (centre along edge, width, sill, head, kind).
    # All distances are in metres in the local wall frame.
    # Exterior faces point toward negative local Y.
    def facade(index, openings):
        p = ring[index]
        r = ring[(index + 1) % len(ring)]
        dx, dy = r[0] - p[0], r[1] - p[1]
        span = math.hypot(dx, dy)
        yaw = math.atan2(dy, dx)
        w = Mesh("wall_%d" % index)
        wall_colour = (
            BRICK_DARK if index in (0, 1, 5)
            else BRICK_LIGHT if index == 8
            else BRICK
        )

        def face(x0, x1, z0, z1, slot, colour, y=0.0):
            if x1 - x0 < 0.001 or z1 - z0 < 0.001:
                return
            w.poly(
                [
                    (x0, y, z0),
                    (x1, y, z0),
                    (x1, y, z1),
                    (x0, y, z1),
                ],
                slot,
                colour,
            )

        def block(x0, x1, y0, y1, z0, z1, slot, colour, skip=""):
            if x1 <= x0 or y1 <= y0 or z1 <= z0:
                return
            w.box(x0, x1, y0, y1, z0, z1, slot, colour, skip=skip)

        def solid(x0, x1, z0, z1):
            if z0 < PLINTH:
                face(x0, x1, z0, min(z1, PLINTH), "concrete", BASE)
            if z1 > PLINTH:
                face(
                    x0, x1, max(z0, PLINTH), z1,
                    "brick", wall_colour,
                )

        def opening(x0, x1, bottom, top, kind, number):
            width = x1 - x0
            mid = (x0 + x1) * 0.5
            is_entry = kind == "entry"
            is_service = kind == "service"
            is_door = is_entry or is_service
            depth = 0.205 if is_entry else 0.145

            if lod:
                flat_colour = FRAME_LIGHT if is_service else GLASS
                flat_slot = "metal_panel" if is_service else "glass"
                face(x0, x1, bottom, top, flat_slot, flat_colour)
                if is_entry:
                    face(
                        mid - 0.035, mid + 0.035,
                        bottom, 2.15, "metal", FRAME, -0.016,
                    )
                if not is_service:
                    face(
                        x0, x1, 2.14, 2.205,
                        "metal", FRAME, -0.018,
                    )
                return

            # Real recess with inward-facing jambs, soffit and sill.
            w.poly(
                [
                    (x0, 0, bottom), (x0, depth, bottom),
                    (x0, depth, top), (x0, 0, top),
                ],
                "brick", REVEAL,
            )
            w.poly(
                [
                    (x1, depth, bottom), (x1, 0, bottom),
                    (x1, 0, top), (x1, depth, top),
                ],
                "brick", REVEAL,
            )
            w.poly(
                [
                    (x0, 0, top), (x0, depth, top),
                    (x1, depth, top), (x1, 0, top),
                ],
                "metal", FRAME,
            )
            w.poly(
                [
                    (x0, 0, bottom), (x1, 0, bottom),
                    (x1, depth, bottom), (x0, depth, bottom),
                ],
                "concrete", STONE,
            )

            if is_service:
                face(
                    x0, x1, bottom, top,
                    "metal_panel", FRAME_LIGHT, depth,
                )
            else:
                face(
                    x0, x1, bottom, top, "glass",
                    GLASS_ALT if number % 2 else GLASS, depth,
                )

            front = depth - 0.090
            back = depth - 0.012
            jamb = 0.062

            for x in (x0, x1 - jamb):
                block(
                    x, x + jamb, front, back,
                    bottom, top, "metal", FRAME, "bd",
                )

            block(
                x0 + jamb, x1 - jamb, front, back,
                top - 0.072, top, "metal", FRAME, "blr",
            )

            if not is_door:
                block(
                    x0 + jamb, x1 - jamb, front, back,
                    bottom, bottom + 0.060,
                    "metal", FRAME, "blr",
                )
                block(
                    x0 - 0.045, x1 + 0.045, -0.095, depth - 0.005,
                    bottom - 0.085, bottom - 0.008,
                    "concrete", STONE, "b",
                )

            if is_service:
                block(
                    x0 + 0.09, x1 - 0.09, depth - 0.038, depth - 0.009,
                    bottom + 0.13, bottom + 0.32,
                    "metal", FLASH, "b",
                )
                block(
                    x1 - 0.20, x1 - 0.145, depth - 0.105, depth - 0.04,
                    0.92, 1.095, "metal", HANDLE, "b",
                )
                block(
                    x0, x1, -0.055, depth,
                    bottom - 0.045, bottom - 0.006,
                    "concrete", STONE, "b",
                )
                return

            transom = 2.15
            if top > transom + 0.15:
                block(
                    x0 + jamb, x1 - jamb, front, back,
                    transom, transom + 0.063,
                    "metal", FRAME, "blr",
                )

            if is_entry:
                block(
                    mid - 0.036, mid + 0.036, front - 0.012, back,
                    bottom, transom, "metal", FRAME_LIGHT, "bdu",
                )
                block(
                    mid - 0.025, mid + 0.025, front, back,
                    transom + 0.063, top - 0.072,
                    "metal", FRAME, "bdu",
                )

                for left, right, direction in (
                    (x0 + jamb, mid - 0.036, 1),
                    (mid + 0.036, x1 - jamb, -1),
                ):
                    block(
                        left, right, front + 0.008, back,
                        bottom + 0.025, bottom + 0.225,
                        "metal", FRAME_LIGHT, "blr",
                    )
                    block(
                        left + 0.045, right - 0.045,
                        front - 0.004, front + 0.006,
                        bottom + 0.055, bottom + 0.165,
                        "metal", FLASH, "b",
                    )
                    block(
                        left, right, front + 0.008, back,
                        transom - 0.085, transom - 0.008,
                        "metal", FRAME_LIGHT, "blr",
                    )

                    hx = right - 0.105 if direction == 1 else left + 0.105
                    for z in (0.86, 1.26):
                        w.tube(
                            (hx, front - 0.075, z),
                            (hx, depth - 0.008, z),
                            0.018, n=8, slot="metal", color=HANDLE,
                        )
                    w.tube(
                        (hx, front - 0.075, 0.86),
                        (hx, front - 0.075, 1.26),
                        0.021, n=8, slot="metal", color=HANDLE,
                    )

                block(
                    x0 - 0.025, x1 + 0.025, -0.10, depth - 0.005,
                    bottom - 0.055, bottom - 0.006,
                    "metal", FLASH, "b",
                )
            else:
                lights = 3 if width > 2.30 else 2 if width > 1.40 else 1
                for j in range(1, lights):
                    x = x0 + width * j / lights
                    block(
                        x - 0.026, x + 0.026, front + 0.008, back,
                        bottom + 0.060, transom,
                        "metal", FRAME, "bdu",
                    )
                    if top > transom + 0.22:
                        block(
                            x - 0.022, x + 0.022,
                            front + 0.008, back,
                            transom + 0.063, top - 0.072,
                            "metal", FRAME, "bdu",
                        )

            # Modest projecting lintel gives the opening a shadow line.
            block(
                x0 - 0.055, x1 + 0.055, -0.047, -0.006,
                top + 0.012, top + 0.088,
                "concrete", STONE, "b",
            )

        previous = 0.0
        for number, (centre, width, bottom, top, kind) in enumerate(
            sorted(openings)
        ):
            x0, x1 = centre - width * 0.5, centre + width * 0.5
            if x0 < previous or x1 > span or top > WALL_HEAD:
                raise ValueError("Opening outside wall %d" % index)

            solid(previous, x0, FOUNDATION, WALL_HEAD)
            solid(x0, x1, FOUNDATION, bottom)
            solid(x0, x1, top, WALL_HEAD)
            opening(x0, x1, bottom, top, kind, number)
            previous = x1

        solid(previous, span, FOUNDATION, WALL_HEAD)

        if not lod:
            # A restrained continuous trim line below the sloping infill.
            block(
                0.025, span - 0.025, -0.038, -0.006,
                2.805, 2.865, "metal", FRAME_LIGHT, "b",
            )

        m.add(w, (p[0], p[1], 0.0), yaw=yaw)

    # Southeast notch. A plain service leaf is kept separate from
    # the public double entrance on the south parking-facing edge.
    facade(0, [
        (2.05, 1.02, 0.055, 2.19, "service"),
    ])
    facade(1, [
        (2.25, 1.48, 1.02, 2.57, "window"),
    ])

    # Tall main shed edge with a deliberately solid upper wall.
    facade(2, [
        (1.75, 1.64, 0.82, 2.61, "window"),
        (5.48, 2.42, 0.70, 2.61, "window"),
        (9.25, 1.64, 0.82, 2.61, "window"),
    ])

    # Short return into the reverse-pitched wing.
    facade(3, [
        (2.62, 2.52, 0.65, 2.62, "window"),
    ])

    # Record-designated street edge.
    facade(4, [
        (1.84, 2.36, 0.54, 2.65, "window"),
        (5.12, 2.36, 0.54, 2.65, "window"),
    ])

    # Quieter north end.
    facade(5, [
        (2.53, 1.65, 0.96, 2.56, "window"),
    ])

    facade(6, [
        (2.00, 1.42, 0.94, 2.57, "window"),
        (5.32, 1.42, 0.94, 2.57, "window"),
        (8.78, 1.80, 0.80, 2.57, "window"),
    ])

    # Long low-eave side.
    facade(7, [
        (1.92, 2.30, 0.72, 2.60, "window"),
        (5.08, 2.30, 0.72, 2.60, "window"),
        (8.24, 2.30, 0.72, 2.60, "window"),
        (11.17, 1.40, 0.90, 2.60, "window"),
    ])

    # Public entry facing the paved south side.
    facade(8, [
        (1.27, 1.48, 0.55, 2.65, "window"),
        (3.35, 1.96, 0.055, 2.65, "entry"),
        (5.43, 1.48, 0.55, 2.65, "window"),
    ])

    if not lod:
        # Thin coping on the exposed crest, supported by the roof step.
        # Keep the roof profile itself unchanged.
        start, end = ring[3], q
        vx, vy = end[0] - start[0], end[1] - start[1]
        run = math.hypot(vx, vy)
        yaw = math.atan2(vy, vx)

        coping = Mesh("crest_flashing")
        z = primary(start)
        coping.box(
            0.0, run, -0.055, 0.055,
            z + 0.008, z + 0.050,
            "metal", FLASH, skip="d",
        )
        coping.box(
            0.0, run, -0.060, -0.042,
            z - 0.095, z + 0.008,
            "metal", FASCIA, skip="bu",
        )
        m.add(coping, (start[0], start[1], 0.0), yaw=yaw)
