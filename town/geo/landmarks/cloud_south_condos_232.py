"""Condominium group of 1986 in south Amherst (toa-232): a main wing running north with five ridge steps (tall in the
middle), a low block with two garage doors at its south end, a north-east wing that ends in a cross gable and a low gabled
stub to the north-west. Sources: out/research/toa-232.md. Family builder: cloud_south_condos_common.py.

MEASURED (laser scan, helper condo_fit.py and profiles, tree points at the north-east end left out): main wing ridges from
the south 5.64 / 7.36 / 8.65 / 7.31 / 7.45 m, slopes .70; north-east wing 5.65 m, slope .48; its cross gable 5.6 m;
north-west stub 5.65 m, slope .48; boxed chimneys.
MEASURED (record): the outline. SEEN (2025 aerial): asphalt at the south end, walk along the east side and along the
north-east wing. INFERRED: faces with garage doors and entries. INVENTED: see the family file."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_south_condos_common import *

NAME='cloud_south_condos_232';IDS=['toa-232'];A=97.0;SEAT={'toa-232':-.54}

parts_=[
    part('nend',38,a=(.7,9.5),wall=(-21.2,-12.8),ridge=(-17.0,5.6),s=.47,walk='R',upper=False,clip=True,rake=(.3,.3),
         sliders=[('E1',-17.0)],patios=[('E1',-17.0,3.0,2.3)],bays=[('L',5.0,2.2)]),
    part('bump',38,a=(11.0,13.9),wall=(-6.5,-.4),ridge=(-3.4,3.95),s=.30,walk='R',upper=False,clip=True,rake=(0,.3),
         sliders=[('E1',-3.4)],patios=[('E1',-3.4,3.0,2.2)]),
    part('stub',38,a=(2.0,12.3),wall=(-6.6,2.0),ridge=(-2.35,5.65),s=.48,walk='R',upper=False,clip=True,rake=(0,.3)),
    part('tall',0,a=(-11.0,-1.8),wall=(-1.6,7.9),ridge=(3.3,8.65),s=.70,walk='R',rake=(.12,.12),
         doors=[('R',-8.6),('R',-4.4)],porches=[('R',-8.6,1.8,1.3),('R',-4.4,1.8,1.3)],sliders=[('L',-9.0)],
         decks=[('L',-9.0,3.2,2.6)],patios=[('L',-4.6,3.0,2.4)],meters=[('L',-6.8)]),
    part('m1',0,a=(-14.0,-11.0),wall=(-2.8,7.7),ridge=(2.15,7.36),s=.71,walk='R',rake=(.12,.12),shutter=False,
         doors=[('R',-12.5)],porches=[('R',-12.5,1.8,1.3)],bays=[('L',-12.5,2.0)]),
    part('m3',0,a=(-1.8,.5),wall=(-2.6,7.2),ridge=(1.0,7.31),s=.71,walk='R',rake=(.12,.12),
         doors=[('R',-.6)],porches=[('R',-.6,1.7,1.2)],sliders=[('L',-.6)]),
    part('m4',0,a=(.5,10.0),wall=(-3.8,7.0),ridge=(1.5,7.45),s=.70,walk='R',upper=False,clip=True,rake=(.12,0),
         hip={1:(6.0,.70)},doors=[('R',3.0)],porches=[('R',3.0,1.7,1.2)],acs=[('R',1.5)]),
    part('bs',0,a=(-22.6,-14.0),wall=(-.7,8.6),ridge=(4.0,5.64),s=.70,walk='R',upper=False,rake=(.3,.12),
         garages=[('R',-20.4,2.6),('R',-16.6,2.6)],blank=('R',),patios=[('L',-18.0,3.0,2.4)],acs=[('L',-15.6)]),
    part('ne',-52,a=(3.0,17.0),wall=(.82,9.38),ridge=(5.3,5.65),s=.48,walk='R',upper=False,clip=True,rake=(0,0),
         doors=[('R',11.0)],porches=[('R',11.0,1.7,1.2)],sliders=[('L',10.0)],patios=[('L',10.0,3.0,2.4)],
         meters=[('L',7.0)]),
]
HOUSE=dict(parts=parts_,seed=232,wall='#bcbbaa',shutter='#35463f',door=('#6e2f2a','#4a4a46','#2f3f57','#e0ddd2'),
           chimneys=[(-11.1,2.7,9.55),(-6.6,3.4,9.75),(-2.2,1.5,9.5),(5.8,1.35,8.2),(12.2,-6.3,6.4)],
           skylights=[(-13,.4),(-.2,-.2)],vents=[(-19,5.5),(-9,6),(2,4)],
           walk=[('m1',-14.0,-11.0,1.6),('tall',-11.0,-1.8,2.2),('m3',-1.8,.5,1.6),('ne',9.0,16.0,1.3)])

def draw(m,b,lod,pieces):condo(m,b,lod,IDS[0],A,SEAT[IDS[0]],HOUSE)
draw.angle=A
build=turned(draw)
