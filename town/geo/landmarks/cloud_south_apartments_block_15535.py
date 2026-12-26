"""Mill Valley Estates, South Amherst: one of the five large 1989 blocks (toa-15535).

Everything but the numbers is in cloud_south_apartments_common.py (see it for FOUND, INFERRED and MADE UP).
MEASURED here (this block's scan, v = metres along the long axis, north positive): a two-storey cross-gabled unit south and a
three-storey one north of the entrance unit (ridges 9.11, 10.63 and 11.82 m, wide gables 7.73 and 12.33 m), a low link, a gabled two-storey body and a one-storey wing north of them,
a one-storey wing and end porches; the chimney on the south wing, 8.05 m to its top.
MADE UP: the wall shade (a calm grey, not measured).
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_south_apartments_common import draw

NAME='cloud_south_apartments_block_15535';IDS=['toa-15535']
P=dict(wall='#c2c4c2',front=-1,chimney=(0.65,-22.0,8.05),sections=[
    ('porch',-23.89,-22.56,3.71),
    ('low',-22.56,-18.76,6.59),
    ('main',-18.76,-7.66,9.11,dict(cross=(-11.09,7.73),bay=(-9.89,6.68))),
    ('mid',-7.66,-3.66,10.63),
    ('main',-3.66,7.79,11.82,dict(cross=(2.17,12.33),bay=(-1.43,9.98))),
    ('low',7.79,11.29,7.11),
    ('pav',11.29,19.14,8.65),
    ('low',19.14,23.14,6.58),
    ('porch',23.14,24.71,4.65),
])

def build(b,lod,m,pieces):draw(P,b,lod,m,pieces)
