"""Alpine Commons apartment block.

MEASURED: TOA ring, grade profiles and laser cross sections, 4.94/4.91 m eaves and 7.92 m ridge.
FOUND: MassGIS 2025 shows the rectangular gabled roof, grouped vents,
and the adjoining parking court. Alpine Commons' site plan confirms the complex.
INFERRED: southwest parking approach and same complex's clapboard and trim.
MADE UP: opening positions and widths, threshold details and service fittings.
"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_44_common import block

NAME = 'cloud_survey_44_toa_16871'
IDS = ['toa-16871']


def build(record, lod, mesh, pieces):
    block(record, lod, mesh, (4.94, 4.91), 7.92, .50, 0, None, (-.07, -.08, .01, -.03))
