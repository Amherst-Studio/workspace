"""Condominium group of 1986 in south Amherst (toa-224): a main wing with six ridge steps (tall in the middle), a low
north-west wing that ends in a cross gable, and a low gabled stub to the north at the turn. Garage doors at the south-east end
and under the north-west cross gable. Sources: out/research/toa-224.md. Family builder: cloud_south_condos_common.py.

MEASURED (laser scan, helper condo_fit.py and profiles, tree points left out): main wing ridges from the south-east 5.39 /
6.75 / 7.8 / 6.69 / 6.78 m, slopes .69-.70; north-west wing 4.96 m, slope .48; its cross gable about 5.0 m, slope .47; north
stub 5.04 m, slope .52; boxed chimneys.
MEASURED (record): the outline. SEEN (2025 aerial): asphalt at the south-east end and along the south side of the north-west
wing, a walk on the south-west side. INFERRED: faces with garage doors and entries. INVENTED: see the family file."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_south_condos_common import *

NAME='cloud_south_condos_224';IDS=['toa-224'];A=117.0;SEAT={'toa-224':-.39}

parts_=[
    part('nend',-43,a=(.7,9.3),wall=(12.4,21.2),ridge=(16.7,4.96),s=.47,walk='L',upper=False,clip=True,rake=(.3,.3),
         garages=[('E0',14.7,2.6),('E0',18.7,2.6)],blank=('E0',),sliders=[('E1',16.8)],patios=[('E1',16.8,3.0,2.3)]),
    part('stub',-43,a=(2.0,12.6),wall=(-1.8,6.7),ridge=(2.45,5.04),s=.52,walk='L',upper=False,clip=True,rake=(0,.3),
         sliders=[('E1',2.4)],patios=[('E1',2.4,3.0,2.3)],bays=[('R',9.6,2.0)]),
    part('tall',0,a=(-10.5,-2.5),wall=(-7.0,1.7),ridge=(-2.55,7.8),s=.70,walk='L',floor=-.2,rake=(.12,.12),
         doors=[('L',-8.4),('L',-4.6)],porches=[('L',-8.4,1.8,1.3),('L',-4.6,1.8,1.3)],sliders=[('R',-7.6)],
         decks=[('R',-7.6,3.0,2.6)],patios=[('R',-4.2,3.0,2.4)],meters=[('R',-5.9)]),
    part('m1',0,a=(-14.6,-10.5),wall=(-7.4,2.4),ridge=(-1.3,6.75),s=.69,walk='L',rake=(.12,.12),shutter=False,
         doors=[('L',-12.6)],porches=[('L',-12.6,1.8,1.3)],bays=[('R',-12.6,2.0)]),
    part('m3',0,a=(-2.5,.5),wall=(-7.4,3.7),ridge=(-.9,6.69),s=.68,walk='L',rake=(.12,.12),
         doors=[('L',-1.0)],porches=[('L',-1.0,1.7,1.3)],sliders=[('R',-1.0)],patios=[('R',-1.0,2.6,2.4)]),
    part('m4',0,a=(.5,6.0),wall=(-7.4,3.8),ridge=(-1.6,6.78),s=.70,walk='L',upper=False,clip=True,rake=(.12,.3),
         doors=[('L',3.0)],porches=[('L',3.0,1.7,1.2)],acs=[('R',2.0)]),
    part('bs',0,a=(-21.6,-14.6),wall=(-7.0,2.5),ridge=(-2.1,5.39),s=.70,walk='L',floor=-.35,upper=False,rake=(.3,.12),
         garages=[('E0',-4.4,2.6),('E0',-.2,2.6)],blank=('E0',),patios=[('R',-18.0,3.0,2.4)],acs=[('R',-15.6)]),
    part('nw',47,a=(2.0,16.7),wall=(-9.3,-.7),ridge=(-5.0,4.96),s=.48,walk='L',upper=False,clip=True,rake=(0,0),
         doors=[('L',9.0)],porches=[('L',9.0,1.7,1.2)],sliders=[('R',10.0)],patios=[('R',10.0,3.0,2.4)],
         meters=[('R',7.0)]),
]
HOUSE=dict(parts=parts_,seed=224,wall='#bcbbaa',shutter='#5b3b2e',door=('#2f3f57','#e0ddd2','#6e2f2a','#4a4a46'),
           chimneys=[(-11.2,-2.15,9.0),(-6.5,-3.4,9.0),(-2.2,-1.7,9.1),(6.3,-1.5,7.6),(13.5,5.6,6.0)],
           skylights=[(-13.4,.8),(-.2,1.1)],vents=[(-19,-4),(-9,-5),(1.5,-4),(10,10)],
           walk=[('m1',-14.6,-10.5,1.6),('tall',-10.5,-2.5,2.2),('m3',-2.5,.5,1.5),('nw',7.0,11.0,1.2)])

def draw(m,b,lod,pieces):condo(m,b,lod,IDS[0],A,SEAT[IDS[0]],HOUSE)
draw.angle=A
build=turned(draw)
