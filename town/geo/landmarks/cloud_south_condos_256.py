"""Condominium group of 1986 in south Amherst (toa-256): a main wing with four ridge steps (tall in the middle), a low
north wing that ends in a cross gable with two garage doors, and a short cross gable at the outer side of the turn.
Sources: out/research/toa-256.md. Family builder: cloud_south_condos_common.py.

MEASURED (laser scan, helper condo_fit.py): main wing ridges from the south 6.7 / 7.75 / 9.13 / 7.8 / 6.6 m, slopes
.68-.71, the ridge line moving between them; hipped at the north end; north wing 4.8 m, slope .42-.50; cross gables 4.75 m;
boxed chimneys. MEASURED (record): the outline. SEEN (2025 aerial): asphalt at the north end, walk on the west side,
two wooden decks on the east. INFERRED: faces with garage doors and entries. INVENTED: see the family file."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_south_condos_common import *

NAME='cloud_south_condos_256';IDS=['toa-256'];A=73.0;SEAT={'toa-256':-.47}

parts_=[
    part('nend',-45,a=(-.85,11.4),wall=(8.75,17.35),ridge=(13.05,4.75),s=(.44,.46),walk='E0',upper=False,clip=True,
         garages=[('L',2.2,2.6),('L',6.4,2.6)],blank=('L',),acs=[('E1',12.0)],meters=[('E1',15.0)]),
    part('stub',-45,a=(2.0,11.4),wall=(-2.0,6.45),ridge=(2.25,4.76),s=.49,walk='L',upper=False,clip=True,rake=(0,.3),
         bays=[('E1',2.25,2.3)]),
    part('tall',0,a=(-12.5,-4.0),wall=(-6.75,2.6),ridge=(-2.0,9.13),s=.70,walk='L',rake=(.12,.12),
         doors=[('L',-9.8),('L',-5.7)],porches=[('L',-9.8,1.8,1.3),('L',-5.7,1.8,1.3)],sliders=[('R',-10.8)],
         decks=[('R',-10.8,3.2,2.6)],patios=[('R',-6.0,3.0,2.4)],meters=[('R',-8.4)]),
    part('b2',0,a=(-15.5,-12.5),wall=(-6.75,4.7),ridge=(-.1,7.74),s=.67,walk='L',rake=(.12,.12),shutter=False,
         doors=[('L',-14.0)],porches=[('L',-14.0,1.8,1.3)],bays=[('R',-14.0,2.0)]),
    part('b3',0,a=(-4.0,-.5),wall=(-6.75,3.4),ridge=(-.1,7.79),s=.70,walk='L',rake=(.12,.12),
         doors=[('L',-1.6)],porches=[('L',-1.6,1.7,1.2)],sliders=[('R',-2.3)],decks=[('R',-2.3,3.0,2.6)]),
    part('b4',0,a=(-.5,9.0),wall=(-6.75,4.45),ridge=(-1.2,6.6),s=.71,walk='L',upper=False,clip=True,rake=(.12,0),
         hip={1:(4.9,.70)},doors=[('L',2.0)],porches=[('L',2.0,1.8,1.2)],patios=[('R',1.8,3.0,2.4)],acs=[('R',4.0)]),
    part('north',45,a=(2.0,12.0),wall=(-8.3,.85),ridge=(-4.0,4.79),s=(.50,.42),walk='L',upper=False,clip=True,rake=(0,0),
         doors=[('L',7.0)],porches=[('L',7.0,1.7,1.2)],patios=[('R',6.0,3.0,2.4)]),
    part('south',0,a=(-20.15,-15.5),wall=(-6.75,3.1),ridge=(-1.7,6.69),s=.70,walk='L',upper=False,shutter=False,
         doors=[('L',-17.8)],patios=[('R',-17.8,2.8,2.4)]),
]
HOUSE=dict(parts=parts_,seed=256,wall='#bcbbaa',shutter='#5a3a34',door=('#4a4a46','#2f3f57','#6e2f2a','#33473b'),
           chimneys=[(-12.9,-.65,10.0),(-8.3,-1.9,10.3),(-3.7,-.75,10.0),(5.0,-.8,7.5),(8.5,3.2,5.55)],
           skylights=[(-13.8,1.6),(-2.2,1.2)],vents=[(-18,-3),(-10,-4),(-6,0),(1,1.5),(6,4)],
           walk=[('tall',-13.0,-4.0,3.0),('b3',-4.0,-.5,2.4),('north',4.5,15.0,1.2)])

def draw(m,b,lod,pieces):condo(m,b,lod,IDS[0],A,SEAT[IDS[0]],HOUSE)
draw.angle=A
build=turned(draw)
