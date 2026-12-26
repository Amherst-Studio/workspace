"""The Boulders hipped block beside Southpoint Drive.

Measured from the scan and MassGIS aerial: three high hips, two lower links
and the parking-facing courts on the west. The public complex gallery
shows different blocks. Facade materials, windows and doors are inferred.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_31_common import draw

NAME = 'cloud_survey_31_toa_15832'
IDS = ['toa-15832']
HIPS = (
    (-5.23, 5.25, -24.80, -16.48, 5.24, 7.76),
    (-5.53, 5.02, -7.2, 7.03, 5.12, 7.83),
    (-5.04, 5.52, 16.38, 24.93, 5.28, 7.89),
)


def build(record, lod, mesh, pieces):
    draw(record, lod, mesh, courts=-1, color='#a6a096', hips=HIPS,
         link=(6.32, -.50), cap='#8b8982')
