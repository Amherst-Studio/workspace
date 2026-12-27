"""Roadside farm stand, Whately.
MEASURED  Spring 2024 USGS MA_Western_1_B24. Crest 8.03 m, rise/run 0.62.
FOUND  MassGIS roofprint and aerial reference in out/research/na312-204.md
https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
INFERRED  Access from yard and track positions, cladding and roof finish.
MADE UP  Wall openings, hardware, vents, threshold details and trim colours.
"""

NAME = "roadside_farm_stand"
IDS = ["na312-204"]
ux, uy = (0.99194501, 0.12666924)
crest, slope, ridge, drift = 8.03, 0.62, 0.945, 0.0024
wall, door, trim, roof = ["#986049", "#405545", "#dccfac", "#746f65"]
from math import atan2, hypot
from mesh import Mesh
from shapely import Polygon, LineString
from shapely.ops import split
from shapely.geometry.polygon import orient


def build(b, lod, m, pieces):
    shell = Mesh()
    ring = [(x * ux + y * uy, y * ux - x * uy) for x, y in b["ring"]]

    def height(x, y):
        return crest - slope * abs(y - ridge - drift * x)

    def deck(outline, level, breaks, tint):
        panels = [Polygon(outline)]
        for line in breaks:
            panels = [p for a in panels for p in split(a, LineString(line)).geoms]
        for panel in panels:
            edge = list(orient(panel).exterior.coords)
            shell.poly([(x, y, level(x, y)) for x, y in edge[:-1]], "roof_seam", tint)
            for (x, y), (X, Y) in zip(edge, edge[1:]):
                if (
                    Polygon(outline).boundary.distance(
                        LineString([(x, y), (X, Y)]).interpolate(0.5, normalized=True)
                    )
                    > 0.001
                ):
                    continue
                z, Z = level(x, y), level(X, Y)
                shell.poly(
                    [(x, y, z - 0.14), (X, Y, Z - 0.14), (X, Y, Z), (x, y, z)],
                    "metal",
                    trim,
                )

    def elevation(a, b, level, openings, vents=(), base=-1.2, peak=None):
        x, y = a
        dx, dy = b[0] - x, b[1] - y
        span = hypot(dx, dy)
        w = Mesh()

        def top(u):
            return level(x + dx * u / span, y + dy * u / span) - 0.14

        def face(l, r, z, t, mat, c):
            w.poly([(l, 0, z), (r, 0, z), (r, 0, t), (l, 0, t)], mat, c)

        def siding(l, r, z):
            if r - l < 0.001:
                return
            path = [(r, 0, top(r))]
            if peak is not None and l < peak < r:
                path.append((peak, 0, top(peak)))
            w.poly([(l, 0, z), (r, 0, z), *path, (l, 0, top(l))], "board_batten", wall)

        last = 0
        for mid, width, bottom, head, style in openings:
            l = mid - width / 2
            r = mid + width / 2
            assert last <= l < r <= span and min(top(l), top(r)) > head
            siding(last, l, base)
            face(l, r, base, bottom, "board_batten", wall)
            siding(l, r, head)
            last = r
            color = door if style != "light" else "#364954"
            w.box(
                l,
                r,
                0.14,
                0.19,
                bottom + 0.02,
                head - 0.01,
                "wood" if style != "light" else "glass",
                color,
            )
            for u in (l, r):
                w.box(
                    u - 0.06,
                    u + 0.06,
                    -0.075,
                    0.155,
                    bottom - 0.025,
                    head + 0.125,
                    "wood",
                    trim,
                )
            w.box(l + 0.06, r - 0.06, -0.08, 0.16, head, head + 0.11, "wood", trim)
            w.box(
                l + 0.06,
                r - 0.06,
                -0.14,
                0.16,
                bottom - 0.01,
                bottom + 0.07,
                "metal",
                trim,
            )
            if lod:
                continue
            if style == "slide":
                w.box(
                    l - 0.38,
                    r + 0.38,
                    -0.16,
                    -0.09,
                    head + 0.13,
                    head + 0.21,
                    "metal",
                    "#403e37",
                )
                w.box(
                    mid - 0.045,
                    mid + 0.045,
                    0.035,
                    0.14,
                    bottom + 0.08,
                    head,
                    "wood",
                    trim,
                )
                for u, v in ((l + 0.08, mid - 0.06), (r - 0.08, mid + 0.06)):
                    for z in (bottom + 0.15, head - 0.12):
                        w.box(
                            min(u, v),
                            max(u, v),
                            0.065,
                            0.14,
                            z - 0.055,
                            z + 0.055,
                            "wood",
                            trim,
                        )
                    w.tube(
                        (u, 0.084, bottom + 0.22),
                        (v, 0.084, head - 0.19),
                        0.06,
                        n=4,
                        slot="wood",
                        color=trim,
                    )
                    w.box(
                        v - 0.03,
                        v + 0.03,
                        -0.02,
                        0.06,
                        bottom + 0.91,
                        bottom + 1.24,
                        "metal",
                        "#272b29",
                    )
            else:
                if style == "entry":
                    w.box(
                        l + 0.16,
                        r - 0.16,
                        0.10,
                        0.14,
                        head - 0.86,
                        head - 0.14,
                        "glass",
                        "#43525b",
                    )
                    w.box(
                        r - 0.21,
                        r - 0.1,
                        -0.035,
                        0.13,
                        bottom + 0.97,
                        bottom + 1.03,
                        "metal",
                        "#b99968",
                    )
                    w.box(
                        l - 0.18,
                        r + 0.18,
                        -0.67,
                        -0.15,
                        -0.98,
                        bottom + 0.025,
                        "concrete",
                        "#948f81",
                    )
                    w.box(
                        mid - 0.2,
                        mid + 0.2,
                        -0.23,
                        -0.03,
                        head + 0.24,
                        head + 0.36,
                        "metal",
                        "#3f423f",
                    )
                else:
                    w.box(
                        mid - 0.023,
                        mid + 0.023,
                        0.03,
                        0.14,
                        bottom + 0.08,
                        head,
                        "wood",
                        trim,
                    )
                    w.box(
                        l + 0.07,
                        r - 0.07,
                        0.025,
                        0.13,
                        (head + bottom) / 2,
                        (head + bottom) / 2 + 0.045,
                        "wood",
                        trim,
                    )
        siding(last, span, base)
        if not lod:
            for u in ((0.08, span - 0.08) if base < 0 else ()):
                w.box(
                    u - 0.065, u + 0.065, -0.07, 0.01, base, top(u) - 0.05, "wood", trim
                )
            for u, width, z, h in vents:
                w.box(
                    u - width / 2,
                    u + width / 2,
                    -0.052,
                    0.01,
                    z,
                    z + h,
                    "metal",
                    "#2f3230",
                )
                for n in range(int(h / 0.14)):
                    w.box(
                        u - width / 2,
                        u + width / 2,
                        -0.097,
                        -0.05,
                        z + 0.04 + n * 0.14,
                        z + 0.092 + n * 0.14,
                        "wood",
                        door,
                    )
        shell.add(w, at=(x, y, 0), yaw=atan2(dy, dx))

    # The lidar ends the tall gable before the east counter roof.
    a, b1, ne, nw, sw, k, l, h = ring
    south = (23.86, -3.85)
    north = (23.86, 6.07)
    deck(
        [sw, south, north, nw],
        height,
        [[(-40, ridge - 40 * drift), (40, ridge + 40 * drift)]],
        roof,
    )
    elevation(
        sw,
        south,
        height,
        [
            (5, 4.5, -0.02, 4.05, "slide"),
            (15, 3.8, 0.07, 3.8, "slide"),
            (26, 1.08, 0.12, 2.22, "entry"),
            (32, 2.5, 0.92, 2.45, "light"),
            (37, 2.5, 0.92, 2.45, "light"),
            (42, 1.12, 0.11, 2.21, "entry"),
            (48, 2.64, 1, 2.43, "light"),
        ],
        [(x, 1.1, 3.05, 1.1) for x in (10, 21)],
    )
    elevation(
        south,
        north,
        height,
        [
            (2, 1.8, 1, 2.38, "light"),
            (5, 1.05, 0.09, 2.19, "entry"),
            (8, 1.8, 1, 2.38, "light"),
        ],
        [(5, 1.32, 5.75, 1.16)],
        peak=4.85,
    )
    elevation(
        north,
        nw,
        height,
        [
            (5, 1.1, 0.11, 2.21, "entry"),
            (18, 1.8, 1.28, 2.5, "light"),
            (29, 3.85, 0.14, 3.78, "slide"),
        ],
        [(x, 1.64, 1.43, 2.7) for x in (10, 23, 36, 42, 48)],
    )
    elevation(
        nw,
        sw,
        height,
        [(4.85, 4, -0.02, 4.09, "slide")],
        [(5, 1.33, 5.56, 1.31)],
        peak=5.19,
    )

    def apron(x, y):
        return 5.85 + 0.318 * y

    def end(x, y):
        return apron(*south) + 0.318 * (a[1] - south[1]) * (x - south[0]) / (
            a[0] - south[0]
        )

    # Open service gallery. The southwest part of the old projection is bare gravel.
    deck(
        [(16.34, -9.03), (26.58, -9.03), a, (23.86, -3.85), (16.34, -3.85)],
        apron,
        [],
        "#615f59",
    )
    deck([south, a, b1, ne, north], end, [], "#696861")
    for x, y, z in [
        (16.6, -8.7, apron),
        (20, -8.7, apron),
        (23.7, -8.7, apron),
        (26.3, -8.7, apron),
        (27.65, -6.5, end),
        (27.65, -2, end),
        (27.65, 2, end),
        (27.65, 5.8, end),
    ]:
        shell.box(x - 0.1, x + 0.1, y - 0.1, y + 0.1, -1.2, z(x, y) - 0.1, "wood", trim)
    if not lod:
        for y in (-1.84, 4.14):
            shell.box(23.81, 24.37, y - 1.15, y + 1.15, 0.95, 1.04, "wood", door)
        shell.box(18.37, 21.52, -4.29, -3.8, 0.93, 1.02, "wood", door)
        shell.box(19, 22, -4.03, -3.83, 2.9, 3.48, "wood", trim)

    m.add(shell, yaw=atan2(uy, ux))
