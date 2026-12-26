"""Northern 1967 condo block. LOOKS UNPROVEN at ground level.

MEASURED: Survey footprint and three offset gable levels.
FOUND: MassGIS 2025 shows brown roofing and parking on the west.
INFERRED: West is the entrance side. MADE UP: Siding below the eaves,
windows and door hardware.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_04_common import condo

NAME = "cloud_survey_04_toa_10489"
IDS = ["toa-10489"]
build = condo(-9.81, (-8.60, -.83),
              ((.16, 7.23, .326, .328), (1.37, 9.75, .321, .323),
               (.48, 6.48, .324, .327)), -1)
