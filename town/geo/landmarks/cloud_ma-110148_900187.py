"""East-facing postwar Cape with twin dormers and low west utility wing. Survey sections and record ring, designed joinery and finishes.
See out/research/ma-110148_900187.md for elevation evidence.
"""

from math import atan2, cos, sin, hypot, pi, radians
from mesh import Mesh

NAME = "cloud_ma-110148_900187"
IDS = ["ma-110148_900187"]
wall, trim, accent, roof = "#b3997a", "#f1e9d9", "#225455", "#686866"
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

    angle = radians(7.77)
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

    pitch(-6.01, 6.13, [(2.33, 5.63), (6.85, 7.05), (11.62, 3.16)], roof, True)
    home.poly(
        [(2.57, 2.33, 2), (2.57, -3.56, 2), (2.57, -3.56, 5.65), (2.57, 2.33, 5.65)],
        siding,
        wall,
    )
    pitch(-9.18, -5.71, [(4.78, 3.14), (6.93, 4.84), (9.48, 3.01)], "#76736e", True)
    pitch(
        -10.62, 2.88, [(-3.82, 3.41), (-1.24, 4.86), (6.29, 2.02)], "#81817e", joins="R"
    )
    pitch(
        -3.12, 3.56, [(-14.73, 2.34), (-9.77, 3.23)], "#a39d90", True, slot="roof_seam"
    )
    home.poly(
        [
            (-10.2, 3.31, 2.3),
            (-10.2, -2.89, 2.3),
            (-10.2, -2.89, 3.81),
            (-10.2, -1.24, 4.81),
            (-10.2, 3.31, 3.09),
        ],
        "clapboard",
        "#9eaa9f",
    )
    home.poly(
        [
            (4.96, -5.66, 2),
            (9.24, -5.66, 2),
            (9.24, -5.66, 5.05),
            (6.85, -5.66, 6.97),
            (4.96, -5.66, 6.37),
        ],
        siding,
        wall,
    )
    home.box(6.38, 7.32, -5.77, -5.64, 5.09, 6.09, "paint", trim)
    for j in range(8):
        home.box(
            6.46, 7.24, -5.8, -5.75, 5.18 + j * 0.109, 5.24 + j * 0.109, "wood", accent
        )
    stack(-5.39, -1.43, 5.59)
    # Two road dormers, with a low cheek and paired barge boards
    for y in (-3.43, 2.89):
        pitch(7.32, 10.59, [(y - 1.04, 5.66), (y, 6.61), (y + 1.04, 5.66)], "#615f5c")
        home.box(7.94, 10.39, y - 0.88, y + 0.88, 3.99, 5.72, siding, wall)
        home.poly(
            [(10.39, y - 0.88, 5.71), (10.39, y + 0.88, 5.71), (10.39, y, 6.53)],
            siding,
            wall,
        )
        home.box(10.38, 10.47, y - 0.52, y + 0.52, 4.45, 5.71, "paint", trim)
        home.box(10.46, 10.49, y - 0.42, y + 0.42, 4.55, 5.61, "glass", "#384e56")
        home.box(10.48, 10.53, y - 0.44, y + 0.44, 5.06, 5.11, "wood", trim)
    for x in (-9.54, -8.35, -7.16, -5.97, -4.78, -3.59):
        home.extrude(
            [(-3.51, 3.65), (-1.78, 4.62), (-1.78, 4.68), (-3.51, 3.71)],
            x,
            x + 1.13,
            "metal_panel",
            "#404d59",
        )
    elevation(0)
    elevation(1, (1.32, 0.87, 1.15, 1.39, "sash"), (1.32, 3.6, 0.99, 1.16, "sash"))
    elevation(2, (1.38, 1.12, 0.91, 1.12, "sash"), (1.38, 3.6, 0.91, 1.12, "sash"))
    elevation(3, (1.41, 0.1, 0.96, 2.07, "side"))
    elevation(4, (2.18, 0.93, 1.27, 0.97, "sash"))
    utility = ("clapboard", "#9eaa9f")
    elevation(
        5,
        *[(t, 0.91, 1.17, 0.82, "sash") for t in (1.31, 3.93, 5.29, 8.12)],
        finish=utility
    )
    elevation(6, (1.34, 1, 1.14, 0.91, "sash"), finish=utility)
    elevation(
        7,
        (1.19, 0.95, 1.15, 1.11, "sash"),
        (3.09, 0.95, 1.15, 1.11, "sash"),
        finish=utility,
    )
    elevation(
        8,
        (1.67, 1.15, 1.36, 0.76, "sash"),
        (4.54, 1.15, 1.36, 0.76, "sash"),
        finish=utility,
    )
    elevation(9, (2, 0.98, 1.66, 1.04, "sash"), finish=utility)
    elevation(10)
    elevation(
        11,
        *[
            (t, 0.81, 1.09, 1.36, "sash")
            for t in (1.33, 2.65, 3.97, 7.42, 10.32, 11.64)
        ],
        pipe=0.34,
        finish=utility
    )
    elevation(12, (0.97, 1.14, 0.78, 1.18, "sash"))
    elevation(13, (1.31, 0.96, 1.09, 1.21, "sash"), (1.31, 3.75, 0.97, 1.34, "sash"))
    elevation(14, (1.8, 1.16, 1.21, 1.01, "sash"))
    elevation(
        15,
        (1.38, 0.91, 1.14, 1.31, "sash"),
        (2.8, 0.91, 1.14, 1.31, "sash"),
        (2.11, 2.91, 0.73, 0.89, "sash"),
    )
    elevation(16, (1.6, 0.94, 1.22, 1.25, "sash"))
    elevation(17, (1.08, 0.85, 0.95, 1.32, "sash"))
    elevation(
        18,
        (5.83, 0.26, 1.04, 2.13, "entry"),
        *[(t, 0.76, 1.04, 1.55, "shutter") for t in (1.45, 3.35, 8.17, 10.1)],
        pipe=11.41
    )
    home.box(11.37, 11.92, -0.91, 1, 2.57, 2.71, "paint", trim)
    elevation(
        19,
        *[(t, 0.92, 1.16, 1.29, "sash") for t in (1.44, 3.18, 4.93)],
        (3.89, 3.71, 1.29, 1.51, "sash")
    )
    m.add(home, yaw=angle)
