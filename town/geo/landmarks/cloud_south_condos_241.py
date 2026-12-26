"""Condominium group of 1986 in south Amherst (toa-241): a main wing with four ridge steps (tall in the middle), a low
south-west wing that ends in a cross gable with two garage doors, and a low cross gable at the outer side of the turn.
Sources: out/research/toa-241.md. Family builder: cloud_south_condos_common.py.

MEASURED (laser scan, helper condo_fit.py, tree points left out): main wing ridges from the south 6.35 / 7.75 / 9.24 / 7.8 /
6.74 m, slopes .68-.71, the ridge line moving between them; hipped at the south end; south-west wing 4.7 m, slope .49;
cross gable at its end 4.74 m; low cross gable at the turn 4.6 m, slope .40; boxed chimneys.
MEASURED (record): the outline. SEEN (2025 aerial): asphalt at the west end, walk and court on the north-west side, two decks
on the south-east; trees close to the west side. INFERRED: faces with garage doors and entries. INVENTED: see the family file."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_south_condos_common import *

NAME='cloud_south_condos_241';IDS=['toa-241'];A=65.0;SEAT={'toa-241':-.51}

parts_=[
    part('west',44,a=(-11.7,.75),wall=(8.65,17.3),ridge=(13.0,4.74),s=(.49,.45),walk='R',upper=False,clip=True,
         garages=[('L',-7.9,2.6),('L',-3.5,2.6)],blank=('L',)),
    part('stub',44,a=(-11.4,-5.2),wall=(-2.3,6.2),ridge=(1.95,4.62),s=.40,walk='L',upper=False,clip=True,rake=(.3,0),
         sliders=[('E0',2.0)],patios=[('E0',2.0,3.0,2.3)]),
    part('tall',0,a=(4.0,12.5),wall=(-6.7,2.4),ridge=(-2.2,9.24),s=.70,walk='L',rake=(.12,.12),
         doors=[('L',6.5),('L',10.3)],porches=[('L',6.5,1.8,1.3),('L',10.3,1.8,1.3)],sliders=[('R',5.6)],
         decks=[('R',5.6,3.2,2.6)],patios=[('R',10.0,3.0,2.4)],meters=[('R',8.0)]),
    part('b2',0,a=(.5,4.0),wall=(-6.7,3.0),ridge=(-.2,7.75),s=.68,walk='L',rake=(.12,.12),shutter=False,
         doors=[('L',2.0)],porches=[('L',2.0,1.8,1.3)],bays=[('R',2.2,2.0)]),
    part('b3',0,a=(12.5,16.0),wall=(-6.7,3.6),ridge=(-.3,7.8),s=.68,walk='L',rake=(.12,.12),
         doors=[('L',14.4)],porches=[('L',14.4,1.9,1.5)],sliders=[('R',13.0)],decks=[('R',13.0,3.0,2.6)]),
    part('b4',0,a=(16.0,20.1),wall=(-6.7,3.0),ridge=(-1.8,6.74),s=.69,walk='L',upper=False,shutter=False,
         sliders=[('E1',-3.4)],patios=[('E1',-3.4,3.0,2.4)],acs=[('R',18.6)]),
    part('b1',0,a=(-10.0,.5),wall=(-6.7,4.0),ridge=(-1.3,6.45),s=.70,walk='L',upper=False,clip=True,rake=(0,.12),
         hip={0:(-4.9,.70)},doors=[('L',-2.2)],porches=[('L',-2.2,1.7,1.2)],patios=[('R',-1.8,3.0,2.4)]),
    part('sw',-46,a=(-12.6,-2.5),wall=(-8.3,.1),ridge=(-4.1,4.72),s=.49,walk='L',upper=False,clip=True,rake=(0,0),
         doors=[('L',-5.0)],porches=[('L',-5.0,1.7,1.2)],patios=[('R',-8.0,3.0,2.4)],acs=[('R',-5.0)],meters=[('R',-10.0)]),
]
HOUSE=dict(parts=parts_,seed=241,wall='#bcbbaa',shutter='#4d4038',door=('#6e2f2a','#e0ddd2','#2f3f57','#33473b'),
           chimneys=[(12.9,-.45,10.05),(8.3,-1.75,10.3),(3.8,-.55,10.1),(-4.45,-1.1,7.3),(-8.0,3.2,5.5)],
           skylights=[(13.6,.8),(2.2,1.0)],vents=[(15.4,-5.1),(2.6,-5.3),(-2,-3),(9,0),(18,-1)],
           walk=[('sw',-9.0,-3.0,1.4),('b2',.5,4.0,2.0),('tall',4.0,12.5,2.3),('b3',12.5,17.0,1.6)])

def draw(m,b,lod,pieces):condo(m,b,lod,IDS[0],A,SEAT[IDS[0]],HOUSE)
draw.angle=A
build=turned(draw)
