"""Alpine Commons parking court block.

MEASURED: TOA ring, ground profiles and scan cross section, 5.18/5.19 m
eaves and 8.80 m ridge.
FOUND: 2025 MassGIS aerial shows the two roof planes and northwest entry
hood. Alpine Commons property map and exterior photo establish the complex
and its clapboard and white trim family.
INFERRED: southeast parking approach and the family facade treatment.
MADE UP: opening positions and widths, door hardware and rear fixtures.
"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_44_common import block

NAME = 'cloud_survey_44_toa_16957'
IDS = ['toa-16957']


def build(record, lod, mesh, pieces):
    block(record, lod, mesh, (5.18, 5.19), 8.80, .50, 2, 0, (-.07, -.08, -.10, -.09))
