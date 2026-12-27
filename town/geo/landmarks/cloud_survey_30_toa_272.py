"""Upper Orchard condominium block toa-272.

MEASURED: Town outline and roof planes fitted to this block's lidar.
FOUND: The 2025 MassGIS aerial shows a light gray roof and the walks
around the inside of the bend. INFERRED: entries face those walks.
MADE UP: cladding, openings and joinery. See out/research/toa-272.md.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_30_common import build_condos

NAME = "cloud_survey_30_toa_272"
IDS = ["toa-272"]
JOINS = (
    ((-5.08, -0.12,), (-9.78, -10.83,),),
    ((3.53, 3.61,), (14.49, -0.04,),),
)
WINGS = (
    ((-15, -1), ((-0.18, -0.442, 1.635), (0.194, 0.444, 8.03), (0.461, -0.177, 12.512))),
    ((1, -4), ((0.286, -0.642, 4.075), (-0.287, 0.638, 9.103), (0.605, 0.255, 9.877), (-0.643, -0.272, 10.16))),
    ((10, 9), ((0.458, -0.175, 1.756), (-0.457, 0.177, 7.764))),
)
CROSSES = (
    ((-10.1, -14, -0.55, -7.8), ((0.441, -0.187, 5.098), (-0.459, 0.199, 4.473))),
    ((8, -8.2, 14.8, 1.02), ((0.156, 0.461, 4.513), (-0.198, -0.451, 5.539))),
)


def build(b, lod, m, pieces):
    build_condos(b, lod, m, JOINS, WINGS, (10, 11, 12,),
                 ((-1.7, -5.1, 5.6, 6.65,), (6.05, -1.6, 5.6, 6.7,),), "#b5afa4", CROSSES)
