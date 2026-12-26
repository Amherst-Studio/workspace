"""Southeast row of the stepped residential courtyard east of Pomeroy Village.

The scan gives six ridge sections and a south lean-to. The 2025 MassGIS
aerial shows pale end cladding, brown shingles and small south pads.
Window patterns, courtyard entries and rear openings are inferred.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_43_common import row

NAME = "Pomeroy Village southeast residential row"
IDS = ["toa-15247"]
build = row(21.06, [
    (-16.72, -10.02, -3.22, 8.29),
    (-10.02, -4.25, -3.90, 8.00),
    (-4.25, 1.35, -1.53, 8.30),
    (1.35, 6.97, 1.45, 8.29),
    (6.97, 12.80, 5.05, 8.31),
    (12.80, 16.98, 4.39, 8.00),
], "N", ("#988877", "#938371", "#978675"),
    shed=((-17.0, -10.2, -4.27, -7.29), (0, .49, 9.65)))
