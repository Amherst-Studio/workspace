"""Swallow Farms colonial with a north wing and two short cross gables.

MEASURED: the stepped roof and several cross ridges come from the scan.
FOUND: MassGIS 2025 aerial shows pale grey roofing and the east drive.
INFERRED: vehicle approach on the east and smaller openings by rear patios.
MADE UP: actual window layout, entrance and wall materials.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_11_common import house

NAME = "cloud_survey_11_toa_371"
IDS = ["toa-371"]

def build(record, lod, mesh, pieces):
    a = -3.1
    roofs = [
        (-3.1, (-3.16, 12.0, -19.65, 2.0), [(0.5712, 0.0096, 8.1758), (-0.5304, -0.0156, 9.7299)], '#969794'),
        (-3.1, (-3.2, 11.96, -19.65, -12.4), [(-0.037, 0.8149, 21.1679), (0.0324, -0.7181, -1.6344)], '#999a97'),
        (-3.1, (-7.8, 3.9, -3.9, 17.33), [(0.5796, 0.0113, 8.0992), (-0.55, -0.24, 9.0438)], '#8e908c'),
        (-3.1, (-7.8, 6.45, -4.15, 3.37), [(-0.24, 0.8052, 8.5335), (0.0238, -0.7566, 8.6044)], '#969794'),
        (-3.1, (-14.6, -1.9, 6.84, 17.34), [(-0.0104, 0.6765, -1.3012), (0.0146, -0.6813, 15.4024)], '#939693'),
    ]
    windows = {
        0: ((3.2,1.26,.56,1.2,False),(7.0,1.22,.56,1.2,False),
            (10.7,1.24,3.22,1.2,False)),
        7: ((2.1,1.28,.55,1.2,False),(3.8,1.1,3.28,1.2,False)),
        8: ((1.6,1.3,.58,1.18,False),(4.2,1.26,.58,1.2,False)),
        10: ((2.6,1.45,.51,1.2,False),(5.8,1.10,.01,2.10,True),
             (8.8,1.43,.51,1.2,False)),
        13: ((3.1,2.54,.0,2.27,True),(7.4,2.44,.0,2.27,True),
             (10.8,1.1,.62,1.1,False)),
        14: ((4.1,1.35,.59,1.1,False),(8.4,1.56,.59,1.1,False),
             (12.6,1.32,.59,1.1,False)),
        15: ((4.8,1.31,.58,1.12,False),),
        17: ((2.5,1.3,.51,1.18,False),(6.6,1.3,.51,1.18,False)),
        18: ((2.0,1.2,.53,1.1,False),),
    }
    house(mesh, record, lod, roofs, windows, "#b6b7ab", "#dbd9ce", -.66)
