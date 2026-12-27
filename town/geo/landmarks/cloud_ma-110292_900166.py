"""Newton Lane Cape, court link and north workshop. Survey sections and record ring, designed joinery and finishes.
See out/research/ma-110292_900166.md for elevation evidence.
"""

from math import atan2, cos, sin, hypot, pi, radians
from mesh import Mesh

NAME = "cloud_ma-110292_900166"
IDS = ["ma-110292_900166"]
wall, trim, accent, roof = "#a3a59b", "#f5edd6", "#324959", "#646165"
siding = "wall_shingle"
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

    angle = radians(1.3)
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

    pitch(-10.61, -0.62, [(-9.83, 2.91), (-5.06, 6.8), (0.56, 2.17)], roof, joins="R")
    pitch(-6.54, -0.63, [(-10.81, 2.88), (-9.83, 2.91)], roof)
    pitch(
        -9.84,
        -4.7,
        [(-8.23, 3.16), (-5.4, 5.93), (-2.54, 3.14)],
        "#777675",
        True,
        joins="L",
    )
    pitch(-7.53, -1.87, [(-4.56, 6.25), (-1.39, 5.48)], roof, joins="LR")
    home.box(-7.49, -1.91, -1.54, -1.42, 2.5, 5.39, siding, wall)
    pitch(-8.39, -5.2, [(0.31, 2.27), (2.31, 2.11)], "#908c83")
    pitch(-5.62, 1.03, [(0.45, 2.26), (1.1, 2.17)], roof)
    pitch(
        -1.07, 5.39, [(-6.01, 3.02), (-2.07, 4.61), (1.13, 2.98)], "#92928b", joins="L"
    )
    pitch(
        -1.34,
        3.51,
        [(0.57, 2.81), (2.54, 3.82), (4.41, 2.88)],
        "#868682",
        True,
        joins="L",
    )
    pitch(0.56, 11.13, [(2.19, 3.06), (5.92, 4.98), (11.2, 2.67)], "#8e8b83", joins="L")
    stack(-5.1, -5.21, 7.5)
    # Trim the shed dormer with three small divided lights.
    for x in (-6.34, -4.71, -3.08):
        home.box(x - 0.56, x + 0.56, -1.4, -1.35, 4.04, 5.18, "paint", trim)
        home.box(x - 0.47, x + 0.47, -1.34, -1.32, 4.14, 5.08, "glass", "#344955")
        home.box(x - 0.026, x + 0.026, -1.31, -1.29, 4.14, 5.08, "paint", trim)
        home.box(x - 0.47, x + 0.47, -1.31, -1.29, 4.59, 4.64, "paint", trim)
        home.box(x - 0.62, x + 0.62, -1.46, -1.21, 4, 4.09, "wood", trim)
    # A small louvred vent in the off-centre peak
    home.box(-5.87, -4.97, -9.68, -9.51, 3.58, 4.53, "paint", trim)
    for j in range(7):
        home.box(
            -5.79, -5.05, -9.72, -9.67, 3.67 + j * 0.11, 3.74 + j * 0.11, "wood", accent
        )
    for x in (1.41, 2.55, 3.69, 4.83, 5.97, 7.11, 8.25, 9.39):
        home.extrude(
            [(2.8, 3.45), (5.42, 4.80), (5.42, 4.86), (2.8, 3.51)],
            x,
            x + 1.09,
            "metal_panel",
            "#364456",
        )
    elevation(0, *[(t, 0.79, 1.16, 1.17, "sash") for t in (2.14, 5.78, 8.72)])
    elevation(1, (1.54, 0.79, 1.13, 1, "sash"), (4.5, 0.79, 1.13, 1, "sash"))
    elevation(2)
    elevation(3, (1.45, 0.96, 1.55, 0.76, "sash"))
    elevation(4)
    elevation(5, (1.09, 0.74, 1, 0.96, "sash"))
    elevation(
        6,
        (1.54, 0.82, 1.13, 1.21, "sash"),
        (4.97, 3.46, 1.29, 1.42, "sash"),
        (4.31, 0.73, 1.13, 1.44, "sash"),
        (5.67, 0.73, 1.13, 1.44, "sash"),
        (8.34, 0.81, 1.03, 1.33, "sash"),
        pipe=9.52,
    )
    elevation(7, (1.27, 0.73, 1.13, 1.42, "sash"), (2.72, 0.73, 1.13, 1.42, "sash"))
    elevation(8)
    elevation(
        9,
        (1.28, 0.16, 1.03, 2.13, "entry"),
        (3.31, 0.82, 1.04, 1.32, "sash"),
        (4.58, 0.82, 1.04, 1.32, "sash"),
    )
    elevation(10, (2.41, 0.81, 1.47, 1.25, "sash"))
    elevation(
        11,
        (1.52, 0.12, 0.96, 2.11, "side"),
        (3.59, 0.84, 1.01, 1.34, "sash"),
        (4.85, 0.84, 1.01, 1.34, "sash"),
    )
    elevation(12, (2.27, 1.09, 1.82, 0.94, "sash"))
    elevation(13)
    elevation(14, (1.82, 0.89, 1.09, 1.11, "sash"))
    elevation(
        15,
        (2.05, 0.04, 2.75, 2.24, "garage"),
        (4.64, 0.07, 0.98, 2.07, "side"),
        (5.99, 1.1, 0.69, 0.98, "sash"),
        finish=("board_batten", "#838575"),
    )
    elevation(
        16,
        (2.32, 1.31, 1.15, 0.73, "sash"),
        (5.97, 1.31, 1.15, 0.73, "sash"),
        (4.06, 3.06, 0.71, 0.76, "sash"),
    )
    elevation(
        17,
        *[(t, 1.16, 1.13, 0.88, "sash") for t in (1.59, 4.41, 5.78, 8.56)],
        pipe=9.74
    )
    m.add(home, yaw=angle)
