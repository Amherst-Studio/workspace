"""Upper Orchard condominium block toa-290.

MEASURED: Town outline and gable/hip planes from this block's scan.
FOUND: The 2025 MassGIS aerial shows pale gray shingles and a walk on the
inside of the bend. INFERRED: doors open to that walk. MADE UP: individual
facade materials, joinery and openings. See out/research/toa-290.md.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_30_common import build_condos

NAME = "cloud_survey_30_toa_290"
IDS = ["toa-290"]
JOINS = (((-.79, 4.96), (8.76, 11.57)), ((-2.78, -3.86), (2.81, -14.34)))
WINGS = (
    ((0, 14), ((0.422, 0.262, 2.091), (-0.423, -0.254, 8.162), (0.254, -0.416, 12.79))),
    ((4, -2), ((-0.682, 0.162, 9.482), (0.684, -0.167, 4.494), (-0.162, -0.637, 10.279), (0.151, 0.665, 10.391))),
    ((-8, -11), ((0.253, -0.419, 2.135), (-0.264, 0.416, 8.129), (0.423, 0.26, 12.921))),
)
CROSSES = (
    ((5.4, 2, 13.5, 11.8), ((-0.262, 0.414, 4.666), (0.252, -0.423, 5.783))),
    ((1.95, -14.6, 10.2, -7.4), ((-0.417, -0.24, 4.813), (0.405, 0.281, 5.964))),
)


def build(b, lod, m, pieces):
    build_condos(b, lod, m, JOINS, WINGS, (0,1,2),
                 ((2.2,-5.2,5.6,6.77),(4.5,5.5,6.05,7.13)), "#b4afa3", CROSSES)
