"""Puffton Village, the block toa-4841: three pavilions and the laundry house, white siding.
MEASURED: place, turn and knee height of each pavilion, and the laundry house, from the laser scan of this record; ground from the ground file.
FOUND https://pufftonvillage.com/ : community map and gallery; here the walls not made out among the trees; white chosen.
INFERRED, MADE UP: see cloud_northwest_apartments_common.py.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_northwest_apartments_common import block

NAME,IDS='cloud_northwest_apartments_n',['toa-4841']
build=block(dict(id='toa-4841',angle=8.74,wall='white',seed=14,
    pavs=[('S',3,9.5,1.78,6.92),('P',0,-6.32,15.46,6.93),('P',0,-3.97,-13.95,6.77)],shed=(6.68,-18.6,-90,9.7,3.65,2.95,5.2,1)))
