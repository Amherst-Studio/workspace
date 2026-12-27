"""Puffton Village, the block toa-4926: three pavilions, white siding.
MEASURED: place, turn and knee height of each pavilion from the laser scan of this record; ground from the ground file.
FOUND https://pufftonvillage.com/ : community map and gallery; here the white walls seen in the closer drone view.
INFERRED, MADE UP: see cloud_northwest_apartments_common.py.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_northwest_apartments_common import block

NAME,IDS='cloud_northwest_apartments_h',['toa-4926']
build=block(dict(id='toa-4926',angle=8.49,wall='white',seed=8,
    pavs=[('P',0,-6.14,14.39,6.85),('P',0,-3.57,-15.02,6.53),('S',3,9.68,0.81,6.84)]))
