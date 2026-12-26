"""Joined ranges near Montague Road. Roofs from lidar, panels and drive from MassGIS 2025."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_downtown_2_common import Body, N_, S_, W, slope, stand, tile, turned, uv

NAME = "cloud_survey_07_toa_5960"
IDS = ["toa-5960"]
ANGLE = 21.46
TRIM = "#b9b7ad"


def draw(mesh, record, lod, pieces):
    ring = uv(record["ring"], ANGLE)
    peak = -3.65
    south = S_(peak, 6.55, .655)
    ranges = [
        ("low apron", (-34, -20.36, -3, .34), [(0, .08, 3.43)], "#8c8980", "roof_seam"),
        ("west gable", (-34, -20.36, .34, 12), [S_(5.02, 9.01, .91), N_(5.02, 9.01, .99)], "#626464", "roof_asphalt"),
        ("west link", (-20.36, -.95, -12, 12), [S_(5.88, 6.96, 1.01), N_(5.88, 6.96, .99)], "#85837c", "roof_asphalt"),
        ("tall barn", (-.95, 11.5, -12, 12), [S_(-2.83, 10.67, .787), N_(-2.83, 10.67, .91)], "#686766", "roof_asphalt"),
        ("east shed", (11.5, 33, -12, 12), [south, N_(peak, 6.55, .775)], "#a1abac", "roof_seam"),
    ]
    specs = [(name, area, 0, dict(planes=planes, color=color, slot=slot))
             for name, area, planes, color, slot in ranges]
    zones = tile(ring, specs, ("unused", 0, {}))
    for zone in zones:
        options = zone["o"]
        options["bodies"] = [Body(zone["poly"], options["planes"], options["slot"],
                                  options["color"], trim=TRIM, thick=0)]

    def facade(zone, neighbour, length, side, start, end):
        name = zone["name"]
        openings = []
        if neighbour is None and length > 5:
            if name == "low apron" and side == "S":
                openings.append(W(length*.5, 2.8, .20, 2.30, door=True, solid=True,
                                  frame=TRIM, leaf="#847f75", depth=.14, sill=False, head=None))
            elif name == "tall barn" and side == "S":
                openings.append(W(length*.54, 2.9, .14, 2.94, door=True, solid=True,
                                  frame=TRIM, leaf="#8c8276", depth=.15, sill=False, head=None))
            elif name == "west gable" and side == "W":
                openings.append(W(length*.43, 1.03, .31, 2.41, door=True,
                                  frame=TRIM, leaf="#76716a", depth=.16, sill=False, head=None))
            elif name == "west link" and side == "S":
                openings.extend(W(length*f, 1.0, 1.07, 2.1, frame=TRIM,
                                  bars=(0, 1), depth=.15) for f in (.28,.72))
            elif name == "east shed" and side == "N":
                openings.append(W(length*.64, 1.08, .7, 2.8, door=True, solid=True,
                                  frame=TRIM, leaf="#757771", depth=.14, head=None, sill=False))

        wall = "#a8a397" if name.startswith("west") else "#92897c"
        slot = "clapboard" if name.startswith("west") else "board_batten"
        return dict(color=wall, slot=slot, ops=openings,
                    base=(.4, "concrete", "#8b8880"))

    levels = {
        0:[1.28, 1.08, .95, .91], 3:[.86, .73],
        4:[.70, .59, .51, .39, .27, .24, .13],
        5:[.12, -.14, -.29], 12:[.47, .38, .15, .10, -.18, -.45, -.68],
    }
    stand(mesh, zones, lod, -1.4, facade, cope=TRIM, g=slope(ring, levels))

    # The aerial shows a dark solar array on the pale east roof, facing south.
    def panel(u0, u1, v0, v1, raise_m, material, color):
        mesh.poly([(u, v, south[1]*v+south[2]+raise_m) for u,v in
                   ((u0,v0),(u1,v0),(u1,v1),(u0,v1))], material, color)

    panel(20.85, 28.15, -8.83, -4.79, .055, "metal", "#4c5356")
    cols, rows = (8, 3) if not lod else (1, 1)
    for i in range(cols):
        for j in range(rows):
            a, b = 20.94+i*7.12/cols, -8.74+j*3.86/rows
            panel(a, a+7.12/cols-.04, b, b+3.86/rows-.04, .069, "glass", "#343e49")


draw.angle = ANGLE
build = turned(draw)
