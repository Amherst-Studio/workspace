"""Puffton Village, the block toa-4852: three pavilions, blue siding.
MEASURED: place, turn and knee height of each pavilion from the laser scan of this record; ground from the ground file.
FOUND https://pufftonvillage.com/ : community map and gallery; here the blue walls seen in the whole-site drone view.
INFERRED, MADE UP: see cloud_northwest_apartments_common.py.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_northwest_apartments_common import block

NAME,IDS='cloud_northwest_apartments_i',['toa-4852']
build=block(dict(id='toa-4852',angle=8.22,wall='blue',seed=9,
    pavs=[('P',1,-14.43,-5.92,6.52),('P',1,14.94,-3.93,7.34),('P',0,-0.78,9.89,6.93)]))
