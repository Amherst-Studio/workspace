"""Southern 1967 condominium block. LOOKS UNPROVEN at ground level.

MEASURED: Rotated plan, shorter wings and three separate ridge heights.
FOUND: Brown roofing and an approach from the north in MassGIS 2025.
INFERRED: Entrances face the parking court. MADE UP: Cladding and openings.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_04_common import condo

NAME = "cloud_survey_04_toa_10437"
IDS = ["toa-10437"]
build = condo(-101.37, (-4.21, 4.18),
              ((.36, 7.08, .326, .319), (.71, 9.58, .328, .320),
               (-.96, 6.39, .324, .327)), -1)
