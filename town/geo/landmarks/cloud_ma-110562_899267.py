"""Maple Cape. Survey roof sections, designed elevations. See research note."""

from math import pi
from mesh import Mesh


NAME = "maple_cape"
IDS = ["ma-110562_899267"]
siding = "wall_shingle"
wall, trim, accent, shingles = "#c6beb0 #f3eedf #773c32 #858583".split()
divided = True


def build(b, lod, m, pieces):
    def roof(a, c, s, n, ridge, high, low, back=None, cross=False, base=-1.2):
        """Run an asymmetric gable along X, or along Y for a return."""
        q = Mesh()
        back = low if back is None else back
        if cross:
            a, c, s, n, ridge = s, n, -c, -a, -ridge
            low, back = back, low
        q.extrude(
            [
                (s, base),
                (n, base),
                (n, back - 0.14),
                (ridge, high - 0.14),
                (s, low - 0.14),
            ],
            a,
            c,
            siding,
            wall,
        )
        if base < 0:
            q.f.pop(0)  # underside below grade
        for y, h in [(s - 0.24, low), (n + 0.24, back)]:
            q.extrude(
                [(y, h), (ridge, high), (ridge, high - 0.16), (y, h - 0.16)],
                a - 0.2,
                c + 0.2,
                "roof_asphalt",
                shingles,
            )
            if not lod:
                q.box(
                    a - 0.21,
                    c + 0.21,
                    y - 0.035,
                    y + 0.035,
                    h - 0.19,
                    h - 0.04,
                    "paint",
                    trim,
                )
                for x in (a - 0.215, c + 0.205):
                    q.extrude(
                        [
                            (y, h - 0.03),
                            (ridge, high - 0.03),
                            (ridge, high - 0.19),
                            (y, h - 0.19),
                        ],
                        x,
                        x + 0.012,
                        "paint",
                        trim,
                    )
        m.add(q, yaw=pi / 2 if cross else 0)

    def face(side, plane, openings):
        """Centres in east or north metres. Width, sill, head and light count."""
        q = Mesh()
        sign = 1 if side in "SE" else -1
        for centre, width, sill, head, lights in openings:
            x = sign * centre
            l, r = x - width / 2, x + width / 2

            def panel(a, b, z, t, depth, colour=trim, slot="wood", start=0.006):
                q.box(
                    a,
                    b,
                    -depth,
                    -start,
                    z,
                    t,
                    slot,
                    colour,
                    skip="b"
                    + (
                        "du"
                        if z == sill and t == head
                        else "lr"
                        if a == l and b == r
                        else ""
                    ),
                )

            panel(l - 0.085, r + 0.085, sill - 0.055, head + 0.09, 0.046)
            panel(
                l,
                r,
                sill,
                head,
                0.064,
                accent if lights <= 0 else "#344955",
                "wood" if lights <= 0 else "glass",
                0.048,
            )
            if lod:
                continue
            for u in (l, r):
                panel(u - 0.04, u + 0.04, sill, head, 0.141)
            panel(l - 0.11, r + 0.11, head, head + 0.108, 0.16)
            panel(l - 0.1, r + 0.1, sill - 0.078, sill - 0.043, 0.19)
            if lights > 0:
                for k in range(1, lights):
                    u = l + width * k / lights
                    panel(u - 0.03, u + 0.03, sill, head, 0.118)
                if width / lights < 1.15:
                    mid = (head + sill) / 2
                    panel(l, r, mid - 0.021, mid + 0.021, 0.107)
                if divided:
                    for k in range(lights):
                        u = l + width * (k + 0.5) / lights
                        panel(u - 0.012, u + 0.012, sill, head, 0.093)
                    for z in (sill + 0.25 * (head - sill), sill + 0.75 * (head - sill)):
                        panel(l, r, z - 0.012, z + 0.012, 0.095)
            elif lights == 0:
                panel(l + 0.14, r - 0.14, head - 0.89, head - 0.16, 0.082, trim)
                panel(
                    l + 0.18,
                    r - 0.18,
                    head - 0.85,
                    head - 0.2,
                    0.095,
                    "#314957",
                    "glass",
                )
                for u in (x - 0.17, x + 0.17):
                    panel(u - 0.128, u + 0.128, sill + 0.17, sill + 0.88, 0.09, accent)
                panel(
                    r - 0.16,
                    r - 0.09,
                    sill + 0.91,
                    sill + 1.04,
                    0.164,
                    "#c9a363",
                    "metal",
                )
                panel(
                    r + 0.21,
                    r + 0.38,
                    head - 0.42,
                    head - 0.11,
                    0.19,
                    "#394040",
                    "metal",
                )
                panel(
                    r + 0.23,
                    r + 0.36,
                    head - 0.38,
                    head - 0.18,
                    0.205,
                    "#ffe2ad",
                    "lit_glass",
                )
                for j in range(round(sill / 0.16)):
                    panel(
                        l - 0.35 - j * 0.006,
                        r + 0.35 + j * 0.006,
                        -0.32 - j * 0.01,
                        sill - 0.035 - j * 0.16,
                        1 + j * 0.31,
                        "#aaa59a",
                        "concrete",
                        0.01 + j * 0.31 if j == 0 else 1 + (j - 1) * 0.31,
                    )
            else:
                for j in range(1, 6):
                    z = sill + j * (head - sill) / 6
                    panel(l, r, z, z + 0.025, 0.084, trim)
                for j in range(4):
                    u = l + width * (j + 0.5) / 4
                    panel(
                        u - width * 0.09,
                        u + width * 0.09,
                        head - 0.66,
                        head - 0.41,
                        0.09,
                        "#324352",
                        "glass",
                    )
        m.add(
            q,
            (0, plane, 0) if side in "SN" else (plane, 0, 0),
            yaw={"S": 0, "N": pi, "E": pi / 2, "W": -pi / 2}[side],
        )

    roof(-4.8, 11.6, -3.78, 5.45, -0.75, 7.35, 3.55, 3.05)
    roof(-14.23, -4.6, -4.68, 3.68, -0.6, 5.65, 3, 2.91)
    roof(-0.04, 11.55, -6.18, -2, -2.35, 6.18, 2.95, 5.87)
    roof(6.8, 11.48, 2, 6.47, 9.15, 5.12, 3.07, cross=True)
    for x in (-2, 4):
        roof(x - 0.86, x + 0.86, 1, 4.05, x, 6.42, 5.64, cross=True, base=3.64)
        face("N", 4.05, [(x, 0.87, 4.32, 5.48, 1)])
    face(
        "N",
        5.45,
        [
            (-3.55, 1, 0.88, 2.32, 1),
            (-0.88, 1, 0.47, 2.59, 0),
            (1.55, 1, 0.88, 2.32, 1),
            (4.9, 1, 0.88, 2.32, 1),
        ],
    )
    face("N", 6.47, [(9.15, 2.08, 0.8, 2.35, 2), (9.15, 0.68, 3.38, 4.15, 1)])
    face("N", 3.68, [(-11.44, 4.3, 0.07, 2.36, -1), (-6.92, 1.45, 1, 2.28, 2)])
    face("W", -14.23, [(-2.4, 1, 1.1, 2.32, 1), (1.35, 1, 1.1, 2.32, 1)])
    face(
        "E",
        11.6,
        [(-2, 1, 0.9, 2.36, 1), (1.4, 1, 0.9, 2.36, 1), (-0.65, 1.5, 4, 5.35, 2)],
    )
    roof(3.23, 8.62, -5.49, -0.83, -1.38, 6.67, 5.48, 6.36, base=3.18)
    face("S", -5.49, [(4.6, 1.39, 3.93, 5.15, 2), (7.24, 1.39, 3.93, 5.15, 2)])
    face(
        "S",
        -6.18,
        [(2, 2.1, 1, 2.35, 2), (5, 0.94, 0.32, 2.43, 0), (8.8, 2.4, 0.89, 2.35, 3)],
    )
    face("S", -3.78, [(-2, 1.5, 1, 2.4, 2)])
    face("S", -4.68, [(-11, 1.3, 1.2, 2.3, 2), (-7.6, 1.5, 1, 2.3, 2)])
    m.box(-0.12, 0.75, -1.45, -0.6, 4, 8, "brick", "#975a46")
    m.box(-0.23, 0.86, -1.55, -0.5, 7.9, 8.08, "stone", "#796354")
    for x in (-1.59, -0.17):
        m.box(x - 0.045, x + 0.045, 5.49, 5.64, 0.41, 2.73, "wood", trim)
    m.box(-1.71, -0.05, 5.45, 5.72, 2.72, 2.83, "wood", trim)
