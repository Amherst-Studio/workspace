"""Fieldstone ranch. Survey roof sections, designed elevations. See research note."""

from math import pi
from mesh import Mesh


NAME = "fieldstone_ranch"
IDS = ["ma-110730_899264"]
siding = "clapboard"
wall, trim, accent, shingles = "#e1c58f #f6efdb #395760 #908e88".split()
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

    roof(-9.58, 2.04, -4.38, 4.82, 0.12, 5.14, 3.23, 3.09)
    roof(2, 11.27, -3.42, 3.77, -0.68, 4.15, 2.71, 2.55)
    roof(-5.71, -3.51, 2.16, 5.81, -4.61, 4.29, 3.16, cross=True)
    roof(-5.68, -2.1, -6.98, -4.21, -4.15, 3.47, 2.83, cross=True)
    face("N", 5.81, [(-4.62, 1, 0.32, 2.47, 0)])
    face("N", 4.82, [(-7.69, 2.15, 0.97, 2.36, 2), (-0.82, 3.32, 0.69, 2.38, 3)])
    face("N", 3.77, [(3.92, 1.64, 0.92, 2.16, 2), (8.16, 4.96, 0.04, 2.19, -1)])
    face("S", -4.38, [(-7.68, 1.73, 1, 2.31, 2), (-0.13, 1.93, 1, 2.31, 2)])
    face("S", -6.98, [(-3.91, 2.89, 0.65, 2.32, 4)])
    face("E", -2.1, [(-5.68, 0.94, 0.16, 2.27, 0)])
    face("W", -5.68, [(-5.66, 1.46, 0.7, 2.32, 2)])
    face(
        "S",
        -3.42,
        [(3.84, 1.6, 1, 2.2, 2), (7.4, 1.71, 1.47, 2.2, 2), (10, 0.86, 1.47, 2.2, 1)],
    )
    face("E", 11.27, [(0.2, 2.46, 1.41, 2.15, 3)])
    face("W", -9.58, [(-2, 1.08, 0.88, 2.4, 1), (2, 1.08, 0.88, 2.4, 1)])
    m.box(-9.81, -9.18, -0.53, 0.61, -0.3, 5.94, "stone", "#988b7a")
    for x in (-8.99, -6.39, -2.76, 1.1):
        m.box(x - 0.16, x + 0.16, 4.85, 4.93, 0.83, 2.46, "wood", accent)
    m.box(-9.9, -9.09, -0.62, 0.7, 5.88, 6.04, "concrete", "#a99f90")
    for x in (-5.26, -3.98):
        m.box(x - 0.05, x + 0.05, 5.91, 6.04, 0.25, 2.65, "wood", trim)
    for z in (2.97, 3.06, 3.15, 3.24):
        m.box(-4.92, -4.3, 5.85, 5.94, z, z + 0.054, "wood", accent)
