"""Mill Valley Estates, South Amherst: one of the seven small 1989 blocks (toa-15579).

Everything but the numbers is in cloud_south_apartments_common.py (see it for FOUND, INFERRED and MADE UP).
MEASURED here (this block's scan, v = metres along the long axis, north positive): a three-storey cross-gabled unit south and a
three-storey one north of the entrance unit (ridges 11.86, 10.73 and 11.67 m, wide gables 10.47 and 12.34 m), a one-storey wing north of them,
a one-storey wing and end porches; the chimney on the south wing, 8.1 m to its top.
MADE UP: the wall shade (a calm grey, not measured).
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_south_apartments_common import draw

NAME='cloud_south_apartments_block_15579';IDS=['toa-15579']
P=dict(wall='#b7b9b9',front=-1,chimney=(-0.05,-16.15,8.1),sections=[
    ('porch',-18.2,-16.68,3.7),
    ('low',-16.68,-13.13,6.62),
    ('main',-13.13,-1.58,11.86,dict(cross=(-5.57,10.47),bay=(-4.37,9.42))),
    ('mid',-1.58,1.92,10.73),
    ('main',1.92,13.62,11.67,dict(cross=(7.56,12.34),bay=(3.96,9.99))),
    ('low',13.62,17.12,7.2),
    ('porch',17.12,18.1,4.47),
])

def build(b,lod,m,pieces):draw(P,b,lod,m,pieces)
