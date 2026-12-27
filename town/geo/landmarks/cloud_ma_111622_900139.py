"""Russell Street ranch and west porch.
MEASURED  USGS MA_Western_1_B24, gable break, chimney and two lower shed planes.
FOUND  MLS 72095717 front and west return, 2025 MassGIS aerial (links in research).
INFERRED  Step count, ramp run, sash dimensions and posts.
MADE UP  East and rear openings, service fittings and detail behind shrubs.
"""

from math import atan2, pi
from mesh import Mesh

IDS = ["ma-111622_900139"]
NAME = "russell_offset_ranch"


def build(b, lod, m, pieces):
    house = Mesh()
    box = house.box
    white, siding, slate = "#eceae5", "#c8c5bf", "#383d48"
    roof, base, glass = "#4a4945", "#87837c", "#39444c"
    # Local x follows the ridge east. Positive y faces the highway.
    main = [(-2.32, 3.61), (1.11, 5.05), (6.03, 3.00)]
    house.extrude(
        [(-2.32, 0.53), *main, (6.03, 0.53)], -3.70, 7.65, "clapboard", siding
    )
    box(-3.70, 7.65, -2.32, 6.03, -0.24, 0.53, "concrete", base)
    house.extrude(
        [(-6.05, 0.42), (-6.05, 2.53), (-2.32, 3.61), (-2.32, 0.42)],
        -3.70,
        4.10,
        "clapboard",
        "#c7c4bd",
    )
    box(-3.70, 4.10, -6.05, -2.32, -0.42, 0.42, "concrete", base)

    def sheet(x0, x1, a, h, b, k):
        house.extrude(
            [(a, h), (b, k), (b, k - 0.14), (a, h - 0.14)],
            x0,
            x1,
            "roof_asphalt",
            roof,
            caps=False,
        )
        for x in (x0 - 0.048, x1):
            house.extrude(
                [(a, h), (b, k), (b, k - 0.19), (a, h - 0.19)],
                x,
                x + 0.048,
                "paint",
                white,
            )

    sheet(-3.97, 7.93, 1.11, 5.17, 6.36, 2.99)
    sheet(-3.97, 7.93, -2.32, 3.73, 1.11, 5.17)
    sheet(-3.97, 4.34, -6.35, 2.55, -2.32, 3.73)
    for l, r, y, z in [
        (-3.97, 7.93, 6.36, 2.99),
        (-3.97, 4.34, -6.35, 2.55),
        (4.34, 7.93, -2.32, 3.73),
    ]:
        box(
            l - 0.018,
            r + 0.018,
            y - 0.064,
            y + 0.064,
            z - 0.18,
            z - 0.025,
            "paint",
            white,
        )
    box(-0.28, 0.39, 0.57, 1.08, 4.71, 5.52, "brick", "#774c40")
    box(-0.33, 0.44, 0.52, 1.13, 5.52, 5.60, "concrete", "#756e67")
    house.tube(
        (0.47, 3.94, 3.86),
        (0.47, 3.94, 4.33),
        0.064,
        n=8,
        slot="metal",
        color="#444444",
    )

    # Each wall uses its own outward-facing window frame coordinates.
    def sash(x, y, angle, w, sill, head, shutters=False, panes=1):
        s = Mesh()
        h = w / 2
        s.box(-h, h, -0.028, 0.01, sill, head, "glass", glass)
        for u in (-h, h):
            s.box(u - 0.044, u + 0.044, -0.125, 0, sill, head, "paint", white, skip="b")
            if shutters:
                a = u + (0.21 if u > 0 else -0.21)
                s.box(a - 0.15, a + 0.15, -0.073, 0, sill, head, "paint", slate)
                if not lod:
                    for j in range(16):
                        z = sill + 0.07 + j * (head - sill - 0.14) / 15
                        s.box(
                            a - 0.119,
                            a + 0.119,
                            -0.085,
                            -0.072,
                            z,
                            z + 0.022,
                            "paint",
                            "#454950",
                        )
        for z in (sill, head):
            s.box(
                -h - 0.07,
                h + 0.07,
                -0.15,
                0,
                z - 0.04,
                z + 0.04,
                "paint",
                white,
                skip="b",
            )
        if not lod:
            for j in range(1, panes):
                u = -h + w * j / panes
                s.box(u - 0.026, u + 0.026, -0.08, -0.028, sill, head, "paint", white)
            for j in range(1, 4):
                z = sill + (head - sill) * j / 4
                s.box(
                    -h,
                    h,
                    -0.071,
                    -0.028,
                    z - 0.016,
                    z + 0.016,
                    "paint",
                    white,
                    skip="b",
                )
        house.add(s, (x, y, 0), angle)

    sash(5.42, 6.03, pi, 1.03, 1.05, 2.48, True)
    sash(1.35, 6.03, pi, 0.86, 1.30, 2.48, True)
    sash(-2.36, 6.03, pi, 1.80, 0.98, 2.48, True, 3)
    sash(-3.70, 4.47, -pi / 2, 0.84, 1.16, 2.47, True)
    sash(-3.70, 0.30, -pi / 2, 1.22, 1.37, 2.50, False, 2)
    sash(7.65, 3.83, pi / 2, 1.22, 1.08, 2.45, True)
    sash(7.65, 0.24, pi / 2, 0.93, 1.16, 2.45)
    sash(4.10, -4.14, pi / 2, 1.44, 0.88, 2.11, False, 2)
    sash(5.93, -2.32, 0, 1.28, 1.25, 2.51)
    sash(-1.92, -6.05, 0, 1.47, 0.85, 2.14, False, 2)
    sash(1.55, -6.05, 0, 2.08, 0.24, 2.28, False, 2)
    # Rear grade is about -0.078 m across the slider approach.
    box(0.37, 2.73, -6.85, -6.05, -0.44, 0.24, "concrete", base)
    box(0.37, 2.73, -7.20, -6.85, -0.44, 0.08, "concrete", base)

    # Recessed storm leaf, dark screen and three courses of front steps.
    box(-0.71, 0.29, 6.03, 6.08, 0.53, 2.65, "wood", white)
    box(-0.59, 0.17, 6.08, 6.10, 1.30, 2.50, "glass", "#423f41")
    for x in (-0.73, 0.31):
        box(x - 0.05, x + 0.05, 6.03, 6.17, 0.53, 2.73, "paint", "#c5c3b9")
    box(-0.81, 0.39, 6.03, 6.19, 2.65, 2.74, "paint", "#c5c3b9")
    # Four rises from the walk at -0.119 m to the landing at +0.54 m.
    for start, end, level in (
        (6.03, 6.65, 0.540),
        (6.65, 6.95, 0.375),
        (6.95, 7.25, 0.210),
        (7.25, 7.55, 0.045),
    ):
        box(-1.04, 0.62, start, end, -0.32, level, "concrete", "#96918a")
    # Open west cover. The driveway continues outside the post line.
    porch = Mesh()
    porch.extrude(
        [(7.74, 2.54), (3.68, 3.43), (3.68, 3.26), (7.74, 2.37)],
        -6.21,
        2.92,
        "roof_asphalt",
        roof,
    )
    porch.extrude(
        [(7.68, 2.39), (3.69, 3.27), (3.69, 2.39)], 2.84, 2.93, "clapboard", siding
    )
    house.add(porch, yaw=pi / 2)
    box(-7.81, -7.69, -6.24, 2.95, 2.34, 2.52, "paint", white)
    for y, z in [(2.65, -0.28), (-1.56, -0.34), (-5.90, -0.39)]:
        box(-7.59, -7.45, y - 0.07, y + 0.07, z, 2.45, "paint", white)
    box(-4.83, -3.70, -5.84, -2.93, -0.39, 0.04, "concrete", base)
    box(-3.78, -3.69, -2.27, -1.29, 0.265, 2.365, "paint", white)
    box(-3.80, -3.78, -2.15, -1.41, 1.28, 2.24, "glass", glass)
    box(-5.17, -3.7, -2.65, -0.91, -0.32, 0.265, "concrete", base)
    house.extrude(
        [(-0.91, 0.265), (2.80, -0.045), (2.80, -0.26), (-0.91, 0.115)],
        -5.17,
        -3.95,
        "concrete",
        base,
    )
    # Blend the level ramp end into the crossfall without widening into the drive.
    # Use two planar triangles for the change in crossfall.
    a, b = (-5.17, 2.80, -0.045), (-3.95, 2.80, -0.045)
    c, d = (-3.95, 3.35, -0.062), (-5.17, 3.35, -0.088)
    house.poly([a, b, c], "concrete", base)
    house.poly([a, c, d], "concrete", base)
    foot = [(x, y, -0.26) for x, y, _ in (a, b, c, d)]
    for i, (left, right) in enumerate(((a, b), (b, c), (c, d), (d, a))):
        house.poly([foot[i], foot[(i + 1) % 4], right, left], "concrete", base)
    house.poly(foot[::-1], "concrete", base)
    for x in (-5.13, -4.00):
        house.tube(
            (x, -0.91, 1.145), (x, 2.80, 0.835), 0.038, n=6, slot="metal", color=white
        )
        for y in (-0.91, 0.95, 2.80):
            z = 0.265 - (y + 0.91) * 0.08356
            box(
                x - 0.033,
                x + 0.033,
                y - 0.033,
                y + 0.033,
                z - 0.05,
                z + 0.88,
                "metal",
                white,
            )
    # White rake trim, gable louvres and square rain leaders.
    for x, y, top, bottom in [
        (-3.58, 6.14, 2.89, -0.07),
        (7.54, 6.14, 2.89, -0.14),
        (4.01, -6.15, 2.47, -0.37),
        (-7.60, -6.09, 2.43, -0.38),
    ]:
        box(x - 0.046, x + 0.046, y - 0.05, y + 0.05, bottom, top, "paint", white)
        if not lod:
            house.tube(
                (x, y, top - 0.24),
                (x, y + (0.2 if y > 0 else -0.2), top),
                0.05,
                n=6,
                slot="paint",
                color=white,
            )
    box(-3.76, -3.69, 0.85, 1.40, 4.06, 4.55, "paint", "#989792")
    for j in range(6):
        z = 4.07 + 0.081 * j
        box(-3.79, -3.75, 0.83, 1.42, z, z + 0.038, "paint", white)
    box(-0.77, 0.35, 6.06, 6.27, 0.54, 0.565, "metal", "#b4ada3")
    # Wrought rails fastened through the landing.
    for x in (-0.97, 0.55):
        for y in (6.13, 6.58):
            box(
                x - 0.024,
                x + 0.024,
                y - 0.024,
                y + 0.024,
                0.51,
                1.39,
                "metal",
                "#373639",
            )
        box(x - 0.026, x + 0.026, 6.09, 6.62, 1.39, 1.43, "metal", "#373639")
        if not lod:
            for j in range(1, 6):
                y = 6.13 + 0.075 * j
                box(
                    x - 0.011,
                    x + 0.011,
                    y - 0.011,
                    y + 0.011,
                    0.54,
                    1.39,
                    "metal",
                    "#373639",
                )
    if not lod:
        # Storm door kick panel, fluted surround, pull and porch light.
        box(-0.61, 0.19, 6.08, 6.12, 0.64, 1.21, "paint", "#deded9")
        for x in (-0.612, 0.19):
            box(x - 0.027, x + 0.027, 6.10, 6.15, 1.26, 2.54, "paint", white)
        for z in (1.27, 2.52):
            box(-0.59, 0.17, 6.10, 6.156, z - 0.029, z + 0.029, "paint", white)
        for j in range(8):
            x = -0.56 + j * 0.10
            box(x - 0.034, x + 0.034, 6.101, 6.14, 2.435, 2.50, "paint", white)
        box(0.194, 0.244, 6.08, 6.18, 1.41, 1.59, "metal", "#574e42")
        house.tube(
            (0.22, 6.18, 1.5),
            (0.091, 6.18, 1.5),
            0.02,
            n=8,
            slot="metal",
            color="#b6a371",
        )
        box(-0.94, -0.84, 6.03, 6.22, 2.13, 2.22, "metal", "#363334")
        box(-0.955, -0.825, 6.18, 6.32, 1.99, 2.19, "glass", "#e7ddbf")
        for z in (1.96, 2.19):
            box(-0.99, -0.79, 6.16, 6.35, z, z + 0.04, "metal", "#383639")
        house.tube(
            (-0.89, 6.25, 2.23),
            (-0.89, 6.25, 2.35),
            0.129,
            0.025,
            n=6,
            slot="metal",
            color="#383639",
        )
        # Service conduit at rear and small side entry surround.
        box(3.23, 3.54, -6.19, -6.04, 1.16, 1.63, "metal", "#928e85")
        house.tube(
            (3.38, -6.12, -0.28),
            (3.38, -6.12, 1.16),
            0.032,
            n=6,
            slot="metal",
            color="#737574",
        )
        for y in (-2.28, -1.28):
            box(-3.85, -3.7, y - 0.041, y + 0.041, 0.26, 2.39, "paint", white)
        box(-3.86, -3.7, -2.34, -1.22, 2.39, 2.47, "paint", white)
    m.add(house, yaw=atan2(3.67, 10.74))
