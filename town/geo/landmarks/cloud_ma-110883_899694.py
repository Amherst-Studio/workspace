"""Former branch bank. Scan locates the cupola and three lower roof runs.
Open drive canopy inferred from circulation. Colonial detailing after the operator
image, with its location and all openings designed rather than surveyed.
"""

from math import pi, atan2, hypot
from mesh import Mesh

IDS = ["ma-110883_899694"]
NAME = "loop_drive_office"
ivory = "#fcfcf9"
trim = "#f9f7ef"
green = "#245e58"
patina = "#99bbb0"
glass = "#394a53"
roof = "#64646a"


def build(b, lod, m, pieces):
    office = Mesh()

    # Longitudinal sections, expressed as (west, ridge x, east, ridge height).
    def ridge(a, c, left, x, right, h):
        r = Mesh()
        for edge in (left, right):
            e = h - abs(edge - x) * 0.505
            r.extrude(
                [(-edge, e), (-x, h), (-x, h - 0.16), (-edge, e - 0.16)],
                a,
                c,
                "roof_asphalt",
                roof,
            )
            r.box(
                a + 0.02,
                c - 0.02,
                -edge - 0.06,
                -edge + 0.06,
                e - 0.22,
                e - 0.03,
                "paint",
                trim,
            )
        office.add(r, yaw=pi / 2)

    ridge(-2.51, 7.07, -7.28, -0.33, 6.96, 7.19)
    ridge(-9.97, -2.51, -7.23, -0.55, 6.41, 6.96)
    ridge(6.63, 13.89, -3.79, -0.46, 2.86, 5.36)
    office.poly(
        [(-7.17, -2.5, 3.66), (6.79, -2.5, 3.46), (-0.33, -2.5, 7.11)], "wood", trim
    )
    # Short south roof steps down from the main gable.
    ridge(-11.72, -9.57, -6.76, -3.02, 0.82, 5.45)
    for a, c, y, h, w, s in [
        (1.3, 9.37, 1.14, 6.17, 4.07, 0.57),
        (-8.64, -5.05, -5.92, 5.02, 1.84, 0.68),
    ]:
        for edge in (y - w, y + w):
            z = h - w * s
            office.extrude(
                [(y, h), (edge, z), (edge, z - 0.15), (y, h - 0.15)],
                a,
                c,
                "roof_asphalt",
                roof,
            )
            office.box(
                a + 0.03,
                c - 0.03,
                edge - 0.045,
                edge + 0.045,
                z - 0.194,
                z - 0.037,
                "wood",
                trim,
            )
    # A square vented lantern sits over the highest return.
    x, y = -0.36, -0.43
    for r, a, c, col in [
        (0.84, 6.61, 7.62, ivory),
        (0.95, 7.62, 7.8, trim),
        (0.76, 7.8, 8.94, trim),
        (0.91, 8.94, 9.1, ivory),
    ]:
        office.box(x - r, x + r, y - r, y + r, a, c, "wood", col)
    for j in range(4):
        face = Mesh()
        face.box(-0.54, 0.54, -0.81, -0.76, 7.91, 8.83, "wood", green)
        if not lod:
            for k in range(9):
                z = 7.97 + k * 0.095
                face.box(-0.51, 0.51, -0.865, -0.81, z, z + 0.043, "wood", patina)
        face.poly(
            [(-0.99, -0.99, 9.1), (0.99, -0.99, 9.1), (0, 0, 10.05)],
            "roof_seam",
            patina,
        )
        office.add(face, (x, y, 0), j * pi / 2)
    # Two outer supports leave the covered drive open across the loop.
    office.box(-3.46, 2.55, 6.72, 13.58, 3.35, 3.65, "wood", ivory)
    office.poly(
        [(2.55, 13.58, 3.63), (-3.46, 13.58, 3.63), (-0.46, 13.58, 5.32)],
        "clapboard",
        ivory,
    )
    for k in (-3.13, 2.22):
        for width, a, c in [(0.33, -1.2, 0.63), (0.21, 0.63, 3.1), (0.29, 3.1, 3.35)]:
            office.box(
                k - width, k + width, 13.15 - width, 13.15 + width, a, c, "paint", trim
            )

    def elevation(start, stop, h, lights=(), peak=None, entry=False, service=False):
        x, y = start
        dx = stop[0] - x
        dy = stop[1] - y
        length = hypot(dx, dy)
        w = Mesh()

        def detail(a, c, l, k, d, col, mat="paint", base=0):
            w.box(a, c, -d, -base, l, k, mat, col, skip="b")

        w.poly(
            [(0, 0, -1.2), (length, 0, -1.2), (length, 0, 0.36), (0, 0, 0.36)],
            "concrete",
            "#a59e92",
        )
        w.poly(
            [(0, 0, 0.36), (length, 0, 0.36), (length, 0, h), (0, 0, h)],
            "clapboard",
            ivory,
        )
        detail(0.01, length - 0.01, h - 0.24, h - 0.05, 0.12, trim)
        if peak:
            u, z = peak
            w.poly([(0, 0, h), (length, 0, h), (u, 0, z)], "clapboard", ivory)
            if z - h > 1.2:
                detail(u - 0.42, u + 0.42, h + 0.28, h + 1.04, 0.084, green)
                if not lod:
                    for j in range(7):
                        detail(
                            u - 0.39,
                            u + 0.39,
                            h + 0.32 + j * 0.094,
                            h + 0.36 + j * 0.094,
                            0.124,
                            patina,
                            base=0.084,
                        )

        def sash(u, width, l, k, shutters):
            a = u - width / 2
            c = u + width / 2
            detail(a - 0.093, c + 0.093, l - 0.09, k + 0.09, 0.088, trim)
            detail(a, c, l, k, 0.105, glass, "glass")
            if shutters:
                for left in (a - 0.47, c + 0.12):
                    detail(left, left + 0.35, l - 0.06, k + 0.06, 0.082, green, "wood")
                    if not lod:
                        for j in range(12):
                            z = l + 0.055 + j * (k - l) / 12
                            detail(
                                left + 0.027,
                                left + 0.323,
                                z,
                                z + 0.023,
                                0.104,
                                "#407578",
                                "wood",
                                0.082,
                            )
            if lod:
                return
            for x1 in (a - 0.083, c + 0.017):
                detail(x1, x1 + 0.066, l - 0.03, k + 0.06, 0.184, trim)
            for frac in (1 / 3, 2 / 3):
                v = a + width * frac
                detail(
                    v - 0.014, v + 0.014, l + 0.009, k - 0.009, 0.138, trim, base=0.105
                )
            for j in range(1, 6):
                z = l + (k - l) * j / 6
                detail(
                    a + 0.005,
                    c - 0.005,
                    z - 0.014,
                    z + 0.014,
                    0.155 if j == 3 else 0.13,
                    trim,
                    base=0.105,
                )
            detail(a - 0.14, c + 0.14, l - 0.14, l - 0.049, 0.205, trim)
            detail(a - 0.12, c + 0.12, k + 0.095, k + 0.168, 0.151, trim)

        for u in lights:
            sash(u, 1.13, 0.81, 2.71, True)
        if entry:
            u = length / 2
            for k in (u - 1.045, u + 1.045):
                surround = w
                w = Mesh()
                sash(k, 0.678, 0.7, 2.48, False)
                detail(k - 0.41, k + 0.41, 0.22, 0.56, 0.106, trim)
                surround.add(w, (0, -0.44, 0))
                w = surround
                detail(k - 0.428, k + 0.428, 0.08, 2.73, 0.44, ivory, "clapboard")
                if not lod:
                    detail(k - 0.323, k + 0.323, 0.263, 0.51, 0.57, ivory)
            detail(u - 0.59, u + 0.59, 2.445, 2.61, 0.46, trim)
            detail(u - 0.628, u + 0.628, 0.06, 2.58, 0.097, trim)
            detail(u - 0.506, u + 0.506, 0.089, 2.33, 0.125, "#d4ded8", "wood")
            detail(u - 0.38, u + 0.38, 1.03, 2.18, 0.143, glass, "glass")
            detail(0.07, length - 0.07, -0.55, 0.066, 1.14, "#b8b1a5", "concrete")
            w.extrude(
                [(-0.98, 2.7), (0, 3.09), (0, 2.98), (-0.98, 2.59)],
                -0.09,
                length + 0.09,
                "roof_seam",
                patina,
            )
            if not lod:
                for k in (u - 0.128, u + 0.128):
                    detail(k - 0.014, k + 0.014, 1.04, 2.17, 0.174, trim)
                for k in (1.41, 1.8):
                    detail(u - 0.372, u + 0.372, k - 0.015, k + 0.015, 0.188, trim)
                detail(u - 0.39, u + 0.39, 0.24, 0.86, 0.15, trim)
                detail(u - 0.34, u + 0.34, 0.29, 0.81, 0.167, ivory)
                detail(u + 0.39, u + 0.462, 0.88, 1.09, 0.205, "#b29a5b", "metal")
                detail(u + 0.28, u + 0.44, 0.961, 1.01, 0.26, green, "metal")
                detail(u - 0.42, u + 0.42, 2.36, 2.48, 0.139, "#323a37")
                detail(u - 0.132, u + 0.132, 2.5, 2.59, 0.43, "#ebcb90", "lit_glass")
                for j in range(9):
                    k = 0.04 + j * 0.37
                    w.tube(
                        (k, -0.97, 2.719),
                        (k, 0, 3.107),
                        0.019,
                        slot="metal",
                        color=green,
                    )
        if service:
            detail(0.39, 1.69, -0.03, 2.31, 0.105, trim)
            detail(0.5, 1.58, 0.025, 2.22, 0.137, green)
            detail(0.61, 1.47, 1.06, 2.09, 0.157, glass, "glass")
            if not lod:
                detail(1.96, 2.19, 1.54, 1.97, 0.146, green)
                detail(2, 2.15, 1.61, 1.9, 0.173, "#f3dfaa", "lit_glass")
                detail(1.31, 1.52, 0.91, 0.96, 0.215, "#d6c398", "metal")
                detail(0.28, 1.8, -0.56, 0.006, 0.8, "#afa69b", "concrete")
        if not lod:
            for a in (0.026, length - 0.168):
                detail(a, a + 0.142, 0.31, h - 0.26, 0.067, trim)
            if length > 4:
                detail(0.205, 0.299, 0.01, h - 0.18, 0.147, trim, "metal")
        office.add(w, (x, y, 0), atan2(dy, dx))

    # Survey stations in the local ridge frame. The north line closes behind the canopy.
    elevation(
        (6.61, 6.77), (-6.92, 6.68), 3.61, [1.68, 5.28, 7.81, 11.83], (6.94, 7.08)
    )
    elevation((-6.92, 6.68), (-6.92, -4.42), 3.76, [1.48, 4.12, 6.94, 9.65])
    elevation((-6.92, -4.42), (-8.29, -4.42), 3.83)
    elevation((-8.29, -4.42), (-8.29, -7.44), 3.9, peak=(1.51, 4.94), entry=True)
    elevation((-8.29, -7.44), (-6.42, -7.44), 3.84)
    elevation((-6.42, -7.44), (-6.42, -11.41), 3.72, [1.92])
    elevation((-6.42, -11.41), (0.48, -11.41), 3.65, [1.83, 5.03], (3.4, 5.36))
    elevation((0.48, -11.41), (0.48, -9.61), 3.61)
    elevation((-6.41, -9.62), (6.04, -9.62), 3.58, [8.31, 11.03], peak=(5.86, 6.87))
    elevation((6.04, -9.62), (6.04, -2.55), 3.62, [3.51, 5.89], service=True)
    elevation((6.04, -2.55), (9.02, -2.55), 3.98, [1.49])
    elevation((9.02, -2.55), (9.02, 4.84), 3.98, [1.37, 3.69, 6.01], (3.69, 6.09))
    elevation((9.02, 4.84), (6.61, 4.84), 3.99, [1.2])
    elevation((6.61, 4.84), (6.61, 6.77), 3.62)
    m.add(office, yaw=0.024)
