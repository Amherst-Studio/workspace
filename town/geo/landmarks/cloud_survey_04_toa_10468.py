"""Middle 1967 condo block. LOOKS UNPROVEN at ground level.

MEASURED: Local ring, three gable levels, two breaks along the ridge.
FOUND: Brown roof and west parking in the 2025 MassGIS aerial.
INFERRED: West entrances. MADE UP: Cladding, openings and trim.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_04_common import condo

NAME = "cloud_survey_04_toa_10468"
IDS = ["toa-10468"]
build = condo(-9.81, (-8.45, -.73),
              ((.19, 7.25, .327, .329), (1.38, 9.74, .323, .327),
               (.51, 6.48, .324, .325)), -1)
