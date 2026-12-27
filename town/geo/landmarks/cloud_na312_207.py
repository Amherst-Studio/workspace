"""Equipment yard barn, Whately.
MEASURED  Spring 2024 USGS MA_Western_1_B24. Crest 7.99 m, rise/run 0.6376.
FOUND  MassGIS roofprint and aerial reference in out/research/na312-207.md
https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
INFERRED  Access from yard and track positions, cladding and roof finish.
MADE UP  Wall openings, hardware, vents, threshold details and trim colours.
"""

NAME = "equipment_yard_barn"
IDS = ["na312-207"]
ux, uy = (0.99519422, 0.09792072)
crest, slope, ridge, drift = 7.99, 0.6376, -2.922, -0.0016
wall, door, trim, roof = ["#826146", "#554638", "#bbad95", "#b8bebf"]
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
            face(l, r, base, bottom, "concrete", "#79756a")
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

    # The yard-facing lean-to drops independently of the main north pitch.
    west, sw, se, ne, nw, elbow = ring
    join = (se[0] - 0.025, elbow[1])
    deck(
        [west, sw, se, join],
        height,
        [[(-40, ridge - 40 * drift), (40, ridge + 40 * drift)]],
        roof,
    )
    elevation(
        west,
        sw,
        height,
        [(5.1, 4.8, -0.23, 4.38, "slide")],
        [(5.1, 1.28, 5.58, 1.43)],
        peak=4.92,
    )
    elevation(
        sw,
        se,
        height,
        [
            (6, 1.06, -0.32, 1.78, "entry"),
            (21, 4.25, -0.12, 4.03, "slide"),
            (41, 4.7, 0.14, 4.15, "slide"),
        ],
        [(x, 1.65, 1.72, 2.32) for x in (12, 16, 27, 32, 36, 47)],
    )
    elevation(
        se,
        join,
        height,
        [(4.9, 4.18, 0.03, 4.28, "slide")],
        [(4.9, 1.34, 5.51, 1.18)],
        peak=4.95,
    )
    elevation(
        join,
        west,
        height,
        [(6, 1.2, 0.19, 2.29, "entry"), (32, 4.6, -0.13, 4, "slide")],
        [(x, 1.65, 1.5, 2.54) for x in (13, 19, 25, 38, 44)],
    )

    def shed(x, y):
        return 5.36 - 0.402 * y

    deck([elbow, join, ne, nw], shed, [], "#85847e")
    for x in (16.5, 20.4, 24.45):
        shell.box(
            x - 0.095, x + 0.095, 7.52, 7.72, -1.2, shed(x, 7.7) - 0.12, "wood", door
        )
    shell.box(16.29, 24.64, 7.48, 7.74, 1.94, 2.12, "wood", trim)
    if not lod:
        for x in (16.55, 18.5, 20.4, 22.4, 24.45):
            shell.tube(
                (x, 2, 4.29), (x, 7.64, 2.1), 0.103, n=4, slot="wood", color=door
            )

    m.add(shell, yaw=atan2(uy, ux))
