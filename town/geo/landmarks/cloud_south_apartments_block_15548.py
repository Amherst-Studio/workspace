"""Mill Valley Estates, South Amherst: one of the five large 1989 blocks (toa-15548).

Everything but the numbers is in cloud_south_apartments_common.py (see it for FOUND, INFERRED and MADE UP).
MEASURED here (this block's scan, v = metres along the long axis, north positive): a two-storey cross-gabled unit south and a
three-storey one north of the entrance unit (ridges 9.11, 10.62 and 11.52 m, wide gables 7.69 and 12.25 m), a low link, a gabled two-storey body and a one-storey wing north of them,
a one-storey wing and end porches; the chimney on the south wing, 8.05 m to its top.
MADE UP: the wall shade (a calm grey, not measured).
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_south_apartments_common import draw

NAME='cloud_south_apartments_block_15548';IDS=['toa-15548']
P=dict(wall='#b2b3b0',front=-1,chimney=(-0.2,-21.9,8.05),sections=[
    ('porch',-23.79,-22.28,3.7),
    ('low',-22.28,-18.78,6.56),
    ('main',-18.78,-7.58,9.11,dict(cross=(-11.1,7.69),bay=(-9.9,6.64))),
    ('mid',-7.58,-3.68,10.62),
    ('main',-3.68,7.97,11.52,dict(cross=(2.01,12.25),bay=(-1.59,9.9))),
    ('low',7.97,11.27,7.13),
    ('pav',11.27,19.12,8.65),
    ('low',19.12,23.22,6.59),
    ('porch',23.22,24.86,4.67),
])

def build(b,lod,m,pieces):draw(P,b,lod,m,pieces)
