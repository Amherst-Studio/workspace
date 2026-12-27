"""Hadley auto-service building with a red roof and a shallow south annex.

MEASURED: laser roof planes and grade profile. The parcel shape extends east
  into the drive beyond the visible roof.
FOUND: MassGIS 2025 aerial, red roof, pale edging, west vehicle rows and east drive.
INFERRED: east drive serves the shop; the west side serves the storage yard.
MADE UP: exact doors, wall finish, vents and hardware.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, lamp, q, turned, wall

NAME = "cloud_survey_18_ma_111256_896965"
IDS = ["ma-111256_896965"]

WEST, RIDGE, EAST = -9.46, -1.71, 6.80
SOUTH, NORTH = -10.48, 10.95
EAVE_W, PEAK, EAVE_E = 5.00, 7.64, 4.81
WALL, TRIM, RED = "#c5c3b6", "#e0dfd4", "#ad7159"


def person_door(x):
    return W(x, 1.02, 0.04, 2.14, depth=0.16, door=True,
             leaf="#7e8584", frame=TRIM, sill=False, head=None)


def vehicle_bay(x):
    return W(x, 3.08, 0.04, 3.58, depth=0.16, bars=(0, 0),
             frame="#b0b3ae", glass="#a5a8a3", sill=False, head=None)


def elevation(mesh, a, b, top, lod, openings=(), bays=()):
    def draw(f, length):
        wall(f, length, -0.31, top, WALL, [*openings, *bays], lod, "metal_panel")
        if lod:
            return
        bx(f, 0, length, 0, 0.05, top - 0.16, top, TRIM, "metal_panel")
        for opening in openings:
            left, right = opening["x0"], opening["x1"]
            bx(f, left - 0.09, right + 0.09, 0, 0.28, -0.12, 0.04,
               "#a9a99e", "concrete")
            lamp(f, (left + right) / 2, 2.35)
        for opening in bays:
            left, right = opening["x0"], opening["x1"]
            for height in (0.45, 0.88, 1.31, 1.74, 2.17, 2.60, 3.03):
                q(f, left + 0.10, right - 0.10, height, height + 0.022, -0.122,
                  "#747b76", "metal_panel")
            for jamb in (left - 0.21, right + 0.21):
                bx(f, jamb - 0.06, jamb + 0.06, 0.11, 0.24, -0.02, 0.88,
                   "#a99155", "metal", "d")
    face(mesh, a, b, draw)


def roof(mesh, x0, x1, y0, y1, z_w, z_e, color=RED):
    mesh.poly([(x0, y0, z_w), (x1, y0, z_e), (x1, y1, z_e), (x0, y1, z_w)],
              "metal_panel", color)


def draw(mesh, record, lod, pieces):
    low = min(EAVE_W, EAVE_E)
    elevation(mesh, (WEST, SOUTH), (EAST, SOUTH), low, lod, (person_door(9.8),))
    elevation(mesh, (EAST, SOUTH), (EAST, NORTH), EAVE_E, lod,
              (person_door(18.2),), tuple(vehicle_bay(x) for x in (3.5, 8.0, 12.6)))
    elevation(mesh, (EAST, NORTH), (WEST, NORTH), low, lod,
              (person_door(3.2),), (vehicle_bay(9.0),))
    elevation(mesh, (WEST, NORTH), (WEST, SOUTH), EAVE_W, lod,
              (person_door(16.1),), (vehicle_bay(7.9),))
    for y in (SOUTH, NORTH):
        points = [(WEST, y, low), (RIDGE, y, low), (RIDGE, y, PEAK), (WEST, y, EAVE_W)]
        mesh.poly(points if y == SOUTH else points[::-1], "metal_panel", WALL)
        points = [(RIDGE, y, low), (EAST, y, EAVE_E), (RIDGE, y, PEAK)]
        mesh.poly(points if y == SOUTH else points[::-1], "metal_panel", WALL)
    roof(mesh, WEST, RIDGE, SOUTH, NORTH, EAVE_W, PEAK)
    roof(mesh, RIDGE, EAST, SOUTH, NORTH, PEAK, EAVE_E)

    annex_end, annex_east = -13.12, -3.75
    z_left, z_right = 3.48, 2.80
    roof(mesh, WEST, annex_east, annex_end, SOUTH, z_left, z_right, "#a36f56")
    elevation(mesh, (WEST, annex_end), (annex_east, annex_end), z_right,
              lod, (person_door(3.8),))
    elevation(mesh, (annex_east, annex_end), (annex_east, SOUTH), z_right, lod)
    elevation(mesh, (WEST, SOUTH), (WEST, annex_end), z_left, lod)
    mesh.poly([(WEST, annex_end, z_right), (annex_east, annex_end, z_right),
               (WEST, annex_end, z_left)], "metal_panel", WALL)


draw.angle = -1.36
build = turned(draw)
