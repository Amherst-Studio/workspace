"""Upper Orchard condominium block toa-206.

MEASURED: Town outline and roof planes fitted to this block's lidar.
FOUND: The 2025 MassGIS aerial shows a light gray roof and the walks
around the inside of the bend. INFERRED: entries face those walks.
MADE UP: cladding, openings and joinery. See out/research/toa-206.md.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_30_common import build_condos

NAME = "cloud_survey_30_toa_206"
IDS = ["toa-206"]
JOINS = (
    ((-1.35, 4.3,), (8.74, 10.26,),),
    ((-4.16, -4.58,), (0.73, -15.41,),),
)
WINGS = (
    ((1, 14), ((-0.447, -0.235, 7.279), (0.444, 0.235, 2.179), (0.243, -0.446, 12.501))),
    ((3, -3), ((-0.675, 0.214, 8.608), (0.671, -0.211, 4.521), (0.235, 0.628, 10.396), (-0.199, -0.649, 9.274))),
    ((-8, -13), ((0.426, 0.228, 11.05), (-0.224, 0.442, 7.854), (0.218, -0.417, 1.715))),
)
CROSSES = (
    ((0.25, -15.6, 8.6, -8.2), ((-0.464, -0.209, 3.941), (0.44, 0.257, 6.167))),
    ((6, 0.9, 13, 10.4), ((0.2, -0.445, 5.408), (-0.209, 0.449, 4.021))),
)


def build(b, lod, m, pieces):
    build_condos(b, lod, m, JOINS, WINGS, (2, 3, 4, 6,),
                 ((3.7, 3.3, 5.8, 6.75,), (1.15, -6.3, 5.6, 6.64,),), "#b8b4a7", CROSSES)
