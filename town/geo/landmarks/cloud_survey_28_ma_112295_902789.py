"""Hillside Drive Colonial with a cross ridge and a hipped rear projection.

MEASURED: Scan planes for the north block, crossing ridge and back wing.
FOUND: MassGIS 2025 shows different roof slopes and a pool behind the west side.
INFERRED: Use the east drive as the street approach.
MADE UP: Below-eave materials, sash spacing, gates and thresholds.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_28_common import Finish, cuts, draw_house, local, sash

NAME = "cloud_survey_28_ma_112295_902789"
IDS = ["ma-112295_902789"]
ANGLE = 8.56
BLOCK = ((.141, -.694, 9.433), (-.114, .704, 5.263))
CROSS = ((.629, .111, 7.098), (-.968, -.185, 10.746))
WING = ((.654, .117, 9.460), (-.636, -.092, 11.102), (-.104, .656, 13.71),
        (.129, -.717, 6.139))


def group(x, y):
    _, v = local(ANGLE)(x, y)
    if v < -2.0:
        return (WING, CROSS)
    return (BLOCK, CROSS)


def build(record, lod, mesh, pieces):
    layouts = {
        0: sash((.20, .76))+[(.83, 3.05, "pair")]+sash((.49,), 3.2)+[(.50, .12, "entry")],
        1: sash((.12, .29, .49, .67, .86))+sash((.17, .35, .63, .83), 3.3),
        2: sash((.26, .72))+sash((.38, .68), 3.32),
        3: [(t,.09,"garage") for t in (.26, .74)],
        4: sash((.23,.73))+sash((.46,), 3.3), 5: sash((.26,.76))+[(.50,.13,"stoop")],
        7: sash((.47,)), 8: sash((.50,)), 9: sash((.45,)),
        10: sash((.28,.73))+sash((.48,),3.08), 12: sash((.50,)), 13: sash((.45,)),
    }
    draw_house(record, lod, mesh, cuts(ANGLE,v=(-2.0,)), group,
               Finish("#8198aa", "#f2e8d1", "#865041", "#8f8e85", .90, (1, 2), "hood"), "#99998c", layouts)
