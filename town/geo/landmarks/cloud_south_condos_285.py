"""Condominium group of 1986 in south Amherst (toa-285): a main wing with ridge steps (garage home, a tall middle), a
turn to a south-east wing that ends in a cross gable with two garage doors, and a stub to the north-east at the turn.
Sources: out/research/toa-285.md. Family builder: cloud_south_condos_common.py.

MEASURED (laser scan, helper condo_fit.py): from the west, ridges 6.35 / 7.6 / 9.07 / 7.65 / 6.45 m, slopes .66-.70, with
the ridge line moving between them; two-storey south walls under 7.6-9.07; south-east wing and stub 4.65 m, slope .49;
cross gable at the south-east end 4.65 m; five boxed chimneys; a low roof (about 3.5 m) on the north of the tall middle.
MEASURED (record): the outline. SEEN (2025 aerial): roof windows on the two narrow blocks, two gablets on the south,
asphalt at the west and south-east ends, walk along the south, a wooden deck on the north.
INFERRED: faces with garage doors and entries; the low north roof is a covered porch. INVENTED: see the family file."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_south_condos_common import *

NAME='cloud_south_condos_285';IDS=['toa-285'];A=-8.0;SEAT={'toa-285':-.51}

parts_=[
    part('eend',49,a=(.7,9.6),wall=(-21.2,-13.0),ridge=(-17.1,4.66),s=.55,walk='E0',upper=False,clip=True,
         garages=[('E0',-19.2,2.6),('E0',-15.2,2.6)]),
    part('ne',49,a=(3.0,12.7),wall=(-6.74,1.45),ridge=(-2.5,4.66),s=.49,walk='R',upper=False,clip=True,rake=(0,.3),
         bays=[('E1',-2.6,2.2)]),
    part('tall',0,a=(-12.0,-3.0),wall=(-2.3,6.85),ridge=(2.55,9.07),s=.70,walk='R',rake=(.12,.12),
         doors=[('R',-9.8),('R',-5.4)],porches=[('R',-9.8,1.8,1.3),('R',-5.4,1.8,1.3),('L',-8.0,3.4,2.0,2.95)],
         sliders=[('L',-8.0)],decks=[('L',-11.3,2.8,3.4)],meters=[('L',-4.0)]),
    part('b3',0,a=(-3.0,.5),wall=(-3.8,7.25),ridge=(.9,7.65),s=.66,walk='R',rake=(.12,.12),shutter=False,
         doors=[('R',-.6)],porches=[('R',-.6,1.7,1.2)],patios=[('L',-1.2,2.8,2.6)]),
    part('b2',0,a=(-15.1,-12.0),wall=(-4.9,7.2),ridge=(.2,7.6),s=.67,walk='R',rake=(.12,.12),
         doors=[('R',-13.0)],porches=[('R',-13.0,1.7,1.2)],sliders=[('L',-13.6)]),
    part('b4',0,a=(0.5,11.96),wall=(-2.9,7.2),ridge=(2.25,6.45),s=.70,walk='R',upper=False,clip=True,rake=(.12,0),
         hip={1:(6.2,.70)},doors=[('R',2.6)],porches=[('R',2.6,1.8,1.2)],bays=[('L',2.6,2.0)]),
    part('se',-42,a=(3.0,17.4),wall=(1.0,9.6),ridge=(5.3,4.64),s=.49,walk='R',upper=False,clip=True,rake=(0,0),
         doors=[('R',10.2)],porches=[('R',10.2,1.7,1.1)],patios=[('L',10.0,3.0,2.4)],acs=[('L',13.6)]),
    part('west',0,a=(-22.0,-15.1),wall=(-4.55,4.75),ridge=(.1,6.36),s=.70,walk='R',upper=False,shutter=False,
         garages=[('E0',-2.2,2.6),('E0',2.3,2.6)],meters=[('R',-20.5)],acs=[('L',-19.0)]),
]
HOUSE=dict(parts=parts_,seed=285,wall='#bcbbaa',shutter='#3f4a5a',door=('#2f3f57','#6e2f2a','#4a4a46','#33473b'),
           chimneys=[(-12.0,1.4,9.95),(-7.6,2.8,10.1),(-3.0,1.6,10.0),(5.5,2.5,7.3),(12.65,-3.8,5.4)],
           skylights=[(-13.6,5.4),(-13.6,2.2),(-1.2,4.6),(-1.2,2.4)],vents=[(-18,1.5),(-5,4.5),(3.5,4.0),(9,-2),(10,4)],
           walk=[('west',-22.0,-15.1,1.1),('b2',-15.1,-12.0,1.0),('tall',-12.0,-3.0,2.8),('b3',-3.0,.5,1.4),('se',6.5,12.0,1.1)])

def draw(m,b,lod,pieces):condo(m,b,lod,IDS[0],A,SEAT[IDS[0]],HOUSE)
draw.angle=A
build=turned(draw)
