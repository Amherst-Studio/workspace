"""Long Hadley storage building with a central south loading projection.

MEASURED: scan ridge and eaves and the shallow roof projecting into the yard.
FOUND: MassGIS 2025 aerial shows the dark ridge, annex and south apron.
INFERRED: the annex serves the apron and the north wall is less open.
MADE UP: cladding, openings and loading hardware.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, lamp, q, turned, wall

NAME = "cloud_survey_18_ma_111441_897847"
IDS = ["ma-111441_897847"]

WEST, EAST, SOUTH, NORTH = -24.58, 24.77, -5.78, 4.96
RIDGE, PEAK, EAVE = -0.34, 8.46, 5.00
ANNEX_W, ANNEX_E, ANNEX_S = -4.06, 1.58, -12.5
SIDING = "#86847b"
ROOF = "#6b7273"
FRAME = "#a5a8a1"


def person(x):
    return W(x, 1.05, 0.12, 2.22, door=True, depth=0.18, frame=FRAME,
             glass="#535a55", leaf="#63665e", head=None, sill=False)


def service(x, width=3.22):
    return W(x, width, 0.08, 3.22, depth=0.22, frame=FRAME,
             glass="#92948b", sill=False, head=None, bars=(0, 0))


def vent(x):
    return W(x, 0.72, 2.52, 3.12, depth=0.14, frame=FRAME,
             glass="#414842", bars=(0, 3), head=None, sill=False)


def side(mesh, a, b, top, lod, openings=(), service_bays=()):
    def finish(f, length):
        wall(f, length, -0.46, top, SIDING, [*openings, *service_bays], lod, "board_batten")
        if lod:
            return
        bx(f, 0, length, 0, 0.08, top - 0.17, top, "#858b87", "metal_panel")
        for op in openings:
            if op.get("door"):
                bx(f, op["x0"] - 0.1, op["x1"] + 0.1, 0, 0.23, -0.04, 0.12,
                   "#8e8e82", "concrete")
        for op in service_bays:
            for z in (0.60, 1.14, 1.68, 2.22, 2.76):
                q(f, op["x0"] + 0.09, op["x1"] - 0.09, z, z + 0.022, -0.183,
                  "#676d64", "metal_panel")
            for jamb in (op["x0"] - 0.18, op["x1"] + 0.18):
                bx(f, jamb - 0.07, jamb + 0.07, 0.02, 0.17, 0.30, 0.81,
                   "#454742", "metal")
            lamp(f, (op["x0"] + op["x1"]) / 2, op["z1"] + 0.2)
    face(mesh, a, b, finish)


def roof(mesh, x0, x1, y0, y1, z0, z1, color):
    mesh.poly([(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)],
              "metal_panel", color)


def draw(mesh, record, lod, pieces):
    roof(mesh, WEST, EAST, SOUTH, RIDGE, EAVE, PEAK, ROOF)
    roof(mesh, WEST, EAST, RIDGE, NORTH, PEAK, EAVE, ROOF)
    side(mesh, (WEST, SOUTH), (ANNEX_W, SOUTH), EAVE, lod,
         (person(4.2), vent(8.5), vent(17.2)), (service(12.8),))
    side(mesh, (ANNEX_E, SOUTH), (EAST, SOUTH), EAVE, lod,
         (person(3.15), vent(8.7), vent(20.4)), (service(13.3),))
    side(mesh, (EAST, NORTH), (WEST, NORTH), EAVE, lod,
         (vent(8), vent(21), person(32), vent(41)))
    for x, east in ((WEST, False), (EAST, True)):
        a, b = ((x, SOUTH), (x, NORTH)) if east else ((x, NORTH), (x, SOUTH))
        side(mesh, a, b, EAVE, lod, (person(3.5), vent(7.3)))
        gable = [(x, SOUTH, EAVE), (x, NORTH, EAVE), (x, RIDGE, PEAK)]
        mesh.poly(gable if east else gable[::-1], "board_batten", SIDING)

    z_low, z_high = 4.56, 4.98
    roof(mesh, ANNEX_W, ANNEX_E, ANNEX_S, SOUTH, z_low, z_high, "#616668")
    side(mesh, (ANNEX_W, ANNEX_S), (ANNEX_E, ANNEX_S), z_low, lod,
         service_bays=(service(2.82, 3.48),))
    side(mesh, (ANNEX_E, ANNEX_S), (ANNEX_E, SOUTH), z_low, lod, (person(3.3),))
    side(mesh, (ANNEX_W, SOUTH), (ANNEX_W, ANNEX_S), z_low, lod)
    for x, east in ((ANNEX_W, False), (ANNEX_E, True)):
        gable = [(x, ANNEX_S, z_low), (x, SOUTH, z_low), (x, SOUTH, z_high)]
        mesh.poly(gable if east else gable[::-1], "board_batten", SIDING)
    def above_annex(f, length):
        q(f, 0, length, z_high, EAVE, 0, SIDING, "board_batten")
    face(mesh, (ANNEX_W, SOUTH), (ANNEX_E, SOUTH), above_annex)


draw.angle = 6.39
build = turned(draw)
