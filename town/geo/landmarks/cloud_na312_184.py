"""Cross gable yard building, Whately.
MEASURED  Spring 2024 USGS MA_Western_1_B24. Main crest 5.32 m, cross ridge 7.26 m.
FOUND  MassGIS roofprint and aerial reference in out/research/na312-184.md
https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
INFERRED  Access from yard and track positions, cladding and roof finish.
MADE UP  Wall openings, hardware, vents, threshold details and trim colours.
"""

NAME = "cross_gable_yard_building"
IDS = ["na312-184"]
ux, uy = (0.15480617, 0.98794486)

wall, door, trim, roof = ["#978b75", "#394b46", "#d9d1ba", "#b8bec4"]
from math import atan2, hypot
from mesh import Mesh
from shapely import Polygon, LineString
from shapely.ops import split
from shapely.geometry.polygon import orient


def build(b, lod, m, pieces):
    shell = Mesh()
    ring = [(x * ux + y * uy, y * ux - x * uy) for x, y in b["ring"]]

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
                        -0.35,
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

    # Long shallow western pitch turns down sharply above the drive.
    def main(x, y):
        return 5.32 + 0.61 * min(0.0, y + 4.28) - max(0.0, y + 4.28) * 0.093

    a, p, q, d, ne, nw, sw, se = ring
    deck([se, a, d, ne, nw, sw], main, [[(-30, -4.28), (30, -4.28)]], roof)
    elevation(
        se,
        a,
        main,
        [
            (4, 3.45, 0.09, 3.25, "slide"),
            (10, 1.4, 1.18, 2.69, "light"),
            (14, 1.4, 1.18, 2.69, "light"),
            (21, 1.08, 0.12, 2.22, "entry"),
        ],
    )
    elevation(a, d, main, [(2.66, 1.14, 0.08, 2.18, "entry")])
    elevation(d, ne, main, [(2.3, 1.54, 1.04, 2.44, "light")])
    elevation(
        ne,
        nw,
        main,
        [(4.3, 1.47, 1.2, 2.54, "light"), (8.1, 1.47, 1.2, 2.54, "light")],
        peak=2.17,
    )
    elevation(
        nw,
        sw,
        main,
        [
            (5, 1.1, 0.1, 2.2, "entry"),
            (15, 2.06, 1.3, 2.59, "light"),
            (22, 2.06, 1.3, 2.59, "light"),
            (32, 1.26, 1.18, 2.48, "light"),
        ],
        [(10, 1.2, 2.51, 1)],
    )
    elevation(
        sw,
        se,
        main,
        [
            (3, 1.44, 1.1, 2.62, "light"),
            (6, 1.44, 1.1, 2.62, "light"),
            (10, 1.06, 0.09, 2.19, "entry"),
        ],
        peak=11.9,
    )
    # Only ground returns on the mapped east projection. Keep it as a landing.
    shell.poly([(x, y, 0.055) for x, y in [a, p, q, d]], "concrete", "#989487")

    def cross(x, y):
        return 7.26 - 0.37 * abs(x - 10.38)

    corners = [
        (a[0], a[1] + 0.035),
        (d[0], d[1] + 0.035),
        (13.06, 1.25),
        (9.22, 1.25),
        (9.22, -1.1),
        (7.67, -1.1),
    ]
    deck(corners, cross, [[(10.38, -9), (10.38, 3)]], "#696663")
    for k, (u, v) in enumerate(zip(corners, corners[1:] + corners[:1])):
        elevation(
            u,
            v,
            cross,
            [(2.65, 1.55, 4.71, 5.93, "light")] if k == 0 else [],
            base=3.7 + 0.01 * k,
            peak={0: 2.71, 2: 2.68}.get(k),
        )
    if not lod:
        shell.box(9.1, 11.6, -7.37, -6.31, 2.69, 2.82, "metal", door)
        for x in (9.23, 11.45):
            shell.box(x - 0.07, x + 0.07, -7.27, -7.13, -0.1, 2.69, "wood", trim)

    m.add(shell, yaw=atan2(uy, ux))
