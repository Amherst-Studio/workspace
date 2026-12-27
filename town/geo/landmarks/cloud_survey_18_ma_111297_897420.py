"""Joined pale-roof volumes beside the loop drive on Lawrence Plain Road.

MEASURED: taller north cross-gable, lower south volume and the grade fall west.
FOUND: MassGIS 2025 aerial shows pale roofs, a chimney and the east drive.
INFERRED: the drive approaches the east wall and the south volume faces lawn.
MADE UP: siding, windows, doors and entry trim.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, chimney, face, lamp, turned, wall

NAME = "cloud_survey_18_ma_111297_897420"
IDS = ["ma-111297_897420"]

NW, NE, NS, NN = -3.78, 10.76, -2.25, 13.21
SW, SE, SS, SN = -12.30, 3.36, -12.74, -1.52
N_RIDGE, S_RIDGE = 7.82, -4.56
WALL, TRIM, ROOF = "#b7b1a0", "#ded9c8", "#a9adab"


def north_height(v):
    if v < 3.0:
        return 3.16 + (v - NS) * 0.391
    if v < N_RIDGE:
        return 5.21 + (v - 3) * 0.543
    return 7.83 - (v - N_RIDGE) * 0.608


def south_height(u):
    return 5.34 - abs(u - S_RIDGE) * 0.261


def window(x):
    return W(x, 0.95, 1.06, 2.39, depth=0.19, bars=(1, 1), frame=TRIM,
             glass="#485653", head=None)


def entry(x):
    return W(x, 0.99, 0.36, 2.46, door=True, depth=0.2, frame=TRIM,
             glass="#47524c", leaf="#747866", sill=False, head=None)


def section(mesh, a, b, za, zb, lod, openings=(), low=-1.23):
    top = min(za, zb)
    def draw(f, length):
        wall(f, length, low, top, WALL, openings, lod, "clapboard")
        if not lod:
            for op in openings:
                if op.get("door"):
                    x0, x1 = op["x0"], op["x1"]
                    bx(f, x0 - 0.19, x1 + 0.19, 0, 0.28, 0.18, 0.36, "#a69f91", "concrete")
                    bx(f, x0 - 0.19, x1 + 0.19, 0, 0.56, 0.02, 0.18, "#a69f91", "concrete")
                    lamp(f, (x0 + x1) / 2, 2.66)
    face(mesh, a, b, draw)
    if za > zb + 0.003:
        mesh.poly([(*a, top), (*b, top), (*a, za)], "clapboard", WALL)
    if zb > za + 0.003:
        mesh.poly([(*a, top), (*b, top), (*b, zb)], "clapboard", WALL)


def draw(mesh, record, lod, pieces):
    breaks = (NS, 3.0, N_RIDGE, NN)
    for a, b in zip(breaks, breaks[1:]):
        za, zb = north_height(a), north_height(b)
        mesh.poly([(NW, a, za), (NE, a, za), (NE, b, zb), (NW, b, zb)],
                  "roof_asphalt", ROOF)
        east_openings = (entry(2.0), window(4.2)) if a == NS else (window(2.4),)
        section(mesh, (NE, a), (NE, b), za, zb, lod, east_openings)
        if a == NS:
            section(mesh, (NW, b), (NW, SN), zb, north_height(SN), lod, (window(2.2),))
        else:
            section(mesh, (NW, b), (NW, a), zb, za, lod, (window(2.3),))
    section(mesh, (NE, NN), (NW, NN), north_height(NN), north_height(NN), lod,
            (window(3.2), window(8.0), window(11.8)))
    section(mesh, (SE, NS), (NE, NS), north_height(NS), north_height(NS), lod,
            (window(3.8),))

    for a, b, y in ((SW, S_RIDGE, SN), (S_RIDGE, NW, SN), (NW, SE, NS)):
        za, zb = south_height(a), south_height(b)
        mesh.poly([(a, SS, za), (b, SS, zb), (b, y, zb), (a, y, za)], "roof_asphalt", ROOF)
        section(mesh, (a, SS), (b, SS), za, zb, lod, (window((b - a) / 2),) if b - a > 3 else ())
    for a, b in ((SW, S_RIDGE), (S_RIDGE, NW)):
        section(mesh, (b, SN), (a, SN), south_height(b), south_height(a), lod)
    section(mesh, (SE, SS), (SE, NS), south_height(SE), south_height(SE), lod,
            (window(2.1), entry(5.6), window(8.2)))
    section(mesh, (SW, SN), (SW, SS), south_height(SW), south_height(SW), lod,
            (window(2.2), window(6.0), window(8.8)))

    # Upper closure between the two roof volumes.
    mesh.poly([(SE, NS, north_height(NS)), (NW, NS, north_height(NS)),
               (NW, NS, south_height(NW)), (SE, NS, south_height(SE))],
              "clapboard", WALL)
    mesh.poly([(NW, NS, north_height(NS)), (NW, SN, north_height(SN)),
               (NW, SN, south_height(NW)), (NW, NS, south_height(NW))],
              "clapboard", WALL)
    chimney(mesh, -4.60, -6.15, 5.15, 6.24, w=0.59, d=0.46, lod=lod)


draw.angle = 6.62
build = turned(draw)
