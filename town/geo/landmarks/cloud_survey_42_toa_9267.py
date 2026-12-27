"""Amherst College Landscape and Grounds Building.

MEASURED: long shallow west roof, lower west annex, east gable
and north and south roof planes from the scan.
FOUND: dark roofs, east equipment yard and south parking in MassGIS 2025.
INFERRED: service openings off the south apron and east yard.
MADE UP: wall colours, exact openings and fixtures below the roofline.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_common import tile
from cloud_downtown_route9_common import Body, stand
from old_campus_common import W, bx

NAME = "cloud_survey_42_toa_9267"
IDS = ["toa-9267"]

ROOF = "#50585a"
WALL = "#a19d8c"
BASE = "#88877d"
FRAME = "#5e625d"
GLASS = "#485453"


def build(record, lod, mesh, pieces):
    spans = [
        ("west annex", (-24, -15.65, -20, 22), [(0, 0, 3.18)]),
        ("west shop", (-15.65, 3.30, -12.28, 22), [(-.0345, .002, 3.7389)]),
        ("east gable", (7.21, 21, -5.65, 6.80),
         [(.2464, -.0088, 4.9782), (-.2577, .0075, 11.3836)]),
        ("north shed", (7.21, 21, 6.80, 22), [(-.0041, -.0832, 4.0057)]),
        ("south shop", (7.21, 21, -20, -5.65), [(.0067, .1057, 4.4895)]),
    ]
    zones = tile(record["ring"], [(label, shape, 0, dict(planes=planes))
                                   for label, shape, planes in spans],
                 ("link", 0, dict(planes=[(.0223, .0064, 3.2151)])))
    for zone in zones:
        zone["o"] = dict(bodies=[Body(zone["poly"], zone["o"]["planes"],
                                    slot="roof_membrane", color=ROOF, thick=0)])

    def facade(zone, neighbor, length, side, a, b):
        if neighbor:
            return dict(color=WALL, slot="metal_panel")
        middle = (a[1]+b[1])/2
        ground = max(-1.40, min(.72, -.52 + .045*middle))
        openings = []
        if side == "S" and length > 6.0:
            openings.append(W(length*.46, min(3.2, length*.52), ground+.04, ground+2.80,
                              door=True, solid=True, leaf="#696d68", frame=FRAME, depth=.23))
            if length > 10:
                openings.append(W(length*.84, .93, ground+.10, ground+2.20, door=True,
                                  frame=FRAME, glass=GLASS, depth=.17))
        elif side == "E" and length > 10.5:
            for t in (.30, .72):
                openings.append(W(length*t, 2.72, ground+.07, ground+2.94, door=True,
                                  solid=True, leaf="#696b64", frame=FRAME, depth=.24))
        elif length > 5:
            for t in ((.32, .70) if length > 9 else (.53,)):
                openings.append(W(length*t, 1.35, ground+1.14, ground+2.23,
                                  frame=FRAME, glass=GLASS, bars=(1, 0), depth=.17))

        def details(face, width, used):
            if lod:
                return
            for opening in used:
                if not opening.get("door"):
                    continue
                start, end = opening["x0"], opening["x1"]
                floor = opening["z0"]
                bx(face, start-.08, end+.08, -.01, .24, floor-.11, floor,
                   BASE, "concrete", "")
                if end-start > 2:
                    for x in (start-.22, end+.22):
                        bx(face, x-.055, x+.055, .16, .26, floor-.12, floor+.83,
                           "#9b8551", "metal", "")

        return dict(color=WALL, slot="metal_panel" if zone["name"] == "east gable" else "block",
                    ops=openings, base=(ground+.29, "concrete", BASE), extra=details)

    stand(mesh, zones, lod, -1.44, facade)
