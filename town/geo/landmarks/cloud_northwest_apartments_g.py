"""Puffton Village, the block toa-4869: three pavilions and the laundry house, blue siding.
MEASURED: place, turn and knee height of each pavilion, and the laundry house, from the laser scan of this record; ground from the ground file.
FOUND https://pufftonvillage.com/ : community map and gallery; here the blue walls seen in the closer drone view.
INFERRED, MADE UP: see cloud_northwest_apartments_common.py.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_northwest_apartments_common import block

NAME,IDS='cloud_northwest_apartments_g',['toa-4869']
build=block(dict(id='toa-4869',angle=8.55,wall='blue',seed=7,
    pavs=[('P',0,-6.76,14.79,6.73),('P',0,-4.57,-14.62,6.59),('S',3,8.98,1.2,7.07)],shed=(13.5,-9.5,0,9.7,3.4,3.25,5.35,-1)))
