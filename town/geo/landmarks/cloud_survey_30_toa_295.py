"""Upper Orchard condominium block toa-295.

MEASURED: Town outline and roof planes fitted to this block's lidar.
FOUND: The 2025 MassGIS aerial shows a light gray roof and the walks
around the inside of the bend. INFERRED: entries face those walks.
MADE UP: cladding, openings and joinery. See out/research/toa-295.md.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_30_common import build_condos

NAME = "cloud_survey_30_toa_295"
IDS = ["toa-295"]
JOINS = (
    ((3.46, 3.69,), (-0.77, 14.67,),),
    ((0.17, -4.99,), (-10.29, -10.33,),),
)
WINGS = (
    ((10, 12), ((-0.214, 0.453, 1.68), (0.208, -0.46, 8.017), (-0.454, -0.205, 12.473))),
    ((-4, 3), ((-0.659, 0.248, 3.933), (0.655, -0.245, 9.293), (0.248, 0.629, 9.988))),
    ((0, -15), ((-0.445, -0.204, 1.702), (0.446, 0.208, 7.908), (-0.205, 0.448, 12.341))),
)
CROSSES = (
    ((-9, 7.8, -0.9, 15), ((0.438, 0.204, 4.245), (-0.446, -0.219, 5.449))),
    ((-14, -10.6, -7.7, -2), ((-0.172, 0.466, 5.644), (0.239, -0.442, 4.8))),
)


def build(b, lod, m, pieces):
    build_condos(b, lod, m, JOINS, WINGS, (13, 14,),
                 ((-3.9, 5, 5.7, 6.7,), (-6, -3.4, 5.6, 6.65,),), "#b3afa2", CROSSES)
