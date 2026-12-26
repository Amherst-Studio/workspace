"""Puffton Village, the block toa-4916: three pavilions, white siding.
MEASURED: place, turn and knee height of each pavilion from the laser scan of this record; ground from the ground file.
FOUND https://pufftonvillage.com/ : community map and gallery; here the white walls seen in the closer drone view.
INFERRED, MADE UP: see cloud_northwest_apartments_common.py.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_northwest_apartments_common import block

NAME,IDS='cloud_northwest_apartments_f',['toa-4916']
build=block(dict(id='toa-4916',angle=8.37,wall='white',seed=6,
    pavs=[('P',0,6.05,-14.24,6.73),('P',0,3.64,15.18,6.86),('S',1,-9.95,-0.87,6.89)]))
