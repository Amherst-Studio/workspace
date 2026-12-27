"""Golden Court southwest. Survey gable and plan, individual entries per Housing
Authority. Brickwork, siding, fenestration and porch layout are designed.
"""

from math import atan2, pi
from mesh import Mesh

TRIM = "#e2dfcd"
FLASH = "#575c59"


def gable(m, length, depth, ridge, peak, slate, infill, lod):
    """Cross-section in survey coordinates. The two slopes meet off centre."""
    x, y = length, depth
    height = lambda t: peak - 0.33 * abs(t - ridge)
    for side in (-1, 1):
        edge = side * (y + 0.23)
        h = height(edge)
        m.extrude(
            [(ridge, peak), (edge, h), (edge, h - 0.12), (ridge, peak - 0.12)],
            -x - 0.3,
            x + 0.3,
            "roof_asphalt",
            slate,
        )
        if not lod:
            m.box(-x - 0.31, x + 0.31, edge - 0.05, edge + 0.05, h - 0.16, h - 0.02, "metal", TRIM)
            for end in (-1, 1):
                j = end * (x - 0.28)
                run = side * (y + 0.08)
                m.box(j - 0.044, j + 0.044, run - 0.044, run + 0.044, 0.12, h - 0.24, "metal", TRIM)
                m.box(j - 0.044, j + 0.044, side * (y + 0.036), edge, h - 0.24, h - 0.15, "metal", TRIM)
                m.box(j - 0.045, j + 0.045, run, side * (y + 0.29), 0.09, 0.18, "metal", TRIM)
                for z in (0.38, 1.84):
                    m.box(j - 0.055, j + 0.055, side * y, side * (y + 0.13), z, z + 0.04, "metal", FLASH)
                a = end * (x + 0.31)
                m.extrude(
                    [(ridge, peak + 0.012), (edge, h + 0.012), (edge, h - 0.15), (ridge, peak - 0.15)],
                    a - 0.025,
                    a + 0.025,
                    "paint",
                    TRIM,
                )
    m.extrude(
        [(-y, 2.3), (y, 2.3), (y, height(y) - 0.09), (ridge, peak - 0.09), (-y, height(-y) - 0.09)],
        -x,
        x,
        "clapboard",
        infill,
    )
    m.box(
        -x - 0.32,
        x + 0.32,
        ridge - 0.115,
        ridge + 0.115,
        peak - 0.055,
        peak + 0.025,
        "roof_asphalt",
        slate,
    )


def wall(span, openings, material, tone, accent, lod):
    """Cut the individually scheduled openings into a continuous wall."""
    w = Mesh()
    box = w.box
    left = -span
    for x, width, sill in sorted(openings):
        a, b = x - width / 2, x + width / 2
        assert left < a < b < span
        door = sill < 0.25
        top = sill + 2.06 if door else 2.11
        box(left, a, 0, 0.15, -1.2, 2.3, material, tone, "lrb")
        box(a, b, 0, 0.15, -1.2, sill, "concrete" if door else material, tone, "lrbu")
        box(a, b, 0, 0.15, top, 2.3, material, tone, "lrbd")
        left = b
        box(
            a,
            b,
            0.095,
            0.13,
            sill,
            top,
            "wood" if door else "glass",
            accent if door else "#455d69",
            "lrbud",
        )
        if lod:
            # Close all four reveals when the projecting casing drops out.
            for j in (a, b):
                box(j - 0.028, j + 0.028, -0.025, 0.1, sill, top, "paint", TRIM, "udb")
            box(a, b, 0, 0.103, sill - 0.03, sill, "paint", TRIM, "lrbdf")
            box(a, b, 0, 0.103, top, top + 0.03, "paint", TRIM, "lrbuf")
            continue
        for j in (a, b):
            box(j - 0.045, j + 0.045, -0.043, 0.115, sill, top, "paint", TRIM, "ud")
        box(a - 0.065, b + 0.065, -0.065, 0.12, top, top + 0.068, "paint", TRIM)
        box(a - 0.06, b + 0.06, -0.105, 0.12, sill - 0.055, sill, "metal" if door else "concrete", TRIM)
        if door:
            box(a + 0.16, b - 0.16, 0.055, 0.09, 1.23, 1.91, "paint", TRIM)
            box(a + 0.20, b - 0.20, 0.045, 0.06, 1.27, 1.87, "glass", "#536c74")
            box(a + 0.15, b - 0.15, 0.066, 0.096, sill + 0.18, 1.03, "paint", accent)
            for j in (a + 0.19, b - 0.21):
                box(j, j + 0.024, 0.048, 0.067, sill + 0.23, 0.97, "wood", accent)
            box(a + 0.18, b - 0.18, 0.051, 0.067, 0.95, 0.98, "wood", accent)
            box(a + 0.16, a + 0.43, 0.036, 0.096, 1.97, 2.045, "metal", FLASH)
            box(a + 0.25, a + 0.51, 0.011, 0.04, 2.01, 2.042, "metal", "#b7b5aa")
            box(b - 0.17, b - 0.085, 0.058, 0.095, 0.87, 1.12, "metal", FLASH)
            box(b - 0.27, b - 0.106, -0.004, 0.06, 0.97, 1.01, "metal", "#c6b693")
            box(a - 0.29, a - 0.13, -0.12, 0, 1.62, 1.91, "lit_glass", "#ffe6b2")
            for z in (1.59, 1.91):
                box(a - 0.315, a - 0.11, -0.14, 0.01, z, z + 0.035, "metal", FLASH)
        else:
            box(
                a,
                b,
                0.032,
                0.09,
                sill + 0.48 * (top - sill),
                sill + 0.48 * (top - sill) + 0.05,
                "paint",
                TRIM,
            )
            for z in (sill + 0.015, top - 0.048):
                box(a, b, 0.03, 0.09, z, z + 0.035, "paint", TRIM)
            if width > 1.2:
                for j in ([x] if width < 1.9 else [a + 0.51, b - 0.51]):
                    box(j - 0.035, j + 0.035, 0.008, 0.085, sill, top, "paint", TRIM, "ud")
    box(left, span, 0, 0.15, -1.2, 2.3, material, tone, "lrb")
    if not lod:
        box(-span, span, -0.032, 0, -1.21, 0.015, "concrete", "#969184")
        for end in (-1, 1):
            e = end * (span - 0.064)
            box(e - 0.065, e + 0.065, -0.045, 0.018, 0.015, 2.34, "paint", TRIM)
            if span < 6 and end == 1:
                for i in range(7):
                    z = 2.89 + i * 0.073
                    box(-0.42, 0.42, -0.056, 0, z, z + 0.05, "metal", FLASH)
    return w


