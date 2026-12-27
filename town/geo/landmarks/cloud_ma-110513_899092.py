"""Field gable. Survey roof sections, designed elevations. See research note."""

from math import pi
from mesh import Mesh


NAME = "field_gable"
IDS = ["ma-110513_899092"]
siding = "clapboard"
wall, trim, accent, shingles = "#81969d #ece7d7 #873e32 #787575".split()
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

    roof(-10.72, -2.06, -4.91, 4.71, -6.16, 4.95, 3.04, 3.27, cross=True)
    roof(-4.41, 5.41, -5.21, 3.77, -1.18, 4.96, 3.13, 3.02)
    roof(5.39, 11.16, -5.39, 2, -2.05, 4.58, 3.15, 2.94)
    roof(0.2, 5.28, 1.31, 7.86, 2.81, 4.01, 2.89, cross=True)
    face(
        "S",
        -4.91,
        [
            (-8.76, 1.53, 1, 2.41, 2),
            (-6.18, 1.89, 0.65, 2.41, 2),
            (-6.21, 1.24, 3.42, 3.94, 4),
        ],
    )
    face(
        "S",
        -5.21,
        [
            (-1.7, 1, 0.32, 2.43, 0),
            (1.08, 1.21, 0.94, 2.43, 1),
            (3.69, 1.21, 0.94, 2.43, 1),
        ],
    )
    face("S", -5.39, [(8.34, 4.59, 0.04, 2.47, -1)])
    face("N", 4.71, [(-8.59, 1.76, 0.85, 2.4, 2), (-4.46, 1.76, 0.85, 2.4, 2)])
    face("N", 3.77, [(-1, 1.28, 1.25, 2.35, 2)])
    face("N", 7.86, [(1.45, 0.99, 0.16, 2.26, 0), (3.66, 2.04, 0.8, 2.29, 2)])
    face("W", 0.2, [(5.72, 2.38, 0.81, 2.29, 3)])
    face("E", 5.28, [(5.37, 3.21, 0.81, 2.29, 4)])
    face("N", 2, [(8.34, 1.88, 1.42, 2.38, 2)])
    face("E", 11.16, [(-3.27, 1.56, 1.3, 2.36, 2), (0.14, 0.97, 0.16, 2.28, 0)])
    face(
        "W",
        -10.72,
        [(-2.66, 1.9, 1, 2.36, 2), (0.22, 0.86, 1.58, 2.36, 1), (2.9, 1.9, 1, 2.36, 2)],
    )
    m.box(-3.11, -2.29, -2.28, -1.46, 3.1, 5.95, "brick", "#985742")
    m.box(-2.73, -0.59, -6.21, -5.13, 2.64, 2.81, "metal", accent)
    for x in (-2.57, -0.82):
        m.box(x, x + 0.09, -6.14, -6.05, -0.12, 2.65, "metal", trim)
    m.box(-3.17, -2.23, -2.34, -1.4, 5.89, 6.04, "stone", "#947e70")
    face("S", -5.21, [(-3.4, 1.13, 1.32, 2.43, 1)])
