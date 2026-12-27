"""Mount Warner Road Colonial with an L plan and a tall east roof.

MEASURED: Three roof volumes, perpendicular wing and low connector.
FOUND: MassGIS 2025 shows blue-grey roofing and the south walk and west drive.
INFERRED: The drive serves the short west gable. Entry faces the south walk.
MADE UP: Exact sash schedule, paint below the eaves and entrance hardware.
"""
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_28_common import Finish, cuts, draw_house, local, sash

NAME = "cloud_survey_28_ma_111746_903224"
IDS = ["ma-111746_903224"]
ANGLE = -16.2
HOUSE = ((-.122, -.415, 7.261), (.157, .485, 9.313))
WEST = ((-.468, .141, 1.405), (.311, -.139, 8.460))
def plane(du, dv, h):
    angle = math.radians(ANGLE)
    return (du*math.cos(angle)-dv*math.sin(angle),
            du*math.sin(angle)+dv*math.cos(angle), h)


# Parallel east-west grades on the connector and a separate low north gable.
LINK = (plane(0, -.56, 4.01), plane(0, .50, 6.13))
REAR = (plane(.38, 0, 7.212), plane(-.50, 0, -.18))


def group(x, y):
    u, v = local(ANGLE)(x, y)
    if u > .33:
        return (HOUSE,)
    if v > 9.24:
        return (REAR,)
    return (WEST, LINK) if v < 2.3 else (WEST,)


def build(record, lod, mesh, pieces):
    layouts = {
        3: sash((.47,)), 4: sash((.24, .72)), 6: [(t, -.02, "garage") for t in (.26, .74)],
        7: sash((.16, .37, .81))+[(.59, .13, "stoop")],
        9: sash((.63,)), 11: sash((.13, .28, .72, .87))+sash((.13, .31, .50, .69, .87), 3.02)
        +[(.50, .10, "entry")], 12: sash((.23, .72))+sash((.48,), 3.0),
        13: sash((.16, .38, .62, .84))+sash((.20, .48, .76), 3.04),
        16: sash((.26, .74)), 18: sash((.53,)),
    }
    draw_house(record, lod, mesh, cuts(ANGLE, u=(.33,), v=(2.30, 9.24)),
               group, Finish("#8f9d80", "#eee5cc", "#794b3e", "#949181", .91, (2, 1), "shed"), "#889492", layouts)
