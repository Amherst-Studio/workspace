"""See out/research/ma-110568_900189.md for survey, sources and designed elevations."""

from math import pi
from mesh import Mesh

NAME = "cranberry_portico"
IDS = ["ma-110568_900189"]
WALL, ROOF, ACCENT = "#d6c593", "#888887", "#384c48"
TRIM, GLASS = "#eee9dc", "#354756"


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

    # Steep street plane and raised rear slope, with a short east return.
    gable(-4.67, 7.24, (-4.88, 3.68), (-0.28, 7.83), (5.23, 5.62))
    gable(7.23, 14.1, (-1.6, 3.49), (0.57, 5.91), (3.81, 3.01))
    gable(-5.06, 3.09, (7.31, 2.81), (10.08, 5.23), (13, 2.68), True)
    gable(-7.34, -4.65, (-2.5, 2.93), (-0.68, 4.31), (0.96, 3.15))
    bay(-10.13, -5.06, 4.82, 2.27)
    for x in (-3.25, -1.39, 3.95, 5.84):
        sash(x, -4.88, 1.01, 0.94, 1.49)
        for u in (x - 0.7, x + 0.7):
            box(u - 0.16, u + 0.16, -4.97, -4.86, 0.99, 2.53, "paint", ACCENT)
    entry(1.26, -4.88, "#883e32", base=0.54)
    for j in range(3):
        box(
            0.18,
            2.34,
            -6.55 + j * 0.32,
            -4.86,
            (-0.3 if j == 0 else 0.18 * j),
            0.18 * (j + 1),
            "concrete",
            "#b6ac9b",
        )
    box(0.1, 2.42, -5.93, -4.83, 2.87, 3.03, "paint", TRIM)
    for x in (0.27, 2.25):
        box(x - 0.07, x + 0.07, -5.81, -5.67, 0.54, 2.87, "paint", TRIM)
    sash(-6, -2.5, 1.17, 1.57, 1.1, lights=2)
    sash(10.54, -1.6, 0.88, 3.9, 1.61, lights=3)
    for x in (-2.92, 0.1, 3.2, 5.77):
        sash(x, 5.23, 3.75, 1.29, 1.31, 2, 2)
    sash(-2.2, 5.23, 0.94, 2.36, 1.42, 2, 2)
    entry(1, 5.23, ACCENT, 2, 0.2)
    sash(4.91, 5.23, 1.34, 1.82, 0.97, 2, 2)
    sash(11, 3.81, 1, 2.91, 1.22, 2, 3)
    sash(-10, 3.09, 1.18, 1.78, 0.97, 2, 2)
    for y in (-3, 1.08):
        sash(-13, y, 1.28, 0.92, 0.86, -1)
    sash(-4.67, 0.1, 4.42, 1, 1.34, -1)
    sash(14.1, 1.08, 0.97, 2.52, 1.34, 1, 2)
    sash(7.24, -3.4, 1.15, 0.92, 1.19, 1)
    box(0.17, 1.06, -1.08, -0.36, 6.62, 8.56, "brick", "#995541")
    m.add(house, yaw=0.019)
