"""Green-roof workshop beside the south parking court.

MEASURED: main ridge at v=0.27 and dropping south-west wing.
FOUND: MassGIS 2025 aerial shows a continuous green roof and south parking.
INFERRED: entrance and service access on the paved sides.
MADE UP: siding treatment and opening counts. The nearby place label does not
  identify an individual doorway or justify shop lettering.
"""
from pathlib import Path
import sys

from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_common import flat
from old_campus_common import W, bx, face, lamp, q, turned, uv, wall

NAME = "cloud_survey_18_ma_111408_897828"
IDS = ["ma-111408_897828"]

RIDGE, PEAK = 0.57, 8.53
NORTH, SPLIT = 5.88, -4.56
WEST, EAST = -12.56, 16.53
GREEN = "#919e89"
SIDING, TRIM = "#b7b8a9", "#d4d6c9"


def gable_height(u, v):
    return PEAK - 0.66 * abs(v - RIDGE)


def wing_height(u, v):
    return gable_height(u, SPLIT) + 0.31 * (v - SPLIT)


def entry(x):
    return W(x, 1.05, 0.12, 2.22, door=True, depth=0.16, leaf="#595d54",
             frame=TRIM, glass="#3f4a47", sill=False, head=None)


def pane(x):
    return W(x, 1.25, 1.05, 2.10, depth=0.15, glass="#46534f",
             frame=TRIM, bars=(1, 0), head=None)


def bay(x):
    return W(x, 3.05, 0.10, 3.35, depth=0.18, frame=TRIM,
             glass="#929a91", bars=(0, 0), sill=False, head=None)


def fascia_and_wall(mesh, a, b, za, zb, openings, lod):
    cap = min(za, zb)

    def elevation(f, length):
        use = [op for op in openings if op["z1"] < cap - 0.1]
        wall(f, length, -0.48, cap, SIDING, use, lod, "metal_panel")
        for op in use:
            if not lod and op["x1"] - op["x0"] > 2.5:
                for z in (0.68, 1.25, 1.82, 2.39, 2.96):
                    q(f, op["x0"] + 0.10, op["x1"] - 0.10, z, z + 0.022,
                      -0.143, "#69766c", "metal_panel")
            if not lod and op.get("door"):
                lamp(f, (op["x0"] + op["x1"]) / 2, op["z1"] + 0.18)
                bx(f, op["x0"] - 0.1, op["x1"] + 0.1, 0, 0.24, -0.03, 0.12,
                   "#a6a89d", "concrete")
    face(mesh, a, b, elevation)
    if za > zb + 0.003:
        mesh.poly([(*a, cap), (*b, cap), (*a, za)], "metal_panel", SIDING)
    elif zb > za + 0.003:
        mesh.poly([(*a, cap), (*b, cap), (*b, zb)], "metal_panel", SIDING)


def draw(mesh, record, lod, pieces):
    main = box(WEST, SPLIT, EAST, NORTH)
    outline = Polygon(uv(record["ring"], draw.angle))
    wing = outline.intersection(box(-16, -12, 17, SPLIT))
    flat(mesh, main.intersection(box(-16, SPLIT, 17, RIDGE)),
         gable_height, "metal_panel", GREEN)
    flat(mesh, main.intersection(box(-16, RIDGE, 17, NORTH)),
         gable_height, "metal_panel", GREEN)
    flat(mesh, wing, wing_height, "metal_panel", "#95a18d")

    shell = orient(main.union(wing))
    coords = list(shell.exterior.coords)
    for a, b in zip(coords, coords[1:]):
        if abs(a[0] - b[0]) < 0.002 and min(a[1], b[1]) < RIDGE < max(a[1], b[1]):
            middle = (a[0], RIDGE)
            for p, t in ((a, middle), (middle, b)):
                span = abs(p[1] - t[1])
                openings = (pane(span * 0.55),) if span > 4.0 and p[0] > 0 else ()
                fascia_and_wall(mesh, p, t, gable_height(*p), gable_height(*t), openings, lod)
            continue
        if abs(a[0] - b[0]) + abs(a[1] - b[1]) < 0.04:
            continue
        v = (a[1] + b[1]) / 2
        height = wing_height if v < SPLIT - 0.002 else gable_height
        length = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
        openings = ()
        if abs(v - SPLIT) < 0.01 and length > 10:
            openings = (bay(length * 0.25), entry(length * 0.54), pane(length * 0.78))
        elif abs(v - NORTH) < 0.01 and length > 20:
            openings = (pane(6), bay(length * 0.47), entry(length - 5))
        elif v < -9.7 and length > 4.5:
            openings = (entry(1.5), pane(length - 1.7))
        fascia_and_wall(mesh, a, b, height(*a), height(*b), openings, lod)


draw.angle = 6.4
build = turned(draw)
