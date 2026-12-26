"""Mill Valley Estates, South Amherst: one of the five large 1989 blocks (toa-15497).

Everything but the numbers is in cloud_south_apartments_common.py (see it for FOUND, INFERRED and MADE UP).
MEASURED here (this block's scan, v = metres along the long axis, north positive): a two-storey cross-gabled unit south and a
three-storey one north of the entrance unit (ridges 9.29, 10.86 and 12.02 m, wide gables 8.04 and 12.5 m), a low link, a gabled two-storey body and a one-storey wing north of them,
a one-storey wing and end porches; the chimney on the south wing, 8.25 m to its top.
MADE UP: the wall shade (a calm grey, not measured).
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_south_apartments_common import draw

NAME='cloud_south_apartments_block_15497';IDS=['toa-15497']
P=dict(wall='#adb0b1',front=-1,chimney=(0.7,-22.1,8.25),sections=[
    ('porch',-23.8,-22.59,3.95),
    ('low',-22.59,-18.69,6.63),
    ('main',-18.69,-7.69,9.29,dict(cross=(-10.87,8.04),bay=(-9.67,6.99))),
    ('mid',-7.69,-3.59,10.86),
    ('main',-3.59,7.91,12.02,dict(cross=(2.23,12.5),bay=(-1.37,10.15))),
    ('low',7.91,11.31,7.33),
    ('pav',11.31,19.31,8.83),
    ('low',19.31,23.11,6.77),
    ('porch',23.11,24.79,4.9),
])

def build(b,lod,m,pieces):draw(P,b,lod,m,pieces)
