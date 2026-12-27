"""Maple split. Survey roof sections, designed elevations. See research note."""

from math import pi
from mesh import Mesh


NAME = "maple_split"
IDS = ["ma-110662_899319"]
siding = "clapboard"
wall, trim, accent, shingles = "#b7c0c3 #f6f0df #8f452b #73777a".split()
divided = False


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

    roof(-6.39, 7.92, -5.6, 5.08, 0.73, 6.17, 3.14, 4.05)
    roof(-10.43, -6.35, -1.55, 6.17, 2.14, 4.72, 3.14, 2.93)
    roof(7.91, 11.61, -4.43, -0.37, -2.58, 3.94, 3)
    roof(-5.54, -0.47, -5.96, -1.16, -2.89, 5.23, 3.71, cross=True)
    face("S", -5.96, [(-3, 3.6, 0.87, 2.79, 3), (-3, 0.94, 3.68, 4.13, 3)])
    face(
        "S",
        -5.6,
        [
            (0.82, 1.03, 0.48, 2.59, 0),
            (3.62, 1.72, 1.35, 2.71, 2),
            (6.36, 1.32, 1.35, 2.71, 2),
        ],
    )
    face("S", -5.6, [(3.62, 1.31, 0.34, 0.85, 2), (6.36, 1.31, 0.34, 0.85, 2)])
    m.box(-0.27, 1.99, -6.67, -5.5, 2.81, 2.96, "wood", trim)
    face("S", -1.55, [(-8.42, 3.06, 0.05, 2.43, -1)])
    face("S", -4.43, [(9.77, 2.47, 1, 2.42, 3)])
    face(
        "N",
        5.08,
        [
            (-4, 2.11, 1.25, 2.67, 2),
            (-1, 1.46, 1.74, 2.67, 2),
            (2, 2.4, 1.26, 2.67, 2),
            (5.64, 2.2, 1.26, 2.67, 2),
        ],
    )
    face("N", 6.17, [(-8.39, 1, 0.16, 2.26, 0)])
    face("N", -0.37, [(9.7, 1.84, 1, 2.4, 2)])
    face("W", -10.43, [(1, 1.47, 1.32, 2.32, 2), (4, 1.47, 1.32, 2.32, 2)])
    face("W", -6.39, [(-3.63, 1.39, 1.2, 2.53, 2)])
    face("E", 11.61, [(-2.45, 2.64, 0.83, 2.46, 3)])
    face("E", 7.92, [(2.18, 2, 1.37, 2.71, 2), (1.1, 1.1, 3.78, 4.71, 2)])
    m.box(5.62, 6.31, -3.51, -2.61, 3, 6.88, "brick", "#9e614f")
    m.box(5.52, 6.41, -3.61, -2.51, 6.82, 6.98, "concrete", "#827465")
    for x in (0.1, 1.54):
        for y in (-6.48, -5.88):
            m.box(
                x - 0.025,
                x + 0.025,
                y - 0.025,
                y + 0.025,
                0.39,
                1.33,
                "metal",
                "#394142",
            )
        m.box(x - 0.035, x + 0.035, -6.57, -5.81, 1.32, 1.38, "metal", "#394142")
