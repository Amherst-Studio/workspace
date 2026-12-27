"""Presidential Apartments, east block.

MEASURED: three roof runs, independent of the west block. Isolated high
returns near the east end correspond to the trees beside the roof.
FOUND: standing three-pavilion outline, shingle roofs and south parking approach.
INFERRED: wall materials, window layout and entrance details.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_34_common import apartment

NAME = 'cloud_survey_34_toa_3728'
IDS = ['toa-3728']


def build(record, lod, mesh, pieces):
    apartment(record, lod, mesh, 11.0,
              (((-10.66, -4.17), (-10.65, 3.60)),
               ((10.14, -4.08), (9.35, 3.52))),
              ((.57, 8.12, .43), (-.52, 10.57, .44), (.67, 8.14, .43)))
