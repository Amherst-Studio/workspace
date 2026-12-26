"""2002 Hadley ranch exterior. LOOKS UNPROVEN.

MEASURED: scan-fit central hipped ridge and short stepped wings.
FOUND: 2025 MassGIS shows a warm tan roof, west walk and southwest driveway.
INFERRED: vehicle opening on the driveway wing and pedestrian entry at the
inside corner. Wall colors and specific windows and doors are unverified.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_14_common import ranch


NAME = 'cloud_survey_14_hadley_2002_ranch'
IDS = ['ma-110324_898494']
ELEVATIONS = {
    1: [('window',.24,1.1),('patio',.57,1.83),('short',.82,1.1)],
    2: [('window',.34,1.36),('window',.77,.98)],
    3: [('door',.50,1.13)],
    4: [('short',.50,1.2)],
    5: [('garage',.26,2.74),('garage',.65,2.74)],
    6: [('window',.46,1.55)],
    8: [('short',.52,1.14)],
    9: [('window',.50,1.25)],
    10: [('window',.52,1.40)],
    11: [('window',.43,1.62)],
}


def build(record, lod, m, pieces):
    ranch(record,lod,m,eave=3.61,pitch=37,siding='#b8a38f',trim='#e2d8c4',
          shingles='#c0a88e',elevations=ELEVATIONS)
