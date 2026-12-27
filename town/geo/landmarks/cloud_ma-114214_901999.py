"""Court apartments, 1987. Two measured shallow pitches and a projecting cross-gable.
Designed brick common entrance, sheltered individual doors and service elevation."""

from math import atan2, hypot, pi
from mesh import Mesh

NAME = "cloud_ma-114214_901999"
IDS = ["ma-114214_901999"]
SEAT = {IDS[0]: 0}
GLASS = ("#354d59", "#465f68", "#314551", "#556974")
TRIM = "#f1e5cc"
DOOR = "#425d53"
RED = "#975945"
SHINGLE = "#636364"
BASE = "#928e82"
IRON = "#384143"


def build(b, lod, m, pieces):
    r = b["ring"]

    def wall(edge, height, openings, finish, shade, detail=None):
        """Cut the elevation into piers and spandrels. Distances run CCW."""
        a = r[edge]
        end = r[(edge + 1) % len(r)]
        dx, dy = end[0] - a[0], end[1] - a[1]
        length = hypot(dx, dy)
        w = Mesh()
        box = w.box

        def panel(x, X, z, Z, slot, color, y=0):
            w.poly([(x, y, z), (X, y, z), (X, y, Z), (x, y, Z)], slot, color)

        def pier(x, X):
            panel(x, X, -1.2, 0.23, "concrete", BASE)
            panel(x, X, 0.23, height, finish, shade)

        last = 0
        for j, (c, width, sill, head, n) in enumerate(openings):
            l, h = c - width / 2, c + width / 2
            assert last < l < h < length
            pier(last, l)
            last = h
            door = sill < 0.2
            panel(l, h, -1.2, min(sill, 0.23), "concrete", BASE)
            if not door:
                panel(l, h, 0.23, sill, finish, shade)
            panel(l, h, head, height, finish, shade)
            if lod:
                panel(
                    l,
                    h,
                    sill,
                    head,
                    "paint" if door else "glass",
                    DOOR if door else GLASS[j % 4],
                )
                continue
            # Deep lining, projecting casing and drip.
            for x in (l, h):
                box(x - 0.05, x + 0.05, -0.065, 0.18, sill, head, "paint", TRIM)
            box(
                l - 0.07,
                h + 0.07,
                -0.09,
                0.18,
                head - 0.05,
                head + 0.065,
                "paint",
                TRIM,
            )
            box(
                l - 0.08,
                h + 0.08,
                -0.13,
                0.18,
                sill - 0.055,
                sill + 0.035,
                "concrete" if door else "paint",
                BASE if door else TRIM,
            )
            step = width / n
            for k in range(n):
                x = l + k * step
                if k:
                    box(x - 0.034, x + 0.034, -0.018, 0.17, sill, head, "paint", TRIM)
                if door:
                    panel(x, x + step, sill, head, "paint", DOOR, 0.13)
                    pull = x + step - 0.17 if k == 0 else x + 0.17
                    box(
                        pull - 0.025,
                        pull + 0.025,
                        0.025,
                        0.135,
                        sill + 0.9,
                        sill + 1.12,
                        "metal",
                        "#c4bda8",
                    )
                    box(
                        x + 0.09,
                        x + 0.33,
                        0.065,
                        0.14,
                        head - 0.145,
                        head - 0.07,
                        "metal",
                        IRON,
                    )
                    panel(
                        x + 0.14,
                        x + step - 0.14,
                        0.94,
                        1.91,
                        "glass",
                        GLASS[j % 4],
                        0.113,
                    )
                    box(
                        x + 0.11,
                        x + step - 0.11,
                        0.076,
                        0.126,
                        0.17,
                        0.74,
                        "paint",
                        "#547365",
                    )
                    box(
                        x + 0.135,
                        x + step - 0.135,
                        0.085,
                        0.117,
                        1.59,
                        1.635,
                        "paint",
                        TRIM,
                    )
                else:
                    panel(
                        x,
                        x + step,
                        sill,
                        head,
                        "glass",
                        GLASS[(j + k + edge) % 4],
                        0.145,
                    )
                    box(x, x + step, 0.034, 0.15, 1.59, 1.645, "paint", TRIM)
            if door:
                box(
                    l - 0.18,
                    h + 0.18,
                    -0.85,
                    0,
                    -0.42,
                    sill - 0.012,
                    "concrete",
                    BASE,
                    skip="b",
                )
                box(h + 0.13, h + 0.34, -0.12, 0, 1.75, 2.12, "metal", IRON, skip="b")
                box(
                    h + 0.15,
                    h + 0.32,
                    -0.16,
                    -0.11,
                    1.81,
                    2.04,
                    "lit_glass",
                    "#ffe8b3",
                    skip="b",
                )
        pier(last, length)
        box(0, length, -0.075, 0.02, height - 0.14, height, "paint", TRIM, skip="b")
        if not lod:
            for x in (0.14, length - 0.14):
                box(
                    x - 0.05,
                    x + 0.05,
                    -0.119,
                    -0.015,
                    -0.18,
                    height - 0.06,
                    "metal_panel",
                    TRIM,
                )
        if detail and (not lod or edge == 3):
            detail(w, length)
        m.add(w, (*a, 0), atan2(dy, dx))

    def pair(c):
        return (c, 2.13, 0.81, 2.14, 2)

    def high(c):
        return (c, 1.16, 1.31, 2.17, 1)

    def entry(c):
        return (c, 1.02, 0.04, 2.13, 1)

    def canopy(w, L):
        w.extrude(
            [(-1.61, 2.39), (0.02, 2.79), (0.02, 2.93), (-1.61, 2.53)],
            0.73,
            6.5,
            "roof_seam",
            DOOR,
        )
        w.box(0.69, 6.54, -1.64, -1.42, 2.28, 2.48, "wood", TRIM)
        w.box(2.88, 4.34, -1.36, -1.18, 2.24, 2.395, "metal", IRON)
        w.box(2.95, 4.27, -1.35, -1.19, 2.22, 2.25, "lit_glass", "#ffedc2")
        for x in (1, 6.21):
            w.box(x - 0.105, x + 0.105, -1.52, -1.31, 0.31, 2.39, "wood", TRIM)
            w.box(x - 0.19, x + 0.19, -1.61, -1.22, -0.4, 0.34, "brick", RED)
            w.box(x - 0.21, x + 0.21, -1.63, -1.2, 0.34, 0.403, "stone", BASE)
        w.box(0.62, 6.59, -1.79, -0.01, -0.3, 0.044, "concrete", BASE)
        if not lod:
            for x in (1.53, 5.72):
                w.box(x - 0.48, x + 0.48, -0.42, 0.015, 0.45, 0.53, "wood", "#876349")
                for t in (x - 0.31, x + 0.31):
                    w.box(
                        t - 0.053, t + 0.053, -0.38, -0.08, 0.012, 0.45, "metal", IRON
                    )

    def brow(w, L):
        for c, width, s, h, n in frontage:
            if s > 0.2:
                continue
            w.extrude(
                [(-0.78, 2.3), (0.03, 2.42), (0.03, 2.51), (-0.78, 2.39)],
                c - 0.94,
                c + 0.94,
                "metal_panel",
                DOOR,
            )
            for x in (c - 0.77, c + 0.77):
                w.tube(
                    (x, -0.02, 1.94), (x, -0.64, 2.36), 0.04, slot="metal", color=IRON
                )

    def service(w, L):
        for c in (7.8, 30.2, 49.25, 61.7):
            w.box(
                c - 0.32, c + 0.32, -0.21, 0.015, 0.85, 1.54, "metal_panel", "#9b9f94"
            )
            for x in (c - 0.16, c + 0.16):
                w.tube(
                    (x, -0.105, -0.3),
                    (x, -0.105, 0.86),
                    0.032,
                    slot="metal",
                    color=IRON,
                )
            for j in range(5):
                w.box(
                    c - 0.26,
                    c + 0.26,
                    -0.234,
                    -0.19,
                    1.1 + j * 0.078,
                    1.14 + j * 0.078,
                    "metal",
                    IRON,
                )

    lap = ("clapboard", "#c9c4ad")
    brick = ("brick", RED)
    wall(
        3,
        2.46,
        [
            (1.43, 1.15, 0.67, 2.12, 1),
            (3.61, 1.96, 0.06, 2.16, 2),
            (5.77, 1.15, 0.67, 2.12, 1),
        ],
        *brick,
        canopy
    )
    wall(2, 2.62, [high(1.48)], *brick)
    wall(4, 2.62, [high(1.46)], *brick)
    wall(5, 2.62, [pair(1.68), pair(4.85)], *lap)
    frontage = [
        pair(1.94),
        entry(4.65),
        high(6.68),
        pair(9.05),
        pair(12.53),
        entry(15.47),
        pair(18.21),
    ]
    wall(1, 2.62, frontage, *lap, brow)
    wall(0, 2.62, [(0.575, 0.49, 1.37, 2.07, 1)], *brick)
    frontage = [
        pair(1.88),
        entry(4.4),
        pair(7.15),
        high(9.71),
        entry(11.66),
        pair(14.21),
        pair(17.35),
        entry(19.85),
        high(21.72),
        pair(24.11),
        entry(26.65),
        pair(29.02),
    ]
    wall(9, 2.65, frontage, *lap, brow)
    wall(6, 2.6, [pair(1.96), (5.25, 2.97, 0.77, 2.18, 3)], *brick)
    wall(8, 2.6, [high(1.36), pair(4.32)], *brick)
    wall(
        7,
        2.90,
        [
            pair(2),
            high(4.53),
            pair(10.52),
            pair(14.11),
            high(16.78),
            pair(19.24),
            pair(22.77),
            high(25.23),
            pair(27.56),
            pair(32.63),
            high(35.14),
            pair(37.6),
            pair(41.47),
            high(44),
            pair(46.4),
            pair(51.77),
            high(54.53),
            pair(57.09),
            high(59.52),
            high(63.38),
        ],
        *lap,
        service
    )
    # Unequal runs share the south baseline. A third ridge meets the west
    # span above the path. The intersection of the planes forms the valleys.
    roof = Mesh()

    def slab(x, X, a, c, d):
        shape = [
            a,
            c,
            d,
            (d[0], d[1] - 0.147),
            (c[0], c[1] - 0.147),
            (a[0], a[1] - 0.147),
        ]
        roof.extrude(shape, x, X, "roof_asphalt", SHINGLE)
        for y, z in (a, d):
            roof.box(
                x - 0.018,
                X + 0.018,
                y - 0.051,
                y + 0.051,
                z - 0.169,
                z + 0.012,
                "paint",
                TRIM,
            )

    slab(-0.22, 33.92, (-0.14, 2.97), (3.45, 4.37), (7.71, 2.68))
    slab(33.78, 64.76, (-0.15, 2.93), (3.02, 4.09), (6.55, 2.71))
    for x, y, z, h in [
        (0.015, 7.56, 3.45, 4.37),
        (33.79, 7.56, 3.45, 4.37),
        (64.52, 6.4, 3.02, 4.09),
    ]:
        p = [(x, 0, 2.55), (x, y, 2.55), (x, y, 2.67), (x, z, h - 0.08), (x, 0, 2.91)]
        roof.poly(p[::-1] if x < 1 else p, "board_batten", "#878a71")
        if not lod and x != 33.79:
            for j in range(5):
                roof.box(
                    x - 0.08,
                    x + 0.08,
                    z - 0.52,
                    z + 0.52,
                    3.07 + j * 0.093,
                    3.127 + j * 0.093,
                    "metal",
                    IRON,
                )
    porch = Mesh()
    porch.extrude(
        [
            (-13.91, 2.64),
            (-10.14, 4.3),
            (-6.31, 2.65),
            (-6.31, 2.51),
            (-10.14, 4.16),
            (-13.91, 2.5),
        ],
        3.55,
        10.78,
        "roof_asphalt",
        SHINGLE,
    )
    roof.add(porch, yaw=pi / 2)
    roof.poly(
        [
            (6.49, 10.49, 2.44),
            (6.49, 10.49, 2.66),
            (10.14, 10.49, 4.21),
            (13.73, 10.49, 2.66),
            (13.73, 10.49, 2.44),
        ],
        "board_batten",
        "#878a71",
    )
    for j in range(7):
        roof.box(
            9.62,
            10.66,
            10.48,
            10.62,
            3.07 + j * 0.093,
            3.127 + j * 0.093,
            "paint",
            TRIM,
        )
    m.add(roof, (*r[7], 0), atan2(8.51, 63.98))
