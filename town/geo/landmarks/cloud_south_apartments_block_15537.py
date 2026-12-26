"""Mill Valley Estates, South Amherst: one of the five large 1989 blocks (toa-15537).

Everything but the numbers is in cloud_south_apartments_common.py (see it for FOUND, INFERRED and MADE UP).
MEASURED here (this block's scan, v = metres along the long axis, north positive): two three-storey cross-gable units (wide gables
12.3 m north and 10.45 m south) either side of the entrance unit (10.7 m), then north of them a low link, a two-storey
gabled body (8.7 m) and a one-storey wing; a one-storey wing and porch at the south end.
MADE UP here: the wall shade (a calm grey, not measured).
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_south_apartments_common import draw

NAME='cloud_south_apartments_block_15537';IDS=['toa-15537']
P=dict(wall='#bfc0bd',front=-1,chimney=(-.2,-21.5,8.0),sections=[
    ('porch',-23.8,-22.65,3.95),
    ('low',-22.65,-18.9,6.65),
    ('main',-18.9,-7.3,11.85,dict(cross=(-11.1,10.45),bay=(-9.55,9.45))),
    ('mid',-7.3,-3.7,10.7),
    ('main',-3.7,7.9,11.85,dict(cross=(2.2,12.35),bay=(-1.4,9.95))),
    ('low',7.9,11.3,7.15),
    ('pav',11.3,19.15,8.7),
    ('low',19.15,23.2,6.6),
    ('porch',23.2,24.8,4.7),
])

def build(b,lod,m,pieces):draw(P,b,lod,m,pieces)
