"""Mill Valley Estates, South Amherst: one of the seven small 1989 blocks (toa-15546).

Everything but the numbers is in cloud_south_apartments_common.py (see it for FOUND, INFERRED and MADE UP).
MEASURED here (this block's scan, v = metres along the long axis, north positive): a three-storey cross-gabled unit south and a
three-storey one north of the entrance unit (ridges 12.08, 10.9 and 12.11 m, wide gables 10.67 and 12.54 m), a one-storey wing north of them,
a one-storey wing and end porches; the chimney on the south wing, 8.3 m to its top.
MADE UP: the wall shade (a calm grey, not measured).
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_south_apartments_common import draw

NAME='cloud_south_apartments_block_15546';IDS=['toa-15546']
P=dict(wall='#b1b4b4',front=-1,chimney=(0.3,-16.7,8.3),sections=[
    ('porch',-18.57,-17.35,4.03),
    ('low',-17.35,-13.55,6.83),
    ('main',-13.55,-2.15,12.08,dict(cross=(-5.94,10.67),bay=(-4.74,9.62))),
    ('mid',-2.15,1.45,10.9),
    ('main',1.45,13.1,12.11,dict(cross=(7.21,12.54),bay=(3.61,10.19))),
    ('low',13.1,16.85,7.41),
    ('porch',16.85,19.78,4.65),
])

def build(b,lod,m,pieces):draw(P,b,lod,m,pieces)
