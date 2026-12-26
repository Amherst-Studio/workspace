"""Bay Road farm complex with tall weathered roof and green south wing.

Measured: 12.5 m transverse ridge, 6.2 m longitudinal wing ridge and three
lower projections. Found: 2023 and 2025 orthos show the weathered main
roof, green south roof, muted red east walls and drive to the east.
Inferred: the present use, access doors, windows and foundation materials.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from cloud_common import square, tile
from cloud_downtown_2_common import Body, at, stand
from old_campus_common import W, bx, turned, uv

NAME = "cloud_survey_09_ma_110808_898617"
IDS = ["ma-110808_898617"]
ANGLE = -7.4
TRIM = "#91867a"


def draw(mesh, record, lod, pieces):
    ring = square(uv(record["ring"], ANGLE))
    main = Body((-9.18, 9.02, -3.49, 16.0),
                [(0, .68, 8.84), (0, -.67, 16.46)],
                color="#938b84", trim=TRIM)
    south = Body((-8.36, 3.43, -19.86, -2.9),
                 [(.60, 0, 7.34), (-.62, 0, 4.86)],
                 color="#8eaa98", slot="roof_seam", trim="#809183")
    west = Body((-16.26, -8.06, -3.37, 2.44),
                [(0, .052, 3.08)], color="#85847a", trim=TRIM)
    east = Body((8.53, 18.71, -2.88, 3.73),
                [(0, .60, 7.34), (0, -.59, 7.81)], color="#818384", trim=TRIM)
    return_roof = Body((8.63, 14.25, 3.48, 7.80),
                       [(-.58, 0, 13.13)], color="#a09989", trim=TRIM)
    dock = Body((-10.64, -8.1, -16.44, -11.93),
                [(.32, 0, 5.95)], color="#a9a69b", trim=TRIM)
    zones = tile(ring, [
        ("south", (-11, 3.5, -20, -3.32), 0, dict(bodies=[south, dock])),
        ("west", (-17, -8.96, -3.4, 2.44), 0, dict(bodies=[west, main])),
        ("main", (-9, 8.82, -3.32, 16), 0, dict(bodies=[main, south, west, east, return_roof])),
    ], ("east", 0, dict(bodies=[east, return_roof, main, south])))

    def wall(zone, neighbour, length, side, start, end):
        name = zone["name"]
        principal = not neighbour and name == "main" and side == "E" and length > 5
        service = not neighbour and name == "south" and side == "S" and length > 7
        openings = []
        if not neighbour and length > 3 and not service:
            for fraction in (.27, .76) if length > 8 else (.60,):
                z = 1.25 if side != "E" else 1.8
                openings.append(W(length * fraction, .76, z, z + .8,
                                  frame=TRIM, head=None, bars=(1, 0)))
            if name == "east" and side == "E" and length > 4:
                openings.append(W(length * .28, .98, .79, 2.89,
                                  frame=TRIM, leaf="#605c56", door=True))

        def hardware(frame, run, rendered):
            if lod or neighbour:
                return
            if principal or service:
                c = run * (.49 if principal else .53)
                z = .71 if principal else -.66
                width = 1.32 if principal else 1.86
                bx(frame, c - width, c + width, 0, .10, z, z + 3.10,
                   "#775d52" if principal else "#6b7567", "board_batten")
                bx(frame, c - width - .16, c + width + .16, .065, .17,
                   z + 3.08, z + 3.21, "#514a44", "metal")
                for dx in (-width + .07, -.026, .026, width - .07):
                    bx(frame, c + dx - .025, c + dx + .025, .10, .16,
                       z + .04, z + 3.04, TRIM, "wood")
                bx(frame, c + .17, c + .215, .11, .2, z + 1.03, z + 1.22,
                   "#49433d", "metal")
                if principal:
                    bx(frame, c - width - .18, c + width + .18, 0, .85,
                       .08, z, "#908479", "stone")
                    bx(frame, c - width - .20, c + width + .20, .85, 1.16,
                       -.1, .39, "#877e72", "stone", "b")
            if run > 2:
                x = .13
                bx(frame, x - .047, x + .047, 0, .045,
                   -.34, at(frame.top, x), TRIM, "wood")

        colors = {"main": "#8c695d", "south": "#a39c85", "west": "#897d70", "east": "#927367"}
        return dict(color=colors[name], slot="board_batten",
                    ops=openings, base=(.48, "stone", "#8b8175"), extra=hardware)

    stand(mesh, zones, lod, -1.43, wall)


draw.angle = ANGLE
build = turned(draw)
