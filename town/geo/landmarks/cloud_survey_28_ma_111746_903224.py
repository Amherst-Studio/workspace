"""Mount Warner Road Colonial with an L plan and a tall east roof.

MEASURED: Three roof volumes, perpendicular wing and low connector.
FOUND: MassGIS 2025 shows blue-grey roofing and the south walk and west drive.
INFERRED: The drive serves the short west gable. Entry faces the south walk.
MADE UP: Exact sash schedule, paint below the eaves and entrance hardware.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_28_common import cuts, draw_house, local, sash

NAME = "cloud_survey_28_ma_111746_903224"
IDS = ["ma-111746_903224"]
ANGLE = -16.2
HOUSE = ((-.122, -.415, 7.261), (.157, .485, 9.313))
WEST = ((-.468, .141, 1.405), (.311, -.139, 8.460))
LINK = ((-.146, -.450, 4.008), (.128, .360, 4.755))
REAR = ((-.051, -.10, 4.608),)


def group(x, y):
    u, v = local(ANGLE)(x, y)
    if u > 1.42:
        return (HOUSE,)
    if v > 9.24 and u < -4.81:
        return (WEST, REAR)
    return (WEST, LINK) if v < 2.3 else (WEST,)


def build(record, lod, mesh, pieces):
    layouts = {
        3: sash((.47,)), 4: sash((.24, .72)), 6: [(t, -.02, "garage") for t in (.26, .74)],
        7: sash((.16, .37, .81))+[(.59, .05, "entry")],
        9: sash((.63,)), 11: sash((.13, .32, .70, .88))+sash((.15, .35, .65, .85), 3.06)
        +[(.50, .10, "entry")], 12: sash((.23, .72))+sash((.48,), 3.0),
        13: sash((.16, .38, .62, .84))+sash((.20, .48, .76), 3.04),
        16: sash((.26, .74)), 18: sash((.53,)),
    }
    draw_house(record, lod, mesh, cuts(ANGLE, u=(1.42, -4.81), v=(2.30, 9.24)),
               group, "#bdc0b8", "#889492", layouts)
