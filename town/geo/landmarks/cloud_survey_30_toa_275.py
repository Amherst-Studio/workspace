"""Upper Orchard condominium block toa-275.

MEASURED: Town outline and roof planes fitted to this block's lidar.
FOUND: The 2025 MassGIS aerial shows a light gray roof and the walks
around the inside of the bend. INFERRED: entries face those walks.
MADE UP: cladding, openings and joinery. See out/research/toa-275.md.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_30_common import build_condos

NAME = "cloud_survey_30_toa_275"
IDS = ["toa-275"]
JOINS = (
    ((-6.34, -0.05,), (-10.81, -10.97,),),
    ((2.04, 3.95,), (13.28, 0.6,),),
)
WINGS = (
    ((-14, -3), ((0.165, 0.446, 7.926), (-0.173, -0.457, 1.608), (0.475, -0.167, 11.594))),
    ((0, -3), ((0.296, -0.63, 4.689), (-0.296, 0.631, 8.601), (0.593, 0.306, 10.816), (-0.612, -0.286, 9.201))),
    ((8, 9), ((-0.465, 0.172, 7.134), (0.458, -0.155, 2.462), (-0.164, -0.461, 12.288))),
)
CROSSES = (
    ((-11.1, -14, -2, -7.7), ((-0.44, 0.18, 3.868), (0.493, -0.136, 6.586))),
    ((7.25, -7.8, 14.6, 1.61), ((-0.201, -0.46, 5.571), (0.142, 0.469, 4.726))),
)


def build(b, lod, m, pieces):
    build_condos(b, lod, m, JOINS, WINGS, (0, 1, 21,),
                 ((-2.28, -3.75, 5.55, 6.7,), (5.3, -0.54, 5.55, 6.6,),), "#b9b5a7", CROSSES)
