"""toa-9809 — Amherst, view 22.

MEASURED
    Public building ring, two stories, circa 1900, south stairs.
    One longitudinal gable, ridge 10.39 m, pitch 33.38 degrees.
    Axis (-0.0142, 0.9999). Nominal eave 5.86 m.

FOUND
    records/buildings.json and records/roofs.json.
    Supplied MassGIS 2023 aerial and USGS 2015 comparison.
    The southern scan contains elevated returns beyond the walls.

INFERRED
    Continuous main roof over the stepped footprint.
    The south porch serves the principal entrance.
    Western setbacks are retained rather than filled.

MADE UP
    LOOKS UNPROVEN. Siding, colors, sash layout, door details,
    secondary entrance, porch construction and attic vents.
    No modeled trees, speculative dormer or chimney.
"""

import math

from mesh import Mesh


NAME = "Amherst stepped duplex"
IDS = ["toa-9809"]
SCHEME = 0

WALL = "#aaa99c"
WALL_ALT = "#a5a598"
TRIM = "#d7d4c7"
SASH = "#c8c7bb"
DOOR = "#495b57"
GLASS = "#35434a"
STONE = "#77766e"
ROOF = "#505153"
FASCIA = "#c0bfb3"
METAL = "#747975"
WOOD = "#80776a"

ANGLE = math.atan2(0.0142, 0.9999)
C = math.cos(ANGLE)
S = math.sin(ANGLE)

RIDGE = 10.39
RIDGE_U = 0.145  # Robust fit to the central and northern roof returns.
PITCH = math.tan(math.radians(33.38))
THICK = 0.16


def local(x, y):
    """Record XY to the nearly cardinal roof frame."""
    return C * x + S * y, -S * x + C * y


def world(u, v):
    return C * u - S * v, S * u + C * v


def height(u):
    return RIDGE - PITCH * abs(u - RIDGE_U)


def edges(ring):
    return zip(ring, ring[1:] + ring[:1])


def roof_outline(ring, distance):
    """Offset adjacent wall lines and intersect at each corner."""
    lines = []
    for (x, y), (xx, yy) in edges(ring):
        dx, dy = xx - x, yy - y
        length = math.hypot(dx, dy)
        dx, dy = dx / length, dy / length
        lines.append(
            (x + distance * dy, y - distance * dx, dx, dy)
        )

    result = []
    for i, (x, y, dx, dy) in enumerate(lines):
        a, b, ex, ey = lines[i - 1]
        den = dx * ey - dy * ex
        if abs(den) < 1e-7:
            result.append((x, y))
        else:
            t = ((a - x) * ey - (b - y) * ex) / den
            result.append((x + t * dx, y + t * dy))
    return result


def split_edge(a, b):
    """Insert the ridge intersection on a gable-end edge."""
    x, y = a
    xx, yy = b
    if (x - RIDGE_U) * (xx - RIDGE_U) < -1e-9:
        t = (RIDGE_U - x) / (xx - x)
        return [a, (RIDGE_U, y + t * (yy - y)), b]
    return [a, b]


def clip_half(ring, sign):
    """Clip a CCW outline to one roof plane."""
    result = []
    for a, b in edges(ring):
        da = sign * (a[0] - RIDGE_U)
        db = sign * (b[0] - RIDGE_U)
        if da >= -1e-8:
            result.append(a)
        if da * db < -1e-12:
            t = da / (da - db)
            result.append(
                (RIDGE_U, a[1] + (b[1] - a[1]) * t)
            )
    return result


def main_roof(mesh, ring):
    outline = roof_outline(ring, 0.27)

    for sign in (-1, 1):
        half = clip_half(outline, sign)
        upper = [(x, y, height(x)) for x, y in half]
        lower = [(x, y, height(x) - THICK) for x, y in half]

        mesh.poly(upper, "roof_asphalt", ROOF)
        mesh.poly(lower[::-1], "wood", FASCIA)

    for a, b in edges(outline):
        path = split_edge(a, b)
        for (x, y), (xx, yy) in zip(path, path[1:]):
            z, zz = height(x), height(xx)
            mesh.poly(
                [
                    (x, y, z - THICK),
                    (xx, yy, zz - THICK),
                    (xx, yy, zz),
                    (x, y, z),
                ],
                "paint",
                FASCIA,
            )


