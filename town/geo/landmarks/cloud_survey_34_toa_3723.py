"""Presidential Apartments, west block.

MEASURED: three offset gabled pavilions and the south parking approach.
FOUND: MassGIS shows a standing block and gray shingles.
INFERRED: opening rhythm, ground floor entrance treatment and wall finishes.
MADE UP: door lights and exact service details.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_34_common import apartment

NAME = 'cloud_survey_34_toa_3723'
IDS = ['toa-3723']


def build(record, lod, mesh, pieces):
    apartment(record, lod, mesh, -1.0, (((-11.75, -4.15), (-10.82, 3.60)),
               ((11.89, -4.08), (10.66, 3.61))),
              ((.55, 8.13, .43), (-.85, 10.78, .43), (.61, 8.09, .43)))
