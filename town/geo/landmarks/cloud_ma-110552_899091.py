"""Orchard court. Survey roof sections, designed elevations. See research note."""

from math import pi
from mesh import Mesh


NAME = "orchard_court"
IDS = ["ma-110552_899091"]
siding = "board_batten"
wall, trim, accent, shingles = "#99755d #f1e5ca #513e35 #85817d".split()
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

    roof(-12.77, 3.18, -5, 3.54, -1.18, 5.08, 3.42, 3.18)
    roof(-13.38, -5.49, -6.87, -1.89, -9.57, 4.92, 3.39, cross=True)
    roof(3.16, 10.11, -6.56, 3.25, -2.09, 5.19, 3.17, 3.02)
    roof(3.25, 11.57, 3.18, 8.8, 5.8, 5.78, 3.35, 3.12)
    roof(5.91, 8.85, 0.41, 8.91, 7.46, 5.84, 4.37, cross=True)
    roof(-0.67, 3.28, 2.54, 4.83, 1.16, 4.04, 3.1, cross=True)
    face("S", -6.87, [(-11.44, 2.28, 0.8, 2.45, 2), (-7.57, 2.28, 0.8, 2.45, 2)])
    face(
        "S",
        -5,
        [
            (-3.64, 1, 0.48, 2.59, 0),
            (-2.69, 0.44, 0.51, 2.57, 1),
            (0.64, 3.16, 0.63, 2.57, 3),
        ],
    )
    face("S", -6.56, [(4.98, 2.88, 0.05, 2.54, -1), (8.34, 2.88, 0.05, 2.54, -1)])
    face("W", -13.38, [(-4.39, 2.14, 1, 2.43, 2)])
    face("W", -12.77, [(0.92, 1.72, 1.1, 2.43, 2)])
    face("E", 10.11, [(-4.56, 1.63, 1.48, 2.36, 2), (0.52, 0.96, 0.16, 2.29, 0)])
    face("E", 11.57, [(5.92, 3.74, 0.53, 2.61, 4)])
    face("N", 8.8, [(5, 2.53, 0.52, 2.62, 3), (9.6, 2.53, 0.52, 2.62, 3)])
    face("N", 4.83, [(1.3, 2.76, 0.31, 2.53, 2)])
    face(
        "N",
        3.54,
        [
            (-10, 2.35, 0.93, 2.38, 2),
            (-6.42, 0.84, 1.62, 2.38, 1),
            (-3.15, 2.62, 1.2, 2.38, 3),
        ],
    )
    m.box(-5.29, 2.91, -6.49, -4.91, 2.79, 3.02, "wood", accent)
    for x in (-5.02, -1.92, 2.62):
        m.box(x, x + 0.17, -6.32, -6.15, -0.2, 2.8, "wood", trim)
    m.box(-6.26, -5.38, -1.49, -0.72, 3, 6.27, "brick", "#844f44")
    face("N", 8.91, [(7.42, 1.47, 3.85, 4.63, 3)])
    m.box(-6.34, -5.3, -1.57, -0.64, 6.21, 6.36, "stone", "#847065")
    m.box(-5.22, 2.87, -6.42, -4.97, -0.24, 0.115, "wood", "#986f50")
    for x in (-5.02, -1.92, 2.62):
        m.box(x - 0.046, x + 0.216, -6.37, -6.1, 0.08, 0.46, "brick", "#844f44")
