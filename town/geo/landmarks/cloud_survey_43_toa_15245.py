"""Southwest row of the stepped residential courtyard east of Pomeroy Village.

Five measured roof sections step toward the central courtyard. The current
MassGIS aerial shows a low end shed, warm gray-brown roofs and pale siding
at the exposed ends. Window patterns, entries and fixtures are inferred.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_43_common import row

NAME = "Pomeroy Village southwest residential row"
IDS = ["toa-15245"]
build = row(-17.23, [
    (-16.25, -12.07, 2.93, 7.93),
    (-12.07, -6.31, 3.51, 8.23),
    (-6.31, -.84, 1.05, 8.23),
    (-.84, 4.85, -2.31, 8.38),
    (4.85, 16.10, -1.72, 8.69),
], "N", ("#998778", "#968374", "#9c8b7b"),
    shed=((13.34, -9.5, 16.10, 5.0), (-.22, 0, 6.21)))
