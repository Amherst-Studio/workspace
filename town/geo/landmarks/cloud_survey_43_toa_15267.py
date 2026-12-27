"""North row of the stepped residential courtyard east of Pomeroy Village.

Measured five roofs and stepped footprint from the scan. The 2025 MassGIS
aerial shows brown shingles, pale ends and the south-facing courtyard.
Door, window and trim details on all sides are inferred.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_43_common import row

NAME = "Pomeroy Village north residential row"
IDS = ["toa-15267"]
build = row(.63, [
    (-15.04, -8.54, 2.87, 8.75),
    (-8.54, -3.09, .52, 8.44),
    (-3.09, 3.12, -.62, 8.74),
    (3.12, 8.61, -3.59, 8.44),
    (8.61, 15.07, -4.72, 8.74),
], "S", ("#938474", "#968674", "#8f806e"))
