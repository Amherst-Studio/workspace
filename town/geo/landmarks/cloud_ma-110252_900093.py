"""Middle Street, long blue house with stepped east roofs. Survey sections and record ring, designed joinery and finishes.
See out/research/ma-110252_900093.md for elevation evidence.
"""

from math import atan2, cos, sin, hypot, pi, radians
from mesh import Mesh

NAME = "cloud_ma-110252_900093"
IDS = ["ma-110252_900093"]
wall, trim, accent, roof = "#97b2be", "#f5f1df", "#573833", "#77767a"
siding = "clapboard"
lights = 2


def build(b, lod, m, pieces):
    home = Mesh()
    rooflines = []

    def pitch(start, end, section, color, across=False, slot="roof_asphalt", joins=""):
        # Stations run along the ridge. Cross sections are (north,height)
        # or (east,height) for the perpendicular returns.
        skin = Mesh()
        path = [(-u if across else u, z) for u, z in section]
        path.sort()
        for (a, h), (c, k) in zip(path, path[1:]):
            skin.extrude(
                [(a, h - 0.15), (c, k - 0.15), (c, k), (a, h)],
                start,
                end,
                slot,
                color,
                caps=False,
            )
            for x, sign in [(start, -1), (end, 1)]:
                p = [(x, a, h - 0.15), (x, c, k - 0.15), (x, c, k), (x, a, h)]
                skin.poly(p[::sign], "paint", trim)
                if ("L" if sign < 0 else "R") in joins:
                    d = x - sign * 0.26
                    skin.poly(
                        [(d, a, 1), (d, c, 1), (d, c, k - 0.12), (d, a, h - 0.12)][
                            ::sign
                        ],
                        siding,
                        wall,
                    )
        home.add(skin, yaw=pi / 2 if across else 0)
        rooflines.append((start, end, section, across))

    def cornice(x, y):
        high = 0
        for start, end, section, across in rooflines:
            u, v = (y, x) if across else (x, y)
            if start <= u <= end:
                for (a, h), (c, k) in zip(section, section[1:]):
                    if a <= v <= c:
                        high = max(high, h + (k - h) * (v - a) / (c - a))
        assert high > 1.8, (x, y)
        return high - 0.065

    def stack(x, y, z):
        home.box(x - 0.38, x + 0.38, y - 0.32, y + 0.32, z - 2, z, "brick", "#914f3e")
        home.box(
            x - 0.44, x + 0.44, y - 0.38, y + 0.38, z, z + 0.14, "stone", "#978778"
        )

    angle = radians(6.86)
    ring = [
        (x * cos(angle) + y * sin(angle), y * cos(angle) - x * sin(angle))
        for x, y in b["ring"]
    ]

    # Each elevation starts at the corresponding record vertex.
    # Bays are (centre, sill, width, height, treatment) in metres.
    def elevation(edge, *bays, finish=None, pipe=None):
        x, y = ring[edge]
        dx, dy = ring[(edge + 1) % len(ring)]
        dx -= x
        dy -= y
        length = hypot(dx, dy)
        face = Mesh()

        def top(t):
            return cornice(x + t * dx / length, y + t * dy / length)

        def panel(l, r, z, h, k):
            if min(h, k) < z - 0.02:
                raise ValueError((edge, l, r, z, h, k))
            if max(h, k) > z + 0.001:
                face.poly(
                    [(l, 0, z), (r, 0, z), (r, 0, k), (l, 0, h)],
                    *(finish or (siding, wall))
                )

        cuts = {0, length}
        holes = []
        for t, z, w, h, kind in bays:
            l, r = t - w / 2, t + w / 2
            assert l > 0.02 and r < length - 0.02, (edge, l, r, length)
            cuts.update([l, r])
            holes.append((l, r, z, z + h))
            door = kind in ("entry", "side", "porch", "garage")

            def bar(a, b, c, d, depth=0.085, color=trim, slot="paint", back=0.015):
                if lod and not door:
                    face.poly(
                        [
                            (a, -depth, c),
                            (b, -depth, c),
                            (b, -depth, d),
                            (a, -depth, d),
                        ],
                        slot,
                        color,
                    )
                else:
                    face.box(a, b, -depth, back, c, d, slot, color)

            bar(
                l,
                r,
                z,
                z + h,
                -0.095 if not lod else 0.01,
                accent if door else "#374e5a",
                "wood" if door else "glass",
                0.12,
            )
            if lod and kind != "porch":
                continue
            for e in (l, r):
                bar(e - 0.052, e + 0.052, z - 0.028, z + h + 0.05, back=0.115)
            bar(l - 0.075, r + 0.075, z + h - 0.03, z + h + 0.105, 0.112, back=0.11)
            bar(
                l - 0.095,
                r + 0.095,
                z - 0.07,
                z + 0.025,
                0.156,
                trim if not door else "#918579",
                back=0.11,
            )
            if kind == "garage":
                for i in range(1, 5):
                    bar(
                        l + 0.06,
                        r - 0.06,
                        z + h * i / 5,
                        z + h * i / 5 + 0.032,
                        -0.065,
                        trim,
                        back=0.105,
                    )
                for i in range(4):
                    a = l + 0.13 + i * (w - 0.14) / 4
                    bar(
                        a,
                        a + w / 4 - 0.2,
                        z + h - 0.77,
                        z + h - 0.49,
                        -0.052,
                        "#334857",
                        "glass",
                        0.1,
                    )
            elif door:
                bar(
                    l + 0.17,
                    r - 0.17,
                    z + 1.13,
                    z + 1.89,
                    -0.04,
                    "#425967",
                    "glass",
                    0.1,
                )
                for a in (l + 0.15, t + 0.044):
                    bar(a, a + w * 0.29, z + 0.19, z + 0.94, -0.05, accent, "wood", 0.1)
                bar(
                    r - 0.18,
                    r - 0.115,
                    z + 0.92,
                    z + 1.09,
                    0.035,
                    "#bc914f",
                    "metal",
                    0.1,
                )
                bar(r + 0.32, r + 0.46, z + 1.64, z + 1.93, 0.18, "#493e33", "metal")
                bar(
                    r + 0.335,
                    r + 0.445,
                    z + 1.69,
                    z + 1.88,
                    0.20,
                    "#ffe1a0",
                    "lit_glass",
                    -0.17,
                )
                span = 1.42 if kind == "porch" else 0.81
                depth = 1.27 if kind == "porch" else 0.67
                face.box(
                    t - span,
                    t + span,
                    -depth,
                    -0.01,
                    -0.85,
                    z - 0.045,
                    "stone",
                    "#a69d8f",
                )
                if z > 0.14:
                    face.box(
                        t - 0.76,
                        t + 0.76,
                        -depth - 0.32,
                        -depth,
                        -0.73,
                        z - 0.20,
                        "stone",
                        "#978e82",
                    )
                if kind == "porch":
                    face.box(
                        t - 1.56,
                        t + 1.56,
                        -1.43,
                        0.03,
                        z + 2.34,
                        z + 2.5,
                        "paint",
                        trim,
                    )
                    face.extrude(
                        [
                            (-1.46, z + 2.5),
                            (0.09, z + 2.5),
                            (0.09, z + 2.96),
                            (-1.46, z + 2.56),
                        ],
                        t - 1.61,
                        t + 1.61,
                        "roof_seam",
                        roof,
                    )
                    for u in (t - 1.23, t + 1.23):
                        face.box(
                            u - 0.073,
                            u + 0.073,
                            -1.19,
                            -1.04,
                            z + 0.05,
                            z + 2.34,
                            "wood",
                            trim,
                        )
                        for f in (z - 0.044, z + 2.18):
                            face.box(
                                u - 0.115,
                                u + 0.115,
                                -1.23,
                                -1,
                                f,
                                f + 0.15,
                                "wood",
                                trim,
                            )
            else:
                bar(
                    l + 0.038,
                    r - 0.038,
                    z + h * 0.49,
                    z + h * 0.49 + 0.05,
                    -0.024,
                    back=0.091,
                )
                for i in range(1, lights):
                    u = l + w * i / lights
                    bar(
                        u - 0.014, u + 0.014, z + 0.02, z + h - 0.03, -0.055, back=0.085
                    )
                if kind == "shutter":
                    for a in (l - 0.34, r + 0.077):
                        bar(a, a + 0.263, z, z + h, 0.057, accent, "wood", 0.025)
                        for i in range(1, 10):
                            bar(
                                a + 0.02,
                                a + 0.243,
                                z + h * i / 10,
                                z + h * i / 10 + 0.021,
                                0.075,
                                accent,
                                "wood",
                                -0.05,
                            )
        face.poly(
            [(0, 0, -1.2), (length, 0, -1.2), (length, 0, 0.015), (0, 0, 0.015)],
            "stone",
            "#91877d",
        )
        cuts = sorted(cuts)
        for a, c in zip(cuts, cuts[1:]):
            z = 0.015
            for low, high in sorted(
                (u, v) for l, r, u, v in holes if l <= a and c <= r
            ):
                panel(a, c, z, low, low)
                z = high
            # Keep the rake on the measured roof, including intersecting pitches.
            n = max(1, round((c - a) / 0.22))
            stations = [a + (c - a) * i / n for i in range(n + 1)]
            line = []
            for t in stations:
                h = top(t)
                if len(line) > 1:
                    u, v = line[-2]
                    p, q = line[-1]
                    if abs((q - v) * (t - p) - (h - q) * (p - u)) < 1e-6:
                        line.pop()
                line.append((t, h))
            for (l, h), (r, k) in zip(line, line[1:]):
                panel(l, r, z, h, k)
        if not lod:
            for u in (0, length - 0.105):
                face.box(
                    u,
                    u + 0.105,
                    -0.041,
                    0.011,
                    0.02,
                    min(top(u), top(u + 0.105)) - 0.04,
                    "paint",
                    trim,
                    skip="dulr",
                )
            if pipe is not None:
                face.tube(
                    (pipe, -0.082, 0.12),
                    (pipe, -0.082, top(pipe) - 0.065),
                    0.049,
                    n=8,
                    slot="metal",
                    color=trim,
                )
        home.add(face, (x, y, 0), atan2(dy, dx))

    pitch(
        -17.62,
        -7.01,
        [(-5.68, 6.32), (-1.69, 9.21), (3.42, 6.12)],
        "#878683",
        joins="R",
    )
    pitch(-7.38, 3.19, [(-2.73, 6.46), (-0.69, 8.27), (3.46, 5.94)], roof, joins="R")
    pitch(0.38, 3.52, [(3.14, 5.97), (5.6, 5.34)], roof)
    pitch(3.06, 3.51, [(3.4, 5.98), (4.46, 5.61)], roof)
    pitch(
        2.95, 12.12, [(-4.2, 3.15), (-0.41, 5.61), (4.49, 2.62)], "#787874", joins="R"
    )
    pitch(
        11.86,
        18.91,
        [(-2.55, 3.28), (-1.13, 4.3), (4.48, 2.18)],
        "#56746b",
        slot="roof_seam",
    )
    stack(-12.85, -1.43, 10.08)
    # A wide porch roof on the recessed south wall
    home.extrude(
        [(-4.33, 2.88), (-2.46, 3.38), (-2.46, 3.55), (-4.33, 3.05)],
        -6.79,
        2.79,
        "roof_seam",
        "#747974",
    )
    home.box(-6.68, 2.71, -4.18, -2.47, -0.8, 0.205, "wood", "#9d8970")
    home.box(-6.71, 2.74, -4.2, -4.04, 2.71, 2.97, "paint", trim)
    for u in (-6.49, -3.27, 0.22, 2.53):
        home.box(u - 0.082, u + 0.082, -4.16, -4, 0.204, 2.72, "wood", trim)
        home.box(u - 0.136, u + 0.136, -4.21, -3.95, 0.19, 0.51, "paint", trim)
    for a, c in [(-6.42, -3.34), (0.29, 2.46)]:
        home.box(a, c, -4.135, -4.02, 1.01, 1.09, "wood", trim)
        if not lod:
            for j in range(1, 14):
                x = a + (c - a) * j / 14
                home.box(x - 0.022, x + 0.022, -4.1, -4.05, 0.204, 1.02, "wood", trim)
    home.box(-2.62, -0.4, -4.56, -4.18, -0.72, 0.073, "stone", "#898379")
    elevation(0, (1.15, 2.34, 0.8, 1.3, "sash"))
    elevation(
        1,
        *[
            (t, z, 1.01, 1.49, "sash")
            for t in (1.66, 4.43, 5.77, 9.3, 12.65, 16.2)
            for z in (0.91, 3.83)
        ],
        pipe=7.4
    )
    elevation(
        2,
        *[
            (t, z, 1.06, 1.56, "shutter")
            for t in (1.62, 4.28, 7.02)
            for z in (0.84, 3.81)
        ],
        (4.67, 6.65, 0.85, 1.19, "sash")
    )
    elevation(
        3,
        *[
            (t, z, 1.13, 1.53, "sash")
            for t in (1.53, 2.91, 6.57, 8.06)
            for z in (0.85, 3.8)
        ],
        pipe=0.28
    )
    elevation(4, (1.46, 1.16, 0.93, 1.12, "sash"), (1.46, 3.85, 0.93, 1.33, "sash"))
    elevation(
        5,
        (5.68, 0.26, 1.06, 2.16, "entry"),
        *[(t, 0.97, 1, 1.41, "sash") for t in (1.63, 2.91, 8.04, 9.32)],
        *[(t, 3.98, 1, 1.46, "sash") for t in (2.19, 5.04, 6.32, 8.74)]
    )
    elevation(6)
    elevation(
        7,
        (1.97, 0.035, 2.94, 2.32, "garage"),
        (5.61, 0.035, 2.94, 2.32, "garage"),
        finish=("board_batten", "#758b95"),
    )
    elevation(8, (0.94, 1.21, 0.71, 0.86, "sash"))
    elevation(
        9,
        (1.31, 0.12, 1, 2.05, "side"),
        (3.66, 0.89, 1.05, 1.28, "sash"),
        (5.02, 0.89, 1.05, 1.28, "sash"),
    )
    elevation(
        10,
        (1.57, 1.2, 1.48, 0.9, "sash"),
        (4.66, 1.2, 1.48, 0.9, "sash"),
        finish=("board_batten", "#758b95"),
    )
    elevation(
        11,
        *[(t, 0.79, 1.13, 1.07, "sash") for t in (1.63, 4.75, 8.26, 10.55, 12.04)],
        pipe=6.17
    )
    elevation(12)
    elevation(13, (1.32, 2.65, 1.1, 1.68, "sash"))
    m.add(home, yaw=angle)
