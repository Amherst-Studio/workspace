"""Blue-roof Hadley building recorded as an athletic facility.

MEASURED: main gable, lower east and west additions and falling east grade.
FOUND: MassGIS 2025 aerial shows a blue roof, dark south roof rectangle and
the pale south apron. No operator or ground elevation photo was confirmed.
INFERRED: the south apron serves the entry.
MADE UP: siding, door and window positions and the solar rectangle's detailing.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, lamp, q, turned, wall

NAME = "cloud_survey_18_ma_111288_897780"
IDS = ["ma-111288_897780"]

LEFT, RIGHT, SOUTH, NORTH = -11.34, 8.55, -8.53, 8.04
RIDGE, PEAK = -0.85, 7.76
BLUE, TRIM, SIDING = "#a2b2ad", "#d6d9d1", "#a3a5a0"


def window(x, width=1.48):
    return W(x, width, 0.93, 2.44, bars=(1, 1), depth=0.16, frame=TRIM,
             glass="#3d4d54", head=None)


def entry(x, width=1.04):
    return W(x, width, 0.28, 2.38, door=True, depth=0.20, frame=TRIM,
             glass="#3d4d54", leaf="#596871", sill=False, head=None)


def elevation(mesh, start, end, top, lod, openings=(), bottom=-0.76):
    def draw(f, length):
        wall(f, length, bottom, top, SIDING, openings, lod, "metal_panel")
        if not lod:
            bx(f, 0, length, 0, 0.075, top - 0.18, top, TRIM, "metal_panel")
            for op in openings:
                if op.get("door"):
                    x0, x1 = op["x0"], op["x1"]
                    bx(f, x0 - 0.18, x1 + 0.18, 0, 0.32, 0.04, 0.28, "#aaa99a", "concrete")
                    lamp(f, (x0 + x1) / 2, op["z1"] + 0.2)
    face(mesh, start, end, draw)


def panel(mesh, left, right, a, b, za, zb, color, material="metal_panel"):
    mesh.poly([(left, a, za), (right, a, za), (right, b, zb), (left, b, zb)],
              material, color)


def main_height(v):
    return PEAK - abs(v - RIDGE) * (0.34 if v < RIDGE else 0.333)


def end_wall(mesh, x, y0, peak_y, y1, top0, peak, top1, east):
    low = min(top0, top1)
    for a, b, za, zb in ((y0, peak_y, top0, peak), (peak_y, y1, peak, top1)):
        polygon = [(x, a, low), (x, b, low), (x, b, zb), (x, a, za)]
        if abs(zb - low) < 0.001:
            polygon.pop(2)
        if abs(za - low) < 0.001:
            polygon.pop()
        mesh.poly(polygon if east else polygon[::-1], "metal_panel", SIDING)


def draw(mesh, record, lod, pieces):
    front_eave, back_eave = main_height(SOUTH), main_height(NORTH)
    panel(mesh, LEFT, RIGHT, SOUTH, RIDGE, front_eave, PEAK, BLUE)
    panel(mesh, LEFT, RIGHT, RIDGE, NORTH, PEAK, back_eave, BLUE)
    elevation(mesh, (LEFT, SOUTH), (RIGHT, SOUTH), front_eave, lod,
              (window(3), window(6), entry(12.3, 1.92), window(16.3)))
    elevation(mesh, (RIGHT, NORTH), (LEFT, NORTH), back_eave, lod,
              (window(3.4), window(9), entry(15.5)))
    for x, east in ((LEFT, False), (RIGHT, True)):
        a, b = ((x, SOUTH), (x, NORTH)) if east else ((x, NORTH), (x, SOUTH))
        elevation(mesh, a, b, min(front_eave, back_eave), lod)
        end_wall(mesh, x, SOUTH, RIDGE, NORTH, front_eave, PEAK, back_eave, east)

    # Lower east gable, and the narrower skirt visible at its east edge.
    a, b, y0, y1, r = RIGHT, 14.88, -4.73, 4.93, -0.52
    z0, z1, peak = 3.69, 3.46, 5.30
    panel(mesh, a, b, y0, r, z0, peak, "#91a4a5")
    panel(mesh, a, b, r, y1, peak, z1, "#91a4a5")
    elevation(mesh, (a, y0), (b, y0), z0, lod, (entry(2.25),))
    elevation(mesh, (b, y1), (a, y1), z1, lod, (window(2.8),))
    elevation(mesh, (b, y0), (b, y1), min(z0, z1), lod, (window(5.4),))
    end_wall(mesh, b, y0, r, y1, z0, peak, z1, True)

    # Shallow west service wing.
    a, b, y0, y1 = -14.63, LEFT, -6.65, -0.63
    z0, z1 = 2.69, 2.93
    panel(mesh, a, b, y0, y1, z0, z1, "#9faba5")
    elevation(mesh, (a, y0), (b, y0), z0, lod, (entry(1.5),))
    elevation(mesh, (b, y1), (a, y1), z1, lod)
    elevation(mesh, (a, y1), (a, y0), z0, lod)
    mesh.poly([(a, y1, z0), (a, y0, z0), (a, y1, z1)], "metal_panel", SIDING)

    if not lod:
        mesh.box(-9.5, 8.18, -9.70, SOUTH, -0.05, 0.07, "concrete", "#b8b6a7", "d")
        # Low dark roof rectangle visible in the aerial. Grid detail inferred.
        ya, yb = -5.44, -2.64
        for i in range(6):
            x0 = -10.0 + i * 1.24
            panel(mesh, x0, x0 + 1.21, ya, yb, main_height(ya) + 0.035,
                  main_height(yb) + 0.035, "#192818", "paint")


draw.angle = 8.35
build = turned(draw)
