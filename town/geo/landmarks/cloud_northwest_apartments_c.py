"""Puffton Village, the block toa-4798: three pavilions, blue siding.
MEASURED: angle, the three pavilions (kind, quarter turns, centre, knee height) fitted to scan/toa-4798.npz; ground from the scan's list.
FOUND https://pufftonvillage.com/ : community map for which block this is, wall colour blue (drone view).
INFERRED, MADE UP: see cloud_northwest_apartments_common.py.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_northwest_apartments_common import block

NAME,IDS='cloud_northwest_apartments_c',['toa-4798']
build=block(dict(id='toa-4798',angle=7.76,wall='blue',seed=3,
    pavs=[('S', 0, -0.9, 9.89, 6.93),
          ('P', 1, -14.26, -6.16, 6.69),
          ('P', 3, 15.09, -3.61, 6.86)]))
