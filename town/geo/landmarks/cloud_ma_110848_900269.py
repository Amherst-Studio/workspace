"""See out/research/ma-110848_900269.md for survey, sources and designed elevations."""

from math import pi
from mesh import Mesh

NAME = "farm_cape"
IDS = ["ma-110848_900269"]
WALL, ROOF, ACCENT = "#e1ded5", "#85847e", "#faf8ec"
TRIM, GLASS = "#eee9dc", "#39444c"


def build(b, lod, m, pieces):
    house = Mesh()
    box = house.box

    def gable(left, right, front, peak, rear, cross=False, material="roof_asphalt", tint=ROOF):
        # Cross spans use (north, -east) and turn about the site origin.
        part = Mesh()
        y, z = front
        v, t = rear
        r, h = peak
        base = 0.24 if cross else 0.21
        part.box(left, right, y, v, -1.25 if cross else -1.15, base, "concrete", "#948e82")
        part.extrude(
            [(y, base), (v, base), (v, t - 0.12), (r, h - 0.12), (y, z - 0.12)],
            left,
            right,
            "clapboard",
            WALL,
        )
        for a, c, e, f in [(y, z, r, h), (v, t, r, h)]:
            edge = a + (-0.24 if a < r else 0.24)
            low = c - 0.24 * (h - c) / abs(r - a)
            profile = [(edge, low - 0.14), (e, f - 0.14), (e, f), (edge, low)]
            part.extrude(profile, left - 0.18, right + 0.18, material, tint)
            part.box(left - 0.21, right + 0.21, edge - 0.04, edge + 0.04, low - 0.17, low, "paint", TRIM)
            if not lod:
                for x in (left - 0.2, right + 0.18):
                    part.extrude(profile, x, x + 0.02, "paint", TRIM)
                for x in (left + 0.07, right - 0.07):
                    part.box(x - 0.065, x + 0.065, a - 0.045, a + 0.045, 0.22, c - 0.16, "paint", TRIM)
        house.add(part, yaw=pi / 2 if cross else 0)

    def sash(x, y, z=1, w=1, h=1.28, turn=0, lights=1):
        frame = Mesh()
        a = w / 2
        if lod:
            frame.box(-a - 0.06, a + 0.06, -0.03, 0.01, -0.06, h + 0.07, "paint", TRIM)
            frame.box(-a, a, -0.05, -0.028, 0, h, "glass", GLASS)
            house.add(frame, (x, y, z), turn * pi / 2)
            return
        frame.box(-a, a, -0.035, 0.02, 0.006, h - 0.006, "glass", GLASS)
        frame.box(-a - 0.08, a + 0.08, -0.135, 0.01, -0.07, 0.01, "paint", TRIM)
        frame.box(-a - 0.065, a + 0.065, -0.105, 0.015, h, h + 0.09, "paint", TRIM)
        for u in (-a, a):
            frame.box(u - 0.045, u + 0.045, -0.096, 0.024, -0.012, h + 0.014, "paint", TRIM)
        for j in range(1, lights):
            u = -a + j * w / lights
            frame.box(u - 0.04, u + 0.04, -0.09, -0.03, -0.02, h + 0.022, "paint", TRIM)
        if not lod:
            frame.box(-a, a, -0.08, -0.032, h * 0.48, h * 0.48 + 0.055, "paint", TRIM)
            for j in range(lights):
                u = -a + (j + 0.5) * w / lights
                frame.box(u - 0.014, u + 0.014, -0.061, -0.03, h * 0.51, h + 0.01, "paint", TRIM)
        house.add(frame, (x, y, z), turn * pi / 2)

    def entry(x, y, color, turn=0, base=0.36):
        door = Mesh()
        d = door.box
        d(-0.5, 0.5, -0.065, 0.02, 0, 2.1, "paint", color)
        d(-0.34, 0.34, -0.09, -0.06, 1.2, 1.93, "glass", GLASS)
        for u in (-0.55, 0.55):
            d(u - 0.06, u + 0.06, -0.15, 0.015, -0.012, 2.12, "paint", TRIM)
        d(-0.68, 0.68, -0.18, 0.01, 2.11, 2.24, "paint", TRIM)
        if not lod:
            for u in (-0.205, 0.205):
                d(u - 0.16, u + 0.16, -0.083, -0.06, 0.15, 1, "paint", color)
                d(u * 0.55 - 0.016, u * 0.55 + 0.016, -0.105, -0.08, 1.19, 1.94, "paint", TRIM)
            d(0.36, 0.42, -0.165, -0.06, 0.88, 1.03, "metal", "#ad884d")
            d(0.78, 0.98, -0.22, 0.01, 1.52, 1.84, "paint", "#f3d6a2")
            d(0.75, 1.01, -0.25, 0.02, 1.84, 1.92, "metal", "#393739")
        house.add(door, (x, y, base), turn * pi / 2)

    def bay(x, y, w, h):
        box(x - w / 2, x + w / 2, y - 0.055, y + 0.01, -0.08, h, "paint", TRIM)
        box(x - w / 2 - 0.1, x + w / 2 + 0.1, y - 0.15, y + 0.02, h, h + 0.14, "paint", ACCENT)
        for u in (x - w / 2, x + w / 2):
            box(u - 0.065, u + 0.065, y - 0.13, y + 0.03, 0, h + 0.01, "paint", ACCENT)
        if not lod:
            for j in range(1, 5):
                box(
                    x - w / 2,
                    x + w / 2,
                    y - 0.067,
                    y - 0.053,
                    j * h / 5,
                    j * h / 5 + 0.022,
                    "paint",
                    "#827e78",
                )
            for j in range(6):
                u = x + w * (j - 2.5) / 6
                box(
                    u - w * 0.068, u + w * 0.068, y - 0.081, y - 0.05, h * 0.83, h * 0.96, "glass", GLASS
                )

    # Full-width raised south face behind the porch and a continuous north slope.
    gable(-11.8, -1.37, (-6.05, 6.26), (-1.88, 7.94), (3.85, 5.69))
    gable(-1.35, 13.46, (-2.53, 3.01), (1.03, 4.8), (6.43, 1.85), material="roof_seam", tint="#ad8972")
    box(2.8, 13, 6.36, 7.36, -0.9, 1.54, "clapboard", WALL)
    box(2.64, 13.14, 6.29, 7.56, 1.54, 1.69, "roof_seam", "#85644d")
    house.extrude([(-5.72, -1), (1, -1), (1, 4.15), (-5.72, 3.33)], -1.39, 0.91, "clapboard", WALL)
    house.extrude(
        [(-5.94, 3.15), (-1.45, 4.07), (-1.45, 4.21), (-5.94, 3.29)], -1.89, 1.14, "roof_asphalt", ROOF
    )
    sash(-0.43, -5.72, 1.21, 1.73, 1.28, lights=2)
    sash(0.91, -4.21, 1.3, 1.61, 1.12, 1, 2)
    for x in (4.03, 9.84):
        bay(x, -2.53, 4.43, 2.56)
    for y in (-0.57, 2.87):
        sash(13.46, y, 1.75, 1.36, 0.78, 1, 3)
    for x in (4.41, 8.05, 11.49):
        sash(x, 7.36, 0.73, 1.32, 0.55, 2, 2)
    for x in (-9.71, -3.67):
        sash(x, -6.05, 1.16, 1.89, 1.53, lights=2)
    for x in (-9.33, -6.73, -4.13):
        sash(x, -6.05, 4.24, 0.99, 1.43)
    entry(-6.76, -6.05, "#384640", base=0.65)
    box(-11.74, -1.84, -8.34, -6.04, -0.71, 0.65, "paint", "#aba598")
    house.extrude(
        [(-8.86, 3.22), (-5.87, 3.98), (-5.87, 4.14), (-8.86, 3.38)], -12, -1.54, "roof_asphalt", ROOF
    )
    for x in (-11.55, -7.68, -5.84, -2.07):
        box(x - 0.092, x + 0.092, -8.22, -8.03, 0.65, 3.52, "paint", TRIM)
    for a, c in [(-11.46, -7.77), (-5.75, -2.16)]:
        box(a, c, -8.19, -8.06, 1.46, 1.54, "paint", TRIM)
        if not lod:
            for j in range(1, 21):
                x = a + j * (c - a) / 21
                box(x - 0.026, x + 0.026, -8.15, -8.1, 0.65, 1.46, "paint", TRIM)
    for j in range(3):
        box(-7.56, -5.96, -9.33 + j * 0.33, -8.34, j * 0.162, (j + 1) * 0.162, "concrete", "#b5ad99")
    for x, turn in [(-11.8, -1), (-1.37, 1)]:
        for y in (-3.83, 0.12):
            sash(x, y, 4.54, 0.97, 1.45, turn)
        sash(x, -1.87, 6.5, 0.72, 0.86, turn)
    for y in (-3.94, -1.24, 1.8):
        sash(-11.8, y, 1.13, 1.09, 1.58, -1)
    for x in (-10.11, -6.69, -3.22):
        sash(x, 3.85, 3.85, 0.99, 1.34, 2)
    sash(-9.14, 3.85, 1.12, 2.12, 1.33, 2, 2)
    entry(-5.61, 3.85, "#667469", 2, 0.18)
    sash(-3.26, 3.85, 1.42, 1, 0.91, 2)
    box(-6.07, -5.09, -1.96, -1.04, 7.36, 8.9, "brick", "#9e7761")
    box(-6.14, -5.02, -2.03, -0.97, 8.9, 9.01, "concrete", "#d1c9b6")
    m.add(house, yaw=0.046)
