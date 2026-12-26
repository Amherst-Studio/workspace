"""Puffton Village, the block toa-4910: three pavilions, blue siding.
MEASURED: place, turn and knee height of each pavilion from the laser scan of this record; ground from the ground file.
FOUND https://pufftonvillage.com/ : community map and gallery; here the blue walls seen in the closer drone view.
INFERRED, MADE UP: see cloud_northwest_apartments_common.py.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_northwest_apartments_common import block

NAME,IDS='cloud_northwest_apartments_m',['toa-4910']
build=block(dict(id='toa-4910',angle=8.23,wall='blue',seed=13,
    pavs=[('S',3,9.76,0.76,6.82),('P',0,-6.13,14.32,6.8),('P',0,-4.37,-15.04,6.65)]))
