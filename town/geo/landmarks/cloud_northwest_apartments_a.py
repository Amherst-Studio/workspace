"""Puffton Village, the block toa-4834: three pavilions, white siding.
MEASURED: angle, the three pavilions (kind, quarter turns, centre, knee height) fitted to scan/toa-4834.npz; ground from the scan's list.
FOUND https://pufftonvillage.com/ : community map for which block this is, wall colour white (distant drone view; the least certain).
INFERRED, MADE UP: see cloud_northwest_apartments_common.py.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_northwest_apartments_common import block

NAME,IDS='cloud_northwest_apartments_a',['toa-4834']
build=block(dict(id='toa-4834',angle=8.53,wall='white',seed=1,
    pavs=[('P', 2, 3.54, 15.25, 6.94),
          ('S', 1, -9.95, -0.91, 6.93),
          ('P', 0, 6.05, -14.18, 6.62)]))