def wall_shell(mesh, ring):
    """Follow every surveyed corner, including short returns."""
    for i, (a, b) in enumerate(edges(ring)):
        x, y = a
        xx, yy = b

        mesh.poly(
            [
                (x, y, -1.20),
                (xx, yy, -1.20),
                (xx, yy, 0.43),
                (x, y, 0.43),
            ],
            "stone",
            STONE,
        )

        path = split_edge(a, b)
        for (u, v), (uu, vv) in zip(path, path[1:]):
            mesh.poly(
                [
                    (u, v, 0.43),
                    (uu, vv, 0.43),
                    (uu, vv, height(uu) - THICK),
                    (u, v, height(u) - THICK),
                ],
                "clapboard",
                WALL_ALT if i in (2, 4, 9) else WALL,
            )


def wall_frame(ring, edge):
    a = ring[edge]
    b = ring[(edge + 1) % len(ring)]
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = math.hypot(dx, dy)
    return a, math.atan2(dy, dx), length


def place(mesh, detail, a, yaw, t=0.0, z=0.0, outward=0.0):
    c, s = math.cos(yaw), math.sin(yaw)
    mesh.add(
        detail,
        at=(
            a[0] + t * c + outward * s,
            a[1] + t * s - outward * c,
            z,
        ),
        yaw=yaw,
    )


def kit_piece(pieces, name, a, yaw, t, z, sx=1.0, sz=1.0):
    u = a[0] + t * math.cos(yaw)
    v = a[1] + t * math.sin(yaw)
    x, y = world(u, v)
    pieces.append((name, x, y, z, yaw + ANGLE, sx, sz))


def far_window(mesh, width=0.86, h=1.55):
    w = width / 2
    mesh.poly(
        [
            (-w - 0.085, -0.025, -0.06),
            (w + 0.085, -0.025, -0.06),
            (w + 0.085, -0.025, h + 0.09),
            (-w - 0.085, -0.025, h + 0.09),
        ],
        "paint",
        TRIM,
    )
    mesh.poly(
        [
            (-w, -0.040, 0),
            (w, -0.040, 0),
            (w, -0.040, h),
            (-w, -0.040, h),
        ],
        "glass",
        GLASS,
    )
    mesh.poly(
        [
            (-w, -0.055, h / 2 - 0.025),
            (w, -0.055, h / 2 - 0.025),
            (w, -0.055, h / 2 + 0.025),
            (-w, -0.055, h / 2 + 0.025),
        ],
        "paint",
        SASH,
    )


def window(mesh, pieces, lod, frame, t, sill, scale=1.0):
    a, yaw, length = frame
    if not 0.54 * scale < t < length - 0.54 * scale:
        return

    if lod == 0:
        kit_piece(
            pieces, "win_dh_2x2", a, yaw, t, sill, scale, scale
        )
    else:
        detail = Mesh()
        far_window(detail, 0.86 * scale, 1.55 * scale)
        place(mesh, detail, a, yaw, t, sill)


def door(mesh, pieces, lod, frame, t, floor):
    a, yaw, _ = frame
    detail = Mesh()

    if lod == 0:
        kit_piece(
            pieces, "door_half_glass", a, yaw, t, floor
        )
        detail.box(
            -0.57, 0.57, -0.18, -0.006,
            -0.065, 0.014, "stone", "#918e81", skip="b"
        )
        detail.box(
            -0.62, 0.62, -0.105, -0.01,
            2.22, 2.285, "paint", TRIM, skip="b"
        )
    else:
        detail.poly(
            [
                (-0.56, -0.025, 0),
                (0.56, -0.025, 0),
                (0.56, -0.025, 2.18),
                (-0.56, -0.025, 2.18),
            ],
            "paint",
            TRIM,
        )
        detail.poly(
            [
                (-0.455, -0.045, 0),
                (0.455, -0.045, 0),
                (0.455, -0.045, 2.05),
                (-0.455, -0.045, 2.05),
            ],
            "paint",
            DOOR,
        )
        detail.poly(
            [
                (-0.33, -0.058, 1.07),
                (0.33, -0.058, 1.07),
                (0.33, -0.058, 1.91),
                (-0.33, -0.058, 1.91),
            ],
            "glass",
            GLASS,
        )

    place(mesh, detail, a, yaw, t, floor)


