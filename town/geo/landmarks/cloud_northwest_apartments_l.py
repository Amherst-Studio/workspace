"""Puffton Village, the block toa-4753: three pavilions, white siding.
MEASURED: place, turn and knee height of each pavilion from the laser scan of this record; ground from the ground file.
FOUND https://pufftonvillage.com/ : community map and gallery; here the white walls seen in the whole-site drone view.
INFERRED, MADE UP: see cloud_northwest_apartments_common.py.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_northwest_apartments_common import block

NAME,IDS='cloud_northwest_apartments_l',['toa-4753']
build=block(dict(id='toa-4753',angle=8.59,wall='white',seed=12,
    pavs=[('P',1,9.74,0.63,6.82),('P',0,-6.18,14.29,6.81),('P',0,-3.88,-15.07,6.81)]))
