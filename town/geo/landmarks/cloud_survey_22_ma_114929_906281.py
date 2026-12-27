"""Eastern Presidential Apartments block. Exact elevations LOOKS UNPROVEN.

MEASURED: offset gables and roof slopes from lidar.
FOUND: two solar arrays on south roof slopes in the MassGIS aerial.
INFERRED: brick, sash and entry hoods from the management photo of this row.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_survey_22_common import apartment
from old_campus_common import turned

NAME = 'cloud_survey_22_ma_114929_906281'
IDS = ['ma-114929_906281']
ANGLE = -1.62


def draw(mesh, record, lod, pieces):
    apartment(mesh, record, lod, ANGLE, 1.40,
              ((-4.92, 10.95, .403, -.002), (-1.28, 11.09, .410, -.002)), True)


draw.angle = ANGLE
build = turned(draw)