def corner_boards(mesh, ring):
    for a, b in edges(ring):
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = math.hypot(dx, dy)
        yaw = math.atan2(dy, dx)
        detail = Mesh()

        for start, end in ((0, 0.115), (length - 0.115, length)):
            z0 = height(a[0] + start * dx / length) - THICK
            z1 = height(a[0] + end * dx / length) - THICK
            detail.poly(
                [
                    (start, -0.031, 0.43),
                    (end, -0.031, 0.43),
                    (end, -0.031, z1),
                    (start, -0.031, z0),
                ],
                "paint",
                TRIM,
            )

        detail.box(
            0.015, length - 0.015, -0.045, -0.006,
            0.405, 0.495, "paint", FASCIA, skip="b"
        )
        place(mesh, detail, a, yaw)


def attic_vent(mesh, frame, t, lod):
    a, yaw, _ = frame
    detail = Mesh()

    detail.box(
        -0.37, 0.37, -0.055, -0.008,
        0.0, 0.79, "paint", TRIM, skip="b"
    )
    detail.poly(
        [
            (-0.285, -0.070, 0.08),
            (0.285, -0.070, 0.08),
            (0.285, -0.070, 0.71),
            (-0.285, -0.070, 0.71),
        ],
        "wood",
        "#454a45",
    )
    if lod == 0:
        for i in range(7):
            z = 0.11 + 0.084 * i
            detail.box(
                -0.285, 0.285, -0.098, -0.074,
                z, z + 0.036, "paint", FASCIA, skip="b"
            )
    place(mesh, detail, a, yaw, t, 8.01)


def porch(mesh, b, ring, lod):
    """Infer an entry canopy above the recorded stairs."""
    a, yaw, _ = wall_frame(ring, 5)
    c, s = math.cos(yaw), math.sin(yaw)
    points = [local(x, y) for x, y in b["stairs"][0]]

    def project(p):
        dx, dy = p[0] - a[0], p[1] - a[1]
        return dx * c + dy * s, -dx * s + dy * c

    points = [project(p) for p in points]
    left = min(p[0] for p in points)
    right = max(p[0] for p in points)
    depth = -min(p[1] for p in points) - 0.60  # Reserve the last 60 cm for the treads.
    center = (left + right) / 2
    detail = Mesh()

    detail.box(
        left, right, -depth, -0.012,
        0.26, 0.42, "wood", WOOD, skip="b"
    )

    for x in (left + 0.145, right - 0.145):
        detail.box(
            x - 0.13, x + 0.13,
            -depth + 0.02, -depth + 0.28,
            -0.56, 0.26, "stone", STONE, skip="du"
        )
        detail.box(
            x - 0.076, x + 0.076,
            -depth + 0.074, -depth + 0.226,
            0.42, 2.76, "paint", TRIM, skip="du"
        )

        if lod == 0:
            for z0, z1, w in (
                (0.425, 0.58, 0.108),
                (2.60, 2.68, 0.102),
                (2.68, 2.76, 0.125),
            ):
                detail.box(
                    x - w, x + w,
                    -depth + 0.15 - w,
                    -depth + 0.15 + w,
                    z0, z1, "paint", FASCIA,
                    skip="du"
                )

    detail.box(
        left, right, -depth + 0.045, -depth + 0.255,
        2.76, 2.94, "paint", TRIM, skip="du"
    )

    # Low shed roof, falling away from the south wall.
    x0, x1 = left - 0.15, right + 0.15
    y0, y1 = -depth - 0.16, -0.012
    z0, z1 = 3.02, 3.40
    profile = [
        (y0, z0 - 0.12),
        (y1, z1 - 0.12),
        (y1, z1),
        (y0, z0),
    ]
    detail.extrude(profile, x0, x1, "paint", FASCIA)
    detail.poly(
        [
            (x0, y0, z0 + 0.008),
            (x1, y0, z0 + 0.008),
            (x1, y1, z1 + 0.008),
            (x0, y1, z1 + 0.008),
        ],
        "roof_asphalt",
        ROOF,
    )

    # A modest two-tread approach centered on the entrance.
    for i in range(2):
        y_front = -depth - 0.60 + 0.30 * i
        detail.box(
            center - 0.61, center + 0.61,
            y_front, y_front + 0.30,
            -0.25, 0.14 * (i + 1),
            "concrete", "#929088", skip="db"
        )

    if lod == 0:
        for x in (left + 0.145, right - 0.145):
            for z in (0.58, 1.24):
                detail.box(
                    x - 0.038, x + 0.038,
                    -depth + 0.23, -0.045,
                    z, z + 0.065,
                    "paint", TRIM, skip="fb"
                )
            for j in range(1, 7):
                y = -depth + 0.23 + (
                    depth - 0.275
                ) * j / 7
                detail.box(
                    x - 0.018, x + 0.018,
                    y - 0.018, y + 0.018,
                    0.645, 1.24,
                    "paint", TRIM, skip="du"
                )

    place(mesh, detail, a, yaw)
    return center


