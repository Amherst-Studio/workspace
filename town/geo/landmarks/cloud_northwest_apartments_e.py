"""Puffton Village, the block toa-4854: three pavilions, blue siding.
MEASURED: place, turn and knee height of each pavilion from the laser scan of this record; ground from the ground file.
FOUND https://pufftonvillage.com/ : community map and gallery; here the blue walls seen in the closer drone view.
INFERRED, MADE UP: see cloud_northwest_apartments_common.py.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_northwest_apartments_common import block

NAME,IDS='cloud_northwest_apartments_e',['toa-4854']
build=block(dict(id='toa-4854',angle=8.36,wall='blue',seed=5,
    pavs=[('P',1,14.19,6.03,6.9),('P',1,-15.17,3.67,6.96),('S',2,1.15,-9.79,7.04)]))
