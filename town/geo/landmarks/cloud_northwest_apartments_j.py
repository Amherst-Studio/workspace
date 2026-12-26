"""Puffton Village, the block toa-4733: three pavilions, blue siding.
MEASURED: place, turn and knee height of each pavilion from the laser scan of this record; ground from the ground file.
FOUND https://pufftonvillage.com/ : community map and gallery; here the wall colour from a far corner of the closer drone view (unsure).
INFERRED, MADE UP: see cloud_northwest_apartments_common.py.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_northwest_apartments_common import block

NAME,IDS='cloud_northwest_apartments_j',['toa-4733']
build=block(dict(id='toa-4733',angle=8.04,wall='blue',seed=10,
    pavs=[('P',1,14.29,6.33,6.86),('P',1,-15.11,3.65,7.11),('S',2,1.05,-9.76,6.88)]))
