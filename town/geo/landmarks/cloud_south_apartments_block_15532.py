"""Mill Valley Estates, South Amherst: one of the seven small 1989 blocks (toa-15532).

Everything but the numbers is in cloud_south_apartments_common.py (see it for FOUND, INFERRED and MADE UP).
MEASURED here (this block's scan, v = metres along the long axis, north positive): a three-storey cross-gabled unit south and a
three-storey one north of the entrance unit (ridges 12.08, 10.92 and 12.11 m, wide gables 10.6 and 12.59 m), a one-storey wing north of them,
a one-storey wing and end porches; the chimney on the south wing, 8.05 m to its top.
MADE UP: the wall shade (a calm grey, not measured).
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_south_apartments_common import draw

NAME='cloud_south_apartments_block_15532';IDS=['toa-15532']
P=dict(wall='#aeb0ad',front=-1,chimney=(0.1,-16.7,8.05),sections=[
    ('porch',-18.24,-17.21,3.7),
    ('low',-17.21,-13.36,6.81),
    ('main',-13.36,-1.81,12.08,dict(cross=(-5.83,10.6),bay=(-4.63,9.55))),
    ('mid',-1.81,1.89,10.92),
    ('main',1.89,13.39,12.11,dict(cross=(7.51,12.59),bay=(3.91,10.24))),
    ('low',13.39,17.19,7.45),
    ('porch',17.19,18.2,4.62),
])

def build(b,lod,m,pieces):draw(P,b,lod,m,pieces)
