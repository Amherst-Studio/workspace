"""Condominium group of 1986 in south Amherst (toa-269): a main wing with five ridge steps (tall in the middle), a low block
with two garage doors at its north-west end, a low east wing that ends in a cross gable with two more, and a low cross gable
on that wing's south side. Sources: out/research/toa-269.md. Family builder: cloud_south_condos_common.py.

MEASURED (laser scan, helper condo_fit.py and profiles, tree points left out): main wing ridges from the south-east 6.53 /
7.6 / 8.95 / 7.5 / 6.34 m, slopes .67-.71; east wing 4.66 m, slope .48; its end gable 4.66 m and south gable 4.85 m;
boxed chimneys.
MEASURED (record): the outline. SEEN (2025 aerial): asphalt at the north-west and east ends, walk along the north-east side.
INFERRED: faces with garage doors and entries. INVENTED: see the family file."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_south_condos_common import *

NAME='cloud_south_condos_269';IDS=['toa-269'];A=120.0;SEAT={'toa-269':-.39}

parts_=[
    part('nend',-43,a=(-11.0,-2.3),wall=(-18.9,-10.4),ridge=(-14.4,4.66),s=.45,walk='L',upper=False,clip=True,rake=(.3,.3),
         garages=[('R',-8.8,2.6),('R',-4.6,2.6)],blank=('R',)),
    part('sstub',-43,a=(-12.8,-6.0),wall=(-8.0,.4),ridge=(-3.8,4.85),s=.45,walk='L',upper=False,clip=True,rake=(.3,0),
         sliders=[('E0',-3.8)],patios=[('E0',-3.8,3.0,2.3)]),
    part('tall',0,a=(2.0,10.5),wall=(-2.5,6.7),ridge=(2.0,8.95),s=.68,walk='R',rake=(.12,.12),
         doors=[('R',4.2),('R',8.4)],porches=[('R',4.2,1.8,1.3),('R',8.4,1.8,1.3)],sliders=[('L',8.3)],
         decks=[('L',8.3,3.2,2.6)],patios=[('L',4.2,3.0,2.4)],meters=[('L',6.2)]),
    part('n1',0,a=(10.5,14.0),wall=(-4.8,5.4),ridge=(.5,7.5),s=.68,walk='R',rake=(.12,.12),shutter=False,
         doors=[('R',12.2)],porches=[('R',12.2,1.8,1.3)],bays=[('L',12.2,2.0)]),
    part('m3',0,a=(-1.2,2.0),wall=(-4.8,6.7),ridge=(0.0,7.6),s=.68,walk='R',rake=(.12,.12),
         doors=[('R',.3)],porches=[('R',.3,1.7,1.2)],sliders=[('L',.4)],patios=[('L',.4,2.6,2.4)]),
    part('ms',0,a=(-12.4,-1.2),wall=(-4.8,6.7),ridge=(1.0,6.53),s=.71,walk='R',upper=False,clip=True,rake=(0,.12),
         hip={0:(-7.0,.70)},doors=[('R',-4.0)],porches=[('R',-4.0,1.7,1.2)],bays=[('L',-3.8,2.2)]),
    part('bs',0,a=(14.0,21.1),wall=(-3.9,5.4),ridge=(.7,6.34),s=.70,walk='R',upper=False,rake=(.12,.3),
         garages=[('E1',-1.5,2.6),('E1',2.9,2.6)],blank=('E1',),patios=[('L',17.5,3.0,2.4)],acs=[('L',15.5)]),
    part('se',47,a=(-14.6,-2.0),wall=(1.2,9.6),ridge=(5.3,4.64),s=.48,walk='R',upper=False,clip=True,rake=(0,0),
         doors=[('R',-9.5)],porches=[('R',-9.5,1.7,1.2)],meters=[('L',-10.0)],acs=[('L',-11.5)]),
]
HOUSE=dict(parts=parts_,seed=269,wall='#bcbbaa',shutter='#2e4137',door=('#4a4a46','#6e2f2a','#2f3f57','#e0ddd2'),
           chimneys=[(10.8,1.1,9.85),(5.7,1.9,9.95),(1.65,.85,9.85),(-6.7,1.0,7.4)],
           skylights=[(12.2,2.4),(.3,2.2)],vents=[(18,-1),(7,4),(-4,3),(-10,9)],
           walk=[('ms',-6.0,-1.2,1.5),('m3',-1.2,2.0,1.6),('tall',2.0,10.5,2.3),('n1',10.5,14.0,1.7),('se',-12.0,-7.0,1.3)])

def draw(m,b,lod,pieces):condo(m,b,lod,IDS[0],A,SEAT[IDS[0]],HOUSE)
draw.angle=A
build=turned(draw)
