"""Hipped Boulders block between the woodland and the east courtyard.

The shifted end hips and taller north ridge come from this block's scan.
The aerial shows west-side courts and an east courtyard walk. No gallery
photo matches this roof type; siding, doors, windows and lights are inferred.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_31_common import draw

NAME = 'cloud_survey_31_toa_15762'
IDS = ['toa-15762']
HIPS = (
    (-3.77, 5.05, -26.70, -16.10, 5.39, 8.02),
    (-6.18, 4.80, -7.10, 7.04, 4.99, 7.76),
    (-3.60, 5.34, 16.53, 26.70, 5.50, 8.02),
)


def build(record, lod, mesh, pieces):
    draw(record, lod, mesh, courts=-1, color='#9e9e96', hips=HIPS,
         link=(6.44, -.53), cap='#858984')
