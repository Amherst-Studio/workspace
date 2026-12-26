"""Western Presidential Apartments block. LOOKS UNPROVEN.

MEASURED: two staggered gables and low eaves, fitted to lidar.
FOUND: MassGIS shows the southern parking walk and the plain gray roof.
INFERRED: siding and exterior openings, including doors from the walk.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_survey_22_common import apartment
from old_campus_common import turned

NAME = 'cloud_survey_22_ma_114839_906268'
IDS = ['ma-114839_906268']
ANGLE = 13.70


def draw(mesh, record, lod, pieces):
    apartment(mesh, record, lod, ANGLE, 1.45,
              ((-2.82, 10.93, .424, -.001), (-4.41, 10.93, .419, -.001)), False)


draw.angle = ANGLE
build = turned(draw)
