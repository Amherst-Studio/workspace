"""Puffton Village, the block toa-4768: three pavilions, white siding.
MEASURED: place, turn and knee height of each pavilion from the laser scan of this record; ground from the ground file.
FOUND https://pufftonvillage.com/ : community map and gallery; here the white walls seen in the whole-site drone view, partly behind trees.
INFERRED, MADE UP: see cloud_northwest_apartments_common.py.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_northwest_apartments_common import block

NAME,IDS='cloud_northwest_apartments_k',['toa-4768']
build=block(dict(id='toa-4768',angle=-12.5,wall='white',seed=11,
    pavs=[('P',0,3.64,15.1,6.81),('P',0,6.15,-14.32,6.82),('P',1,-9.92,-1.17,6.82)]))
