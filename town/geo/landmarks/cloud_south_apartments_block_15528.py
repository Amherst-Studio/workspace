"""Mill Valley Estates, South Amherst: one of the seven small 1989 blocks (toa-15528).

Everything but the numbers is in cloud_south_apartments_common.py (see it for FOUND, INFERRED and MADE UP).
MEASURED here (this block's scan, v = metres along the long axis, north positive): a three-storey cross-gabled unit south and a
three-storey one north of the entrance unit (ridges 12.07, 10.93 and 12.1 m, wide gables 10.74 and 12.53 m), a one-storey wing north of them,
a one-storey wing and end porches; the chimney on the south wing, 8.05 m to its top.
MADE UP: the wall shade (a calm grey, not measured).
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_south_apartments_common import draw

NAME='cloud_south_apartments_block_15528';IDS=['toa-15528']
P=dict(wall='#bbbab4',front=-1,chimney=(-0.1,-16.7,8.05),sections=[
    ('porch',-18.26,-17.2,3.96),
    ('low',-17.2,-13.25,6.81),
    ('main',-13.25,-1.7,12.07,dict(cross=(-5.67,10.74),bay=(-4.47,9.69))),
    ('mid',-1.7,1.8,10.93),
    ('main',1.8,13.45,12.1,dict(cross=(7.67,12.53),bay=(4.07,10.18))),
    ('low',13.45,17.2,7.46),
    ('porch',17.2,18.18,4.67),
])

def build(b,lod,m,pieces):draw(P,b,lod,m,pieces)
