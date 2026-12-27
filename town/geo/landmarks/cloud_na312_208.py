"""Long weathered field barn, Whately.
MEASURED  Spring 2024 USGS MA_Western_1_B24. Crest 7.946 m, rise/run 0.6283.
FOUND  MassGIS roofprint and aerial reference in out/research/na312-208.md
https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
INFERRED  Access from yard and track positions, cladding and roof finish.
MADE UP  Wall openings, hardware, vents, threshold details and trim colours.
"""

NAME = "long_weathered_field_barn"
IDS = ["na312-208"]
ux, uy = (0.99159172, 0.12940584)
crest, slope, ridge, drift = 7.946, 0.6283, 0.007, -0.0038
wall, door, trim, roof = ["#79634e", "#513f35", "#99866f", "#91847b"]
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

    # South loading points line up with the track. Leave the field face for drying vents.
    doors = {
        0: [(4.95, 4.1, -0.4, 4.28, "slide")],
        1: [
            (3.5, 1.05, -0.47, 1.63, "entry"),
            (13, 4.2, -0.41, 3.87, "slide"),
            (43, 3.85, -0.1, 3.84, "slide"),
        ],
        2: [(5.2, 4.58, 0.24, 4.18, "slide")],
    }
    air = {
        0: [(5, 1.4, 5.22, 1.26)],
        2: [(5.1, 1.05, 5.36, 1.4)],
        1: [(j, 1.5, 1.26, 2.55) for j in (8, 19, 25, 31, 37, 49, 55, 61)],
        3: [(j, 2, 1.05, 2.9) for j in range(4, 64, 6)],
    }
    seam = [(-60, ridge - 60 * drift), (60, ridge + 60 * drift)]
    # The oxidised north slope contrasts with bright replacement runs on the south.
    from shapely import box

    footprint = Polygon(ring)
    boundaries = [-33, -27, -20, -18, -7, -4, 2, 4, 13, 20, 22, 27, 29, 33]
    for j, (x0, x1) in enumerate(zip(boundaries, boundaries[1:])):
        strip = footprint.intersection(box(x0, -10, x1, 10))
        for face in split(strip, LineString(seam)).geoms:
            top = face.centroid.y > 0
            color = (
                ("#a79a91" if j in (2, 6, 10) else "#826958")
                if top
                else ("#aea9a3" if j in (0, 1, 3, 5, 8, 11) else "#95877a")
            )
            vertices = list(orient(face).exterior.coords)
            shell.poly(
                [(x, y, height(x, y)) for x, y in vertices[:-1]], "roof_seam", color
            )
            for (x, y), (X, Y) in zip(vertices, vertices[1:]):
                if (
                    footprint.boundary.distance(
                        LineString([(x, y), (X, Y)]).interpolate(0.5, normalized=True)
                    )
                    < 0.001
                ):
                    z, Z = height(x, y), height(X, Y)
                    shell.poly(
                        [(x, y, z - 0.14), (X, Y, Z - 0.14), (X, Y, Z), (x, y, z)],
                        "metal",
                        trim,
                    )
    for k, (a, c) in enumerate(zip(ring, ring[1:] + ring[:1])):
        left = a[1] - ridge - drift * a[0]
        right = c[1] - ridge - drift * c[0]
        peak = (
            hypot(c[0] - a[0], c[1] - a[1]) * left / (left - right)
            if left * right < 0
            else None
        )
        elevation(a, c, height, doors.get(k, ()), air.get(k, ()), peak=peak)
    # Folded ridge cap and individual raised sheet joins between the rake boards.
    start, end = ring[0][0], ring[2][0]
    if not lod:

        def crest_point(x):
            return (x, ridge + drift * x, crest + 0.025)

        shell.tube(
            crest_point(start), crest_point(end), 0.075, n=8, slot="metal", color=roof
        )
        for j in range(1, int((end - start) / 1.12)):
            x = start + 1.12 * j
            for a, c in [(ring[1], ring[2]), (ring[0], ring[3])]:
                y = a[1] + (c[1] - a[1]) * (x - a[0]) / (c[0] - a[0])
                shell.tube(
                    crest_point(x),
                    (x, y, height(x, y)),
                    0.026,
                    n=4,
                    slot="metal",
                    color=roof,
                    caps=False,
                )

    m.add(shell, yaw=atan2(uy, ux))
