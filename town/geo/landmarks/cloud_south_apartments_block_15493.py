"""Mill Valley Estates, South Amherst: one of the five large 1989 blocks (toa-15493).

Everything but the numbers is in cloud_south_apartments_common.py (see it for FOUND, INFERRED and MADE UP).
MEASURED here (this block's scan, v = metres along the long axis, north positive): a three-storey cross-gabled unit south and a
three-storey one north of the entrance unit (ridges 11.78, 10.65 and 11.79 m, wide gables 10.42 and 12.28 m), a low link, a gabled two-storey body and a one-storey wing north of them,
a one-storey wing and end porches; the chimney on the south wing, 8.05 m to its top.
MADE UP: the wall shade (a calm grey, not measured).
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_south_apartments_common import draw

NAME='cloud_south_apartments_block_15493';IDS=['toa-15493']
P=dict(wall='#c4c3bd',front=-1,chimney=(0.7,-21.9,8.05),sections=[
    ('porch',-23.79,-22.68,3.78),
    ('low',-22.68,-18.73,6.54),
    ('main',-18.73,-7.08,11.78,dict(cross=(-11.1,10.42),bay=(-9.9,9.37))),
    ('mid',-7.08,-3.68,10.65),
    ('main',-3.68,7.92,11.79,dict(cross=(2.19,12.28),bay=(-1.41,9.93))),
    ('low',7.92,11.42,7.14),
    ('pav',11.42,19.27,8.65),
    ('low',19.27,23.22,6.58),
    ('porch',23.22,24.8,4.67),
])

def build(b,lod,m,pieces):draw(P,b,lod,m,pieces)
