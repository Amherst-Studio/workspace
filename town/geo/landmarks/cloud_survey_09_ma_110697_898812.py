"""Connected rear gabled buildings north of Bay Road.

Measured: two crossing ridges with a low east lean-to.
Found: MassGIS shows dark gray roofs in 2025, pale and reddish slopes
on the larger mass in 2023, and a southern yard approach.
Inferred: boards, sliding doors, simple windows and hardware.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from cloud_common import square, tile
from cloud_downtown_2_common import Body, at, stand
from old_campus_common import W, bx, turned, uv

NAME = "cloud_survey_09_ma_110697_898812"
IDS = ["ma-110697_898812"]
ANGLE = -5.2
WOOD = "#827c70"
TRIM = "#aaa497"


def draw(mesh, record, lod, pieces):
    ring = square(uv(record["ring"], ANGLE))
    west = Body((-11.95, 2.01, -10.49, 5.85),
                [(.53, 0, 9.61), (-.59, 0, 6.75)], color="#777d7d", trim=TRIM)
    lean = Body((1.76, 4.79, -10.49, .2), [(-.64, 0, 5.45)],
                color="#cac3ad", slot="roof_seam", trim=TRIM, thick=.12)
    east = Body((2.65, 13.57, -.56, 11.18),
                [(0, .72, 4.52), (0, -.72, 11.02)], color="#858887", trim=TRIM)
    link = Body((1.81, 4.88, -.6, 5.84), [(0, .34, 4.92)],
                color="#858887", trim=TRIM, thick=.15)
    zones = tile(ring, [
        ("main", (-12, 2.0, -10.4, 5.75), 0, dict(bodies=[west, link])),
        ("lean", (2, 4.82, -10.4, -.42), 0, dict(bodies=[lean, west])),
    ], ("wing", 0, dict(bodies=[link, east, lean])))

    def elevation(zone, neighbour, length, side, start, end):
        main = zone["name"] == "main"
        apron = neighbour is None and side == "S" and main
        openings = []
        if neighbour is None and length > 3:
            if not apron:
                for fraction in (.25, .72) if length > 8 else (.55,):
                    openings.append(W(length * fraction, .85, 1.3, 2.18,
                                      frame=TRIM, bars=(1, 0), head=None, depth=.12))
            if side == "E" and zone["name"] == "wing":
                openings.append(W(length * .47, 1.0, .15, 2.25, door=True,
                                  leaf="#645b4d", frame=TRIM))

        def joinery(frame, run, drawn):
            if lod or neighbour:
                return
            if apron:
                x = .55 * run
                bx(frame, x - 1.67, x + 1.67, 0, .09, .18, 3.20, "#6b675b", "board_batten")
                bx(frame, x - 1.74, x + 1.74, .08, .15, 3.18, 3.29, "#575950", "metal")
                for offset in (-1.58, -.06, .06, 1.58):
                    bx(frame, x + offset - .027, x + offset + .027, .09, .13,
                       .22, 3.16, TRIM, "wood")
                for offset in (-.21, .21):
                    bx(frame, x + offset - .023, x + offset + .023, .11, .18,
                       1.04, 1.21, "#484741", "metal")
            if run > 2.1:
                x = .16
                bx(frame, x - .047, x + .047, 0, .047, .24,
                   at(frame.top, x), TRIM, "wood")

        return dict(color=WOOD if main else "#a29a88", slot="board_batten",
                    ops=openings, base=(.24, "stone", "#8a8173"), extra=joinery)

    stand(mesh, zones, lod, -1.29, elevation)


draw.angle = ANGLE
build = turned(draw)
