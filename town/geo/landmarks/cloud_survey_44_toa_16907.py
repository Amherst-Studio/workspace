"""Alpine Commons apartment block.

MEASURED: TOA ring, grade profiles and laser cross sections, 5.25/5.18 m eaves and 8.06 m ridge. Tall southwest returns follow the tree canopy.
FOUND: MassGIS 2025 shows the rectangular gabled roof, grouped vents,
and the adjoining parking court. Alpine Commons' site plan confirms the complex.
INFERRED: northeast parking approach and same complex's clapboard and trim.
MADE UP: opening positions and widths, threshold details and service fittings.
"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_44_common import block

NAME = 'cloud_survey_44_toa_16907'
IDS = ['toa-16907']


def build(record, lod, mesh, pieces):
    block(record, lod, mesh, (5.25, 5.18), 8.06, .50, 2, None, (-.06, -.07, -.01, .00))
