"""Puffton Village, the block toa-4804: three pavilions, white siding.
MEASURED: angle, the three pavilions (kind, quarter turns, centre, knee height) fitted to scan/toa-4804.npz; ground from the scan's list.
FOUND https://pufftonvillage.com/ : community map for which block this is, wall colour white (drone views).
INFERRED, MADE UP: see cloud_northwest_apartments_common.py.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_northwest_apartments_common import block

NAME,IDS='cloud_northwest_apartments_b',['toa-4804']
build=block(dict(id='toa-4804',angle=-10.12,wall='white',seed=2,
    pavs=[('P', 2, -6.12, 14.25, 6.82),
          ('S', 3, 9.77, 0.74, 6.97),
          ('P', 2, -3.67, -15.12, 6.61)]))
