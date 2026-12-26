"""Swallow Farms Cape on an angled plan with a long north roof.

MEASURED: two ridge directions, lower end roofs and a porch wing.
FOUND: MassGIS 2025 aerial shows charcoal shingles and the northeast drive.
INFERRED: the northeast return serves the main entrance.
MADE UP: openings, trim and siding where exterior photographs are unavailable.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_11_common import house

NAME = "cloud_survey_11_toa_384"
IDS = ["toa-384"]

def build(record, lod, mesh, pieces):
    roofs = [
        (36, (-15.5, 9.85, -13.85, 2.9), [(-0.1161, 0.9398, 16.3025), (0.1161, -0.9229, 5.2037), (0.7138, 0.2395, 17.2773), (-0.7039, 0.24, 13.2306)], '#5d6061'),
        (36, (-8.75, 4.96, -13.88, -7.6), [(-0.0245, 0.2402, 9.2649), (0.0, -0.88, 0.29)], '#595e61'),
        (36, (-15.47, -8.22, -11.3, 0.71), [(-0.1853, 0.8489, 10.8884), (-0.0884, -0.6718, 3.7233)], '#5f6263'),
        (102.3, (0.04, 18.58, -6.37, 5.39), [(0.0222, 0.9884, 9.2921), (0.2195, -0.7921, 5.4327)], '#565e62'),
        (102.3, (17.99, 21.65, 0.74, 5.37), [(-0.004, -0.0473, 2.249)], '#6a6c69'),
        (102.3, (-3.0, 6.54, -8.12, 1.32), [(-0.24, 0.8538, 10.5433), (0.24, -0.7305, 4.5737)], '#606465'),
    ]
    windows = {
        3: ((2.4,1.25,.65,1.20,False),(5.0,1.22,.65,1.20,False)),
        8: ((3.3,1.23,.60,1.20,False),(8.1,2.49,.0,2.23,True)),
        10: ((2.4,1.27,.64,1.14,False),(5.0,.96,.03,2.10,True)),
        11: ((2.3,1.20,.62,1.16,False),(6.8,1.25,.62,1.16,False),
             (11.5,1.26,.62,1.16,False)),
        12: ((2.9,1.25,.62,1.16,False),(6.9,1.33,.62,1.16,False)),
        15: ((2.6,1.32,.60,1.20,False),(6.9,1.2,.60,1.20,False),
             (11.2,1.34,.60,1.20,False)),
        18: ((2.0,1.33,.61,1.19,False),(5.1,1.04,.04,2.10,True),
             (8.0,1.27,.61,1.19,False)),
        19: ((1.7,1.2,.60,1.18,False),),
    }
    house(mesh, record, lod, roofs, windows, "#b1a48c", "#e0d5bb", -.68)
