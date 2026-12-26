"""Upper Orchard condominium block toa-258.

MEASURED: Town outline and roof planes fitted to this block's lidar.
FOUND: The 2025 MassGIS aerial shows a light gray roof and the walks
around the inside of the bend. INFERRED: entries face those walks.
MADE UP: cladding, openings and joinery. See out/research/toa-258.md.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_30_common import build_condos

NAME = "cloud_survey_30_toa_258"
IDS = ["toa-258"]
JOINS = (
    ((-5.65, 1.09,), (-6.06, 9.79,),),
    ((0.57, -5.53,), (12.43, -6.66,),),
)
WINGS = (
    ((-13, 6,), ((0.503, -0.014, 11.339,), (0.025, 0.466, 2.273,), (-0.037, -0.449, 6.835,),),),
    ((-1, 4,), ((0.505, 0.476, 5.076,), (-0.49, -0.471, 8.015,),),),
    ((6, -12,), ((0.495, -0.02, 2.257,), (-0.49, 0.005, 7.121,), (0.006, 0.497, 11.121,),),),
)


CROSSES = (
    ((-6.3, 7.0, 3.2, 14.0), ((-.499,-.005,3.859),(.487,-.043,6.147))),
    ((8.05, -6.74, 13.2, 2.2), ((.008,.488,5.718),(-.023,-.495,3.937))),
)


def build(b, lod, m, pieces):
    build_condos(b, lod, m, JOINS, WINGS, (17, 19, 20, 21, 23,),
                 ((-2.8, 5.55, 5.8, 6.63,), (5.05, -3.2, 5.8, 6.62,),), "#b4b1a5", CROSSES)
