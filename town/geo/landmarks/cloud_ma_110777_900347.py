"""See out/research/ma-110777_900347.md for survey, sources and designed elevations."""

from math import pi
from mesh import Mesh

NAME = "orchard_ranch"
IDS = ["ma-110777_900347"]
WALL, ROOF, ACCENT = "#ae7956", "#795e4d", "#4a3934"
TRIM, GLASS = "#eee9dc", "#314247"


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

    # Local street is -Y (east); north is +X. The garage cuts across the ridge.
    gable(-3.03, 7.17, (-6.82, 3.19), (0.55, 6.32), (7.89, 3.19))
    gable(-13.97, -3.03, (-6.79, 3.23), (-0.58, 5.69), (5.5, 3.19))
    gable(-6.78, 7.86, (-12.69, 3.09), (-7.13, 5.36), (-1.77, 3.04), True)
    # Short projecting return beside the drive.
    box(12.61, 14.2, -6.74, -2.86, -1, 2.68, "clapboard", WALL)
    box(12.48, 14.44, -6.95, -2.66, 2.67, 2.86, "roof_asphalt", ROOF)
    sash(14.2, -4.8, 1.12, 1.86, 1.04, 1, 2)
    bay(9.34, -6.78, 5.16, 2.51)
    for x in (-11.57, -7.96, -4.65):
        sash(x, -6.79, 1.19, 1.78, 1.18, lights=2)
    sash(0.08, -6.82, 0.74, 3.85, 1.83, lights=4)
    entry(3.61, -6.82, "#385342", base=0.48)
    sash(5.11, -6.82, 0.58, 0.63, 1.85)
    box(2.36, 5.83, -8.5, -6.81, -0.48, 0.48, "concrete", "#b7a895")
    for j in range(2):
        box(3, 4.82, -9.16 + j * 0.33, -8.5, j * 0.16, (j + 1) * 0.16, "concrete", "#bbac9d")
    for x in (2.54, 5.64):
        box(x - 0.092, x + 0.092, -8.34, -8.16, 0.48, 2.8, "paint", ACCENT)
    house.extrude(
        [(-8.64, 2.67), (-6.68, 2.94), (-6.68, 3.12), (-8.64, 2.85)], 2.19, 5.98, "roof_asphalt", ROOF
    )
    for y in (-3.13, 2.64):
        sash(-13.97, y, 1.31, 1.54, 1.12, -1, 2)
    sash(-13.97, -0.57, 3.78, 1.14, 0.65, -1)
    for x in (-11.38, -7.52, -5.12):
        sash(x, 5.5, 1.47, 1.28, 0.89, 2)
    sash(-0.15, 7.89, 0.33, 3.54, 2.07, 2, 3)
    sash(4.84, 7.89, 1.17, 2.4, 1.27, 2, 2)
    entry(9.37, 7.86, ACCENT, 2, 0.19)
    for y in (0.17, 4.88):
        sash(12.69, y, 1.53, 1.78, 0.81, 1, 2)
    box(-0.61, 0.45, -0.73, 0.18, 5.48, 7.29, "brick", "#934f3d")
    box(-0.72, 0.56, -0.82, 0.27, 7.29, 7.42, "concrete", "#a19682")
    m.add(house, yaw=0.073 + pi / 2)
