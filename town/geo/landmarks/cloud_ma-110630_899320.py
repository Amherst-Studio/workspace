"""Ashlar ranch. Survey roof sections, designed elevations. See research note."""

from math import pi
from mesh import Mesh


NAME = "ashlar_ranch"
IDS = ["ma-110630_899320"]
siding = "clapboard"
wall, trim, accent, shingles = "#98ab9d #f4edd8 #394f49 #93918a".split()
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

    roof(-12.1, -6.8, -4, 3.73, -0.49, 4.63, 3.14)
    roof(-6.85, 2.32, -4.43, 4.57, -0.3, 4.96, 3.01, 3.09)
    roof(2.28, 10.86, -5.84, 3.95, -1.75, 5.3, 3.34, 3.18)
    roof(0.04, 4.38, 2, 6.82, 2.21, 4.19, 3.14, cross=True)
    face("S", -4, [(-9.58, 3.46, 0.04, 2.41, -1)])
    face(
        "S",
        -4.43,
        [
            (-5.52, 1.42, 1.1, 2.42, 2),
            (-2.92, 1, 0.32, 2.45, 0),
            (0.14, 2.42, 0.78, 2.42, 2),
        ],
    )
    face("S", -5.84, [(5.34, 3.75, 0.61, 2.49, 3), (9.38, 0.97, 1.12, 2.49, 1)])
    m.box(2.29, 10.83, -5.92, -5.841, -0.4, 0.49, "stone", "#988675")
    m.box(-4.36, -1.54, -5.63, -4.4, 2.66, 2.83, "wood", trim)
    for x in (-4.21, -1.72):
        m.box(x, x + 0.1, -5.54, -5.44, -0.1, 2.68, "metal", accent)
    face("W", -12.1, [(-1.58, 1.56, 1.27, 2.32, 2), (1.64, 0.8, 1.32, 2.32, 1)])
    face("E", 10.86, [(-3.73, 1.77, 0.95, 2.36, 2), (0.85, 2.14, 0.95, 2.36, 2)])
    face("N", 6.82, [(1.1, 0.92, 0.32, 2.42, 0), (3, 1.64, 0.86, 2.42, 2)])
    face("N", 3.95, [(6.4, 1.62, 0.9, 2.41, 2), (9.1, 1, 0.9, 2.41, 1)])
    face("N", 4.57, [(-4.7, 2.65, 1.17, 2.41, 3), (-1.34, 0.86, 1.6, 2.41, 1)])
    face("N", 3.73, [(-9.5, 1.36, 1.3, 2.32, 2)])
    m.box(-4.43, -3.56, -1.14, -0.44, 3, 6.03, "brick", "#995f48")
    for x in (-4.21, -1.72):
        m.box(x - 0.05, x + 0.15, -5.59, -5.39, -0.12, 0.29, "stone", "#988675")
    m.box(-4.51, -3.48, -1.22, -0.36, 5.94, 6.11, "concrete", "#988675")
    for x in (3.21, 7.49):
        m.box(x - 0.12, x + 0.12, -5.97, -5.85, 0.57, 2.61, "wood", accent)
