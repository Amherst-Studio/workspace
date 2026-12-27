"""Hipped Boulders block facing the east-side courts.

The site aerial shows the mirrored court layout and west-facing roof
projections. The scan sets the link and hip dimensions and heights.
No gallery photo matches this block type; wall finishes and openings
are inferred.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_31_common import draw

NAME = 'cloud_survey_31_toa_15795'
IDS = ['toa-15795']
HIPS = (
    (-5.41, 5.14, -24.92, -16.40, 5.28, 7.85),
    (-5.13, 5.78, -7.13, 7.28, 5.16, 8.02),
    (-5.33, 5.39, 16.38, 24.91, 5.30, 7.98),
)


def build(record, lod, mesh, pieces):
    draw(record, lod, mesh, courts=1, color='#a6a195', hips=HIPS,
         link=(6.24, .54), cap='#888b82')