def side_steps(mesh, frame, t):
    a, yaw, _ = frame
    detail = Mesh()

    for i, (front, back, top) in enumerate(
        ((-0.85, -0.55, 0.14), (-0.55, -0.25, 0.28),
         (-0.25, -0.01, 0.42))
    ):
        detail.box(
            -0.56, 0.56, front, back,
            -0.25, top, "stone", STONE, skip="db"
        )

    place(mesh, detail, a, yaw, t)


def downpipe(mesh, frame, t, top):
    a, yaw, _ = frame
    detail = Mesh()
    detail.tube(
        (0, -0.095, 0.23),
        (0, -0.095, top - 0.20),
        0.043, n=8, slot="metal", color=METAL
    )
    detail.tube(
        (0, -0.095, top - 0.20),
        (0, -0.24, top),
        0.043, n=8, slot="metal", color=METAL
    )
    detail.tube(
        (0, -0.095, 0.23),
        (0, -0.29, 0.13),
        0.043, n=8, slot="metal", color=METAL
    )
    place(mesh, detail, a, yaw, t)


def build(b, lod, m, pieces):
    ring = [local(x, y) for x, y in b["ring"]]
    shell = Mesh("duplex_local")

    wall_shell(shell, ring)
    main_roof(shell, ring)

    frames = [wall_frame(ring, i) for i in range(len(ring))]
    south = frames[5]
    east = frames[8]
    north = frames[9]
    west_north = frames[10]
    west_center = frames[2]
    west_south = frames[4]

    entrance = porch(shell, b, ring, lod)
    door(shell, pieces, lod, south, entrance, 0.42)

    # South front: paired sash to the left of the porch.
    for t in (1.28, 3.42):
        window(shell, pieces, lod, south, t, 1.01)
    for t in (1.28, 3.42, entrance):
        window(shell, pieces, lod, south, t, 4.02)

    # Continuous east wall with a wider central interval.
    for t in (1.42, 3.87, 6.27, 9.18, 11.42, 13.16):
        window(shell, pieces, lod, east, t, 4.02)
    for t in (1.42, 3.87, 6.27, 9.18, 12.18):
        window(shell, pieces, lod, east, t, 1.01)

    # Short southeastern return.
    window(shell, pieces, lod, frames[6], 1.12, 1.25, 0.78)
    window(shell, pieces, lod, frames[6], 1.12, 4.12, 0.78)

    # North gable: restrained, asymmetric lower openings.
    for t in (1.44, 4.12, 7.17, 10.13):
        window(shell, pieces, lod, north, t, 4.02)
    for t in (1.44, 4.12, 10.13):
        window(shell, pieces, lod, north, t, 1.01)
    window(shell, pieces, lod, north, 7.17, 1.37, 0.76)

    # Separate western wall runs follow the surveyed recesses.
    for t in (1.38, 3.89):
        window(shell, pieces, lod, west_north, t, 1.01)
        window(shell, pieces, lod, west_north, t, 4.02)

    for t in (0.94, 2.70):
        window(shell, pieces, lod, west_center, t, 4.02)
    window(shell, pieces, lod, west_center, 0.94, 1.01)
    door(shell, pieces, lod, west_center, 2.70, 0.42)
    side_steps(shell, west_center, 2.70)

    for t in (1.18, 3.38, 5.61):
        window(shell, pieces, lod, west_south, t, 4.02)
    for t in (1.18, 5.61):
        window(shell, pieces, lod, west_south, t, 1.01)
    window(shell, pieces, lod, west_south, 3.38, 1.33, 0.78)

    # Small attic louvers centered under the proposed ridge.
    for frame in (south, north):
        a, yaw, length = frame
        t = (RIDGE_U - a[0]) / math.cos(yaw)
        if 0.6 < t < length - 0.6:
            attic_vent(shell, frame, t, lod)

    if lod == 0:
        corner_boards(shell, ring)

        for frame, t in (
            (east, 0.30),
            (east, east[2] - 0.30),
            (west_north, 0.29),
            (west_south, west_south[2] - 0.29),
        ):
            a, yaw, _ = frame
            u = a[0] + t * math.cos(yaw)
            downpipe(shell, frame, t, height(u) - 0.27)

    # Everything above is authored in the roof-aligned frame.
    # Kit instances were already transformed into record space.
    m.add(shell, yaw=ANGLE)
