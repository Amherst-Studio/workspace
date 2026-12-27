"""Puffton Village, the block toa-4757: three pavilions, blue siding.
MEASURED: place, turn and knee height of each pavilion from the laser scan of this record; ground from the ground file.
FOUND https://pufftonvillage.com/ : community map and gallery; here the wall colour from the closer drone view (fairly sure).
INFERRED, MADE UP: see cloud_northwest_apartments_common.py.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_northwest_apartments_common import block

NAME,IDS='cloud_northwest_apartments_d',['toa-4757']
build=block(dict(id='toa-4757',angle=-10.12,wall='blue',seed=4,
    pavs=[('P',1,-14.34,-6.05,6.53),('P',1,14.99,-3.67,7.12),('S',0,-0.89,9.91,6.85)]))
