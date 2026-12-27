"""Rail trail ranch. Modern photograph on p21, not the adjacent historic image.
East glazing, dark garage surround and roof lights observed. Other openings inferred.
"""

from mesh import Mesh
from math import cos, sin, hypot, atan2

NAME = "cloud_ma_109556_899754"
IDS = ["ma-109556_899754"]
SIDING = "#dee4db"
PLUM = "#342137"
SNOW = "#f5f5ed"
DARK = "#353335"
GLASS = "#283534"
SHINGLE = "#545548"


def build(b, lod, m, pieces):
    a = 1.62295025
    r = [(x * cos(a) + y * sin(a), y * cos(a) - x * sin(a)) for x, y in b["ring"]]
    h = Mesh()
    box = h.box

    def run(i, head, lights):
        x, y = r[i]
        X, Y = r[(i + 1) % 12]
        w = Mesh()
        L = hypot(Y - y, X - x)
        paint = DARK if i == 10 else SIDING

        def rect(l, u, z, t, col=paint, d=0, slot="clapboard"):
            w.poly([(l, d, z), (u, d, z), (u, d, t), (l, d, t)], slot, col)

        base = -0.13 if i == 10 else 0.22
        rect(0, L, -0.61, base, "#8c8a82", 0, "concrete")
        start = 0
        for p, width, kind in lights:
            l = p - width / 2
            u = p + width / 2
            z, t = (
                (base, base + 2.16)
                if kind in ("entry", "bay")
                else (1.19, min(head - 0.24, 2.46))
            )
            if kind == "bay":
                z = 0.036 if p < 3 else -0.048
                t = z + 2.16
            rect(start, l, base, head)
            if z > base:
                rect(l, u, base, z - 0.065 if kind == "bay" else z)
            rect(l, u, t, head)
            glass = kind in ("pair", "triple", "single")
            rect(
                l,
                u,
                z,
                t,
                GLASS if glass else SNOW,
                0.125,
                "glass" if glass else "wood",
            )
            for q in (l, u):
                w.box(
                    q - 0.057,
                    q + 0.057,
                    -0.053,
                    0.142,
                    z,
                    t,
                    "wood",
                    "#bfc1b9" if kind == "entry" else SNOW,
                    "b",
                )
            w.box(l - 0.06, u + 0.06, -0.084, 0.147, t, t + 0.078, "wood", SNOW, "b")
            w.box(
                l - 0.084,
                u + 0.084,
                -0.125,
                0.14,
                z - 0.065,
                z,
                "stone",
                "#d3d0c6",
                "b",
            )
            if kind == "bay":
                # Threshold front and apron share an edge. Sampled drive falls north.
                mm = (14, -5, -23, -41, -60) if p < 3 else (-72, -89, -108, -130, -152)
                outer = [(p + (k - 2) * 0.735, -0.594, (v + 6) / 1000)
                         for k, v in enumerate(mm)]
                inner = [(q, -0.125, z) for q, _, _ in outer]
                for k in range(4):
                    w.poly([outer[k], outer[k+1], inner[k+1]], "concrete", "#a09e97")
                    w.poly([outer[k], inner[k+1], inner[k]], "concrete", "#a09e97")
                for a1, a2 in [(inner[0], outer[0]), *zip(outer, outer[1:]),
                               (outer[-1], inner[-1])]:
                    w.poly([(*a1[:2], -0.34), (*a2[:2], -0.34), a2, a1],
                           "concrete", "#a09e97")
                for j in range(5):
                    q = l + 0.18 + j * 0.51
                    rect(q, q + 0.39, 1.25, 1.59, "#192326", 0.09, "glass")
                if not lod:
                    for j in range(1, 5):
                        q = z + 0.427 * j
                        rect(l, u, q, q + 0.016, "#929790", 0.101, "metal")
                    for j in range(4):
                        for k in (0, 1, 2, 4):
                            q = l + 0.11 + j * 0.66
                            rect(
                                q,
                                q + 0.54,
                                z + 0.08 + 0.424 * k,
                                z + 0.35 + 0.424 * k,
                                "#e3e3de",
                                0.112,
                                "wood",
                            )
            if kind in ("pair", "triple"):
                for q in (l - 0.53, u + 0.09):
                    w.box(
                        q,
                        q + 0.44,
                        -0.085,
                        -0.01,
                        z - 0.04,
                        t + 0.04,
                        "metal",
                        PLUM,
                        "b",
                    )
            if glass and not lod:
                n = {"pair": 2, "triple": 3, "single": 1}[kind]
                for k in range(1, n):
                    q = l + width * k / n
                    w.box(
                        q - 0.05,
                        q + 0.05,
                        -0.02,
                        0.14,
                        z + 0.01,
                        t - 0.01,
                        "wood",
                        SNOW,
                        "b",
                    )
                for k in range(1, n * 3):
                    if k % 3:
                        q = l + width * k / (n * 3)
                        w.box(
                            q - 0.009,
                            q + 0.009,
                            0.082,
                            0.129,
                            z + 0.018,
                            t - 0.018,
                            "wood",
                            SNOW,
                            "b",
                        )
                for k in range(1, 5):
                    q = z + (t - z) * k / 5
                    w.box(l, u, 0.06, 0.11, q - 0.012, q + 0.012, "wood", SNOW, "b")
            start = u
        rect(start, L, base, head)
        w.box(0, L, -0.094, 0.02, head - 0.13, head, "wood", SNOW, "bu")
        h.add(w, (x, y, 0), atan2(Y - y, X - x))

    run(
        8,
        3.08,
        [
            (2.45, 1.98, "pair"),
            (5.97, 1.98, "pair"),
            (9.68, 1.83, "entry"),
            (13.67, 2.83, "triple"),
        ],
    )
    run(10, 2.93, [(1.89, 2.78, "bay"), (5.33, 2.78, "bay")])
    run(11, 2.92, [(2.2, 1, "single"), (5.76, 1, "single")])
    run(0, 2.92, [])
    run(1, 2.4, [])
    run(2, 2.4, [(2.4, 2, "pair")])
    run(3, 2.86, [])
    run(4, 2.89, [(1.91, 1.1, "single"), (5.13, 2.16, "pair"), (7.88, 0.88, "single")])
    run(5, 2.91, [(1.69, 1.08, "single")])
    run(6, 3.08, [(1.61, 1.12, "single"), (4.87, 1.12, "single")])
    run(7, 3.08, [(2.64, 0.94, "single"), (6.52, 1.04, "single")])
    run(9, 3.09, [])

    # Shallow front slope, extended rear plane and lower garage ridge.
    def roof(l, u, y, z, Y, Z):
        h.extrude(
            [(y, z - 0.15), (Y, Z - 0.15), (Y, Z), (y, z)],
            l,
            u,
            "roof_asphalt",
            SHINGLE,
        )

    roof(-12.03, 4.53, -7.02, 3.12, -1.94, 4.83)
    roof(-12.03, -4.99, -1.94, 4.83, 3.58, 3.12)
    roof(-4.99, 4.48, -1.94, 4.83, 6.89, 2.96)
    # West pitch break, facing the steeper roof. Meet both lower skins.
    h.poly(
        [(-4.99, -1.94, 4.68), (-4.99, 3.58, 4.68 - 5.52 * 1.87 / 8.83),
         (-4.99, 3.58, 2.97)],
        "clapboard", SIDING,
    )
    roof(4.12, 11.84, -4.61, 2.99, -0.28, 4.52)
    roof(4.12, 11.84, -0.28, 4.52, 4.98, 2.98)
    roof(3.87, 9.28, 4.57, 3.21, 7.89, 2.45)
    for x, points in [
        (-11.65, [(3.24, 3.07), (-1.94, 4.76), (-6.57, 3.07)]),
        (11.45, [(-4.15, 2.9), (-0.28, 4.46), (4.65, 2.9)]),
    ]:
        h.poly([(x, Y, Z) for Y, Z in reversed(points)], "clapboard", SIDING)
    box(-5.22, -5.12, 3.22, 6.58, 2.81, 2.95, "clapboard", SIDING)
    box(4.11, 4.28, -6.56, 4.2, 3.04, 3.14, "wood", SNOW)
    box(3.13, 4.03, -4.81, -3.98, 3.47, 5.14, "brick", "#82513e")
    box(3.08, 4.08, -4.86, -3.93, 5.13, 5.27, "brick", "#654339")
    for x in (-0.79, 1.78):
        # Flashing follows the shingle pitch. The pane sits on a raised metal lip.
        for pad, base, rise, col, slot in [
            (0.08, 0, 0.087, DARK, "metal"),
            (0, 0.087, 0.108, "#90a7b5", "glass"),
        ]:
            top = [
                (x + dx, y, 4.83 + (y + 1.94) * 1.71 / 5.08 + rise)
                for dx, y in [
                    (-0.39 - pad, -3.59 - pad),
                    (0.39 + pad, -3.59 - pad),
                    (0.39 + pad, -2.51 + pad),
                    (-0.39 - pad, -2.51 + pad),
                ]
            ]
            h.poly(top, slot, col)
            foot = [(x0, y, z - rise + base) for x0, y, z in top]
            for j in range(4):
                h.poly([foot[j-1], foot[j], top[j], top[j-1]], "metal", DARK)
    for x in (-2.69, -1.27):
        box(x - 0.13, x + 0.13, -6.551, -6.43, 1.14, 2.29, "glass", GLASS)
    box(-2.52, -1.44, -6.59, -6.43, 0.23, 2.36, "wood", "#dfded2")
    box(-3.25, -0.71, -7.66, -6.51, -0.49, 0.109, "concrete", "#918d80")
    box(-3.16, -0.8, -7.32, -6.49, 0.1, 0.222, "stone", "#b3ae9f")
    h.poly(
        [(4.26, -6.57, 3.08), (4.26, -1.94, 4.78), (4.26, 4.22, 3.08)][::-1],
        "clapboard",
        SIDING,
    )
    h.poly(
        [(-5.2, 3.25, 2.9), (-5.2, 3.25, 3.70), (-5.2, 6.59, 2.9)],
        "clapboard",
        SIDING,
    )
    # Recessed sidelights and jambs either side of the light panel door.
    for x in (-2.55, -1.41):
        box(x - 0.039, x + 0.039, -6.64, -6.42, 0.24, 2.37, "wood", "#e2dfd0")
    if not lod:
        for x in (-2.69, -1.27):
            for z in (1.17, 1.53, 1.89, 2.26):
                box(
                    x - 0.119,
                    x + 0.119,
                    -6.593,
                    -6.535,
                    z - 0.016,
                    z + 0.016,
                    "wood",
                    SNOW,
                )
        for x in (-2.23, -1.73):
            for z in (0.31, 1.1, 1.93):
                box(
                    x - 0.205,
                    x + 0.205,
                    -6.611,
                    -6.566,
                    z,
                    z + (0.32 if z > 1.9 else 0.68),
                    "wood",
                    "#d6d3c5",
                )
        h.tube(
            (-1.55, -6.58, 1.21),
            (-1.55, -6.76, 1.21),
            0.039,
            0.055,
            slot="metal",
            color="#805b30",
        )
        for x in (-3.15, -0.82):
            box(x - 0.064, x + 0.064, -6.76, -6.54, 1.83, 2.14, "metal", DARK)
            box(x - 0.058, x + 0.058, -6.81, -6.75, 1.88, 2.09, "glass", "#ebdebb")
        for x in (-3.17, -0.79):
            h.tube((x, -7.39, -0.35), (x, -7.39, 1.01), 0.026, slot="metal", color=DARK)
            h.tube((x, -7.39, 1.01), (x, -6.53, 1.15), 0.029, slot="metal", color=DARK)
    for x in (-11.62, 4.19):
        h.tube((x, -6.63, -0.42), (x, -6.63, 3.07), 0.043, slot="metal", color=SIDING)
    # Close the two shed returns under their pitched outriggers.
    for x, sgn in [(4, -1), (9, 1)]:
        h.poly(
            [(x, 4.63, 2.32), (x, 7.63, 2.32), (x, 7.63, 2.47), (x, 4.63, 3.14)][::sgn],
            "clapboard",
            SIDING,
        )
    h.poly(
        [
            (4.46, 4.66, 2.85),
            (4.46, -1.94, 4.78),
            (4.46, -1.94, 4.15),
            (4.46, 4.66, 2.76),
        ],
        "wood",
        SIDING,
    )
    m.add(h, yaw=a)
