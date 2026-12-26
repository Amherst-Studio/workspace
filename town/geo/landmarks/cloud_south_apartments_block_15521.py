"""Mill Valley Estates, South Amherst: one of the seven small 1989 blocks (toa-15521).

Everything but the numbers is in cloud_south_apartments_common.py (see it for FOUND, INFERRED and MADE UP).
MEASURED here (this block's scan, v = metres along the long axis, north positive): a three-storey cross-gabled unit south and a
three-storey one north of the entrance unit (ridges 11.84, 10.73 and 11.81 m, wide gables 10.37 and 12.3 m), a one-storey wing north of them,
a one-storey wing and end porches; the chimney on the south wing, 8.05 m to its top.
MADE UP: the wall shade (a calm grey, not measured).
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_south_apartments_common import draw

NAME='cloud_south_apartments_block_15521';IDS=['toa-15521']
P=dict(wall='#c5c6c3',front=-1,chimney=(0.2,-16.55,8.05),sections=[
    ('porch',-18.22,-17.2,3.74),
    ('low',-17.2,-13.2,6.57),
    ('main',-13.2,-1.6,11.84,dict(cross=(-5.57,10.37),bay=(-4.37,9.32))),
    ('mid',-1.6,1.8,10.73),
    ('main',1.8,13.4,11.81,dict(cross=(7.74,12.3),bay=(4.14,9.95))),
    ('low',13.4,17.35,7.15),
    ('porch',17.35,18.36,4.39),
])

def build(b,lod,m,pieces):draw(P,b,lod,m,pieces)
