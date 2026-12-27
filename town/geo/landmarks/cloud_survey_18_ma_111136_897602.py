"""Long farm building with a stepped ridge and a short north lean-to.

MEASURED: the scan separates two gables and the shallow lean-to; grade falls west.
FOUND: MassGIS 2025 aerial shows both gables, the light lean-to and the south yard.
INFERRED: south is the yard elevation, with circulation along the long wall.
MADE UP: siding and individual openings, framing, hardware and drainage details.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, downpipe, face, lamp, q, turned, wall

NAME = "cloud_survey_18_ma_111136_897602"
IDS = ["ma-111136_897602"]

WEST, STEP, EAST = -31.67, -6.36, 27.63
SOUTH, RIDGE, NORTH = -5.79, -1.45, 4.50
LEAN_WEST, LEAN_NORTH = 14.47, 8.93
SIDING = "#9b9b91"
TRIM = "#a6a9a4"
ROOF_WEST, ROOF_EAST, LEAN_ROOF = "#989fa0", "#8e9697", "#c5c8c5"


def roof_height(v, peak):
    slope = 0.55 if v < RIDGE else 0.57
    return peak - slope * abs(v - RIDGE)


def roof_panel(mesh, x0, x1, y0, y1, z0, z1, color):
    mesh.poly([(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)],
              "metal_panel", color)


def side_wall(mesh, start, end, top, lod, openings=(), drains=()):
    def detail(f, length):
        wall(f, length, -0.73, top, SIDING, openings, lod, "metal_panel")
        if not lod:
            for opening in openings:
                if opening.get("door"):
                    x0, x1 = opening["x0"], opening["x1"]
                    z = opening["z0"]
                    bx(f, x0 - 0.10, x1 + 0.10, 0, 0.26, z - 0.12, z,
                       "#9b9c8f", "concrete")
                    lamp(f, (x0 + x1) / 2, opening["z1"] + 0.24)
            for x in drains:
                downpipe(f, x, top - 0.2)
            bx(f, 0, length, 0, 0.06, top - 0.17, top, TRIM, "metal_panel")
    face(mesh, start, end, detail)


def service_door(x, width=1.05, height=2.1):
    return W(x, width, 0.13, 0.13 + height, depth=0.16, door=True,
             glass="#555c59", leaf="#656a64", sill=False, head=None)


def vent(x):
    return W(x, 0.85, 2.65, 3.25, depth=0.13, bars=(0, 3),
             glass="#555956", frame=TRIM, sill=False, head=None)


def gable_end(mesh, x, peak, other_peak, eastward, lod, openings=()):
    points = [SOUTH, RIDGE, NORTH]
    if other_peak is None:
        start, end = ((x, SOUTH), (x, NORTH)) if eastward else ((x, NORTH), (x, SOUTH))
        sill = min(roof_height(SOUTH, peak), roof_height(NORTH, peak))
        side_wall(mesh, start, end, sill, lod, openings)
    for a, b in zip(points, points[1:]):
        floor_a = roof_height(a, other_peak) if other_peak else sill
        floor_b = roof_height(b, other_peak) if other_peak else sill
        corners = [(x, a, floor_a), (x, b, floor_b),
                   (x, b, roof_height(b, peak)), (x, a, roof_height(a, peak))]
        if abs(corners[2][2] - corners[1][2]) < 0.005:
            corners.pop(2)
        if abs(corners[-1][2] - corners[0][2]) < 0.005:
            corners.pop()
        mesh.poly(corners if eastward else corners[::-1], "metal_panel", SIDING)


def draw(mesh, record, lod, pieces):
    for x0, x1, peak, color, south_openings, north_openings in (
        (WEST, STEP, 6.79, ROOF_WEST, (service_door(4), vent(10), vent(15), vent(21)),
         (vent(4), vent(11), service_door(21))),
        (STEP, EAST, 8.36, ROOF_EAST,
         (service_door(5), vent(10), vent(16), service_door(25), vent(30)),
         (vent(5), service_door(12), vent(18))),
    ):
        for a, b in ((SOUTH, RIDGE), (RIDGE, NORTH)):
            roof_panel(mesh, x0, x1, a, b, roof_height(a, peak), roof_height(b, peak), color)
        side_wall(mesh, (x0, SOUTH), (x1, SOUTH), roof_height(SOUTH, peak),
                  lod, south_openings, (1, x1 - x0 - 1))
        north_start = min(x1, LEAN_WEST)
        side_wall(mesh, (north_start, NORTH), (x0, NORTH), roof_height(NORTH, peak),
                  lod, north_openings)
    gable_end(mesh, WEST, 6.79, None, False, lod, (service_door(5.1, 3.3, 3.0),))
    gable_end(mesh, STEP, 8.36, 6.79, False, lod)
    gable_end(mesh, EAST, 8.36, None, True, lod, (service_door(4.8, 3.6, 3.45),))

    inner, outer = 4.01, 2.49
    roof_panel(mesh, LEAN_WEST, EAST, NORTH, LEAN_NORTH, inner, outer, LEAN_ROOF)
    side_wall(mesh, (EAST, LEAN_NORTH), (LEAN_WEST, LEAN_NORTH),
              outer, lod, (service_door(2.3), service_door(9.4)), (0.45, 12.7))
    for x, eastward in ((EAST, True), (LEAN_WEST, False)):
        a, b = (NORTH, LEAN_NORTH) if eastward else (LEAN_NORTH, NORTH)
        side_wall(mesh, (x, a), (x, b), outer, lod)
        corners = [(x, NORTH, outer), (x, LEAN_NORTH, outer), (x, NORTH, inner)]
        mesh.poly(corners if eastward else corners[::-1], "metal_panel", SIDING)
    # Wall above the lean-to where it meets the taller gable.
    def high_wall(f, length):
        q(f, 0, length, inner, roof_height(NORTH, 8.36), 0, SIDING, "metal_panel")
    face(mesh, (EAST, NORTH), (LEAN_WEST, NORTH), high_wall)


draw.angle = 6.95
build = turned(draw)
