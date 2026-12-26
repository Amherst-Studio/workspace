"""Mill Valley Estates, South Amherst: one of the seven small 1989 blocks (toa-15513).

Everything but the numbers is in cloud_south_apartments_common.py (see it for FOUND, INFERRED and MADE UP).
MEASURED here (this block's scan, v = metres along the long axis, north positive): two three-storey cross-gable units (wide gables
12.45 m north and 10.6 m south) either side of the entrance unit (10.85 m), a one-storey wing and a porch at both ends.
MADE UP here: the wall shade (a calm grey, not measured).
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_south_apartments_common import draw

NAME='cloud_south_apartments_block_15513';IDS=['toa-15513']
P=dict(wall='#b6b9ba',front=-1,chimney=(-.2,-16.4,8.2),sections=[
    ('porch',-18.3,-17.1,3.95),
    ('low',-17.1,-13.3,6.8),
    ('main',-13.3,-1.8,12.0,dict(cross=(-5.75,10.6),bay=(-4.75,9.55))),
    ('mid',-1.8,1.7,10.85),
    ('main',1.7,13.5,12.0,dict(cross=(7.6,12.45),bay=(4.0,10.1))),
    ('low',13.5,17.1,7.35),
    ('porch',17.1,18.25,4.5),
])

def build(b,lod,m,pieces):draw(P,b,lod,m,pieces)