def place(m, body, b, edge):
    a, c = b["ring"][edge], b["ring"][(edge + 1) % 4]
    m.add(body, yaw=atan2(c[1] - a[1], c[0] - a[0]))


NAME = "golden_court_sw"
IDS = ["ma-110377_899894"]


def build(b, lod, m, pieces):
    body = Mesh()

    def brick(span, schedule):
        return wall(span, schedule, "brick", "#a16f57", "#365b57", lod)

    x, y = 17.4, 4.58
    gable(body, x, y, 0.39, 4.14, "#666563", "#d3c8ac", lod)
    # Three pairs of private entries behind open timber screens.
    bays = [-11.55, 0, 11.55]
    front, back = [], []
    for c in bays:
        for s in (-1, 1):
            front.extend([(c + s * 0.99, 1.02, 0.068), (c + s * 3.84, 2.38, 0.64)])
            back.extend([(c + s * 1.43, 0.78, 1.41), (c + s * 4, 1.65, 0.86)])
    north = brick(x, front)
    for c in bays:
        north.box(c - 1.99, c + 1.99, -1.45, 0.02, -0.48, 0.055, "concrete", "#ada899")
        north.box(c - 2, c + 2, -1.29, 0, 2.28, 2.39, "metal", FLASH)
        for j in (-1.84, 0, 1.84):
            north.box(c + j - 0.065, c + j + 0.065, -1.19, -1.06, 0.055, 2.28, "wood", TRIM)
        if not lod:
            for h in (0.2, 2.18):
                north.box(c - 0.048, c + 0.048, -1.08, 0, h, h + 0.084, "wood", "#735239")
            for j in range(6):
                t = -0.15 - j * 0.155
                north.box(c - 0.036, c + 0.036, t - 0.063, t, 0.27, 2.20, "wood", "#977554")
            north.box(c - 2, c + 2, -1.31, -1.28, 2.23, 2.37, "paint", TRIM)
    body.add(north, (0, -y, 0))
    south = brick(x, back)
    for j in (-5.8, 5.8):
        south.box(j - 0.27, j + 0.27, -0.21, 0, 0.72, 1.47, "metal", "#848880")
        south.box(j - 0.04, j + 0.04, -0.11, 0, -0.25, 0.72, "metal", FLASH)
    body.add(south, (0, y, 0), pi)
    body.add(brick(y, [(-2.4, 1.52, 0.85), (1.65, 0.9, 1.22)]), (x, 0, 0), pi / 2)
    body.add(brick(y, [(-1.44, 2.14, 0.71), (2.27, 1, 0.92)]), (-x, 0, 0), -pi / 2)
    # High cluster at the back eave. The cap reads around 5.7 m.
    body.box(-1.07, -0.21, 3.96, 4.56, 2.55, 5.57, "brick", "#94634c")
    body.box(-1.16, -0.12, 3.86, 4.69, 5.57, 5.7, "concrete", "#b6af9f")
    if not lod:
        for j in (-0.85, -0.42):
            body.tube((j, 4.23, 5.7), (j, 4.23, 5.86), 0.14, n=8, slot="metal", color=FLASH)
    place(m, body, b, 3)
