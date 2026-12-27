"""See out/research/ma-110643_900194.md for survey, sources and designed elevations."""

from math import pi
from mesh import Mesh

NAME = "copper_door_ranch"
IDS = ["ma-110643_900194"]
WALL, ROOF, ACCENT = "#839dad", "#716e6a", "#39494e"
TRIM, GLASS = "#eee9dc", "#364451"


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

    gable(-2, 11, (-5.48, 2.98), (-1.06, 4.91), (4.57, 2.61))
    gable(-6.75, -1.72, (-10.96, 2.86), (-7.44, 4.35), (-3.91, 2.86), True)
    gable(-3.35, 6.33, (5.4, 2.55), (8.91, 4.07), (12.32, 2.48), True)
    gable(-5.44, -1.96, (-1.96, 2.52), (0.38, 3.85), (3.18, 2.37))
    for x in (-10.47, -7.26):
        bay(x, -3.35, 2.7, 2.13)
    entry(-3.69, -1.96, ACCENT, base=0.18)
    sash(0.27, -5.48, 0.79, 3, 1.58, lights=3)
    entry(2.91, -5.48, "#bd6d36")
    for j in range(2):
        box(
            1.93,
            3.87,
            -6.89 + j * 0.35,
            -5.45,
            (-0.38 if j == 0 else 0.18 * j),
            0.18 * (j + 1),
            "concrete",
            "#a9a49e",
        )
    for x in (5.76, 9.13):
        sash(x, -6.75, 1.14, 2, 1.15, lights=2)
        box(x - 1.13, x + 1.13, -6.99, -6.74, 0.94, 1.06, "brick", "#9c6046")
    for j in range(6):
        box(7, 7.88, -6.83, -6.74, 3.15 + j * 0.07, 3.19 + j * 0.07, "paint", TRIM)
    for y in (-4.65, -1.88, 2.5):
        sash(11, y, 1.44, 1.45, 0.87, 1, 2)
    for x in (-0.35, 2.63, 8.89):
        sash(x, 4.57, 1.02, 1.87, 1.19, 2, 2)
    sash(5.73, 4.57, 0.29, 2.55, 1.98, 2, 2)
    sash(-3.64, 3.18, 1.1, 1.74, 0.93, 2, 2)
    entry(-7.22, 6.33, ACCENT, 2, 0.17)
    sash(-10.22, 6.33, 1.27, 1.5, 0.83, 2)
    for y in (-1.23, 3.8):
        sash(-12.32, y, 1.23, 1.54, 0.87, -1, 2)
    box(1.43, 2.48, -1.38, -0.71, 4.25, 5.89, "brick", "#904c36")
    m.add(house, yaw=0.05)
