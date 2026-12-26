"""Mill Valley Estates, South Amherst: one of the seven small 1989 blocks (toa-15544).

Everything but the numbers is in cloud_south_apartments_common.py (see it for FOUND, INFERRED and MADE UP).
MEASURED here (this block's scan, v = metres along the long axis, north positive): a three-storey cross-gabled unit south and a
three-storey one north of the entrance unit (ridges 12.07, 10.94 and 11.93 m, wide gables 10.72 and 12.59 m), a one-storey wing north of them,
a one-storey wing and end porches; the chimney on the south wing, 8.35 m to its top.
MADE UP: the wall shade (a calm grey, not measured).
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_south_apartments_common import draw

NAME='cloud_south_apartments_block_15544';IDS=['toa-15544']
P=dict(wall='#c0bfb9',front=-1,chimney=(-0.05,-16.75,8.35),sections=[
    ('porch',-18.26,-17.25,3.7),
    ('low',-17.25,-13.55,6.78),
    ('main',-13.55,-1.85,12.07,dict(cross=(-5.78,10.72),bay=(-4.58,9.67))),
    ('mid',-1.85,1.75,10.94),
    ('main',1.75,13.45,11.93,dict(cross=(7.7,12.59),bay=(4.1,10.24))),
    ('low',13.45,17.2,7.44),
    ('porch',17.2,18.22,4.65),
])

def build(b,lod,m,pieces):draw(P,b,lod,m,pieces)
