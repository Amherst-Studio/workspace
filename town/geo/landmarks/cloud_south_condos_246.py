"""Condominium group of 1986 in south Amherst (toa-246): a middle wing with five ridge steps (tall in the middle), a low
wing to the west and one to the south-east, each ending in a cross gable with garage doors, and a short cross gable at the
outer side of each turn. Sources: out/research/toa-246.md. Family builder: cloud_south_condos_common.py.

MEASURED (laser scan, helper condo_fit.py): middle wing ridges from the west 6.9 / 7.2 / 8.61 / 7.3 / 6.34 m, slopes
.65-.71, the ridge line moving between them, hipped at both ends; side wings 5.07 and 4.5 m, slope .46-.50; cross gables at
their ends 5.1 and 4.5 m; the two at the turns 5.1 and 4.5 m; five boxed chimneys.
MEASURED (record): the outline. SEEN (2025 aerial): asphalt at both ends, walk along the south-west, gablets on that side.
INFERRED: faces with garage doors and entries. INVENTED: see the family file."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_south_condos_common import *

NAME='cloud_south_condos_246';IDS=['toa-246'];A=-33.0;SEAT={'toa-246':-.33}

parts_=[
    part('wend',-46,a=(-15.55,-6.9),wall=(-23.05,-15.0),ridge=(-18.75,5.1),s=.45,walk='R',upper=False,clip=True,
         garages=[('R',-13.3,2.6),('R',-9.3,2.6)]),
    part('send',44,a=(6.5,15.6),wall=(-22.75,-15.0),ridge=(-18.7,4.49),s=(.58,.36),walk='R',upper=False,clip=True,
         garages=[('R',9.2,2.6),('R',13.2,2.6)],acs=[('E1',-16.3)]),
    part('nstub',-46,a=(-17.5,-9.0),wall=(-12.2,-3.75),ridge=(-8.0,5.1),s=.49,walk='R',upper=False,clip=True,rake=(.3,0),
         bays=[('E0',-8.0,2.3)]),
    part('estub',44,a=(9.0,17.35),wall=(-11.9,-3.4),ridge=(-7.45,4.49),s=.48,walk='R',upper=False,clip=True,rake=(0,.3),
         sliders=[('E1',-6.0)],patios=[('E1',-6.0,3.0,2.4)]),
    part('tall',0,a=(-5.0,4.0),wall=(-2.4,7.1),ridge=(2.6,8.61),s=.70,walk='R',rake=(.12,.12),
         doors=[('R',-3.2),('R',.3)],porches=[('R',-3.2,1.8,1.3),('R',.3,1.8,1.3)],sliders=[('L',-2.0)],
         patios=[('L',-2.0,3.2,2.6)],meters=[('L',2.5)]),
    part('b2',0,a=(-8.0,-5.0),wall=(-4.1,7.1),ridge=(.8,7.21),s=.65,walk='R',rake=(.12,.12),shutter=False,
         doors=[('R',-7.4)],porches=[('R',-7.4,1.8,1.3)],bays=[('L',-6.5,2.0)]),
    part('b3',0,a=(4.0,7.0),wall=(-3.5,7.1),ridge=(.65,7.3),s=.69,walk='R',rake=(.12,.12),
         doors=[('R',5.9)],porches=[('R',5.9,1.8,1.2)],sliders=[('L',5.6)],patios=[('L',5.6,2.8,2.4)]),
    part('w1',0,a=(-15.0,-8.0),wall=(-3.75,7.1),ridge=(1.8,6.92),s=.70,walk='R',upper=False,clip=True,rake=(0,.12),
         hip={0:(-13.45,.70)},doors=[('R',-10.6)],patios=[('L',-10.6,3.0,2.5)]),
    part('b4',0,a=(7.0,15.0),wall=(-4.05,7.1),ridge=(1.45,6.34),s=.71,walk='R',upper=False,clip=True,rake=(.12,0),
         hip={1:(12.5,.70)},shutter=False,doors=[('R',9.6)],porches=[('R',9.6,1.7,1.2)],bays=[('L',9.6,2.2)]),
    part('west',44,a=(-18.8,-6.0),wall=(6.2,14.6),ridge=(10.35,5.06),s=(.44,.49),walk='R',upper=False,clip=True,rake=(0,0),
         doors=[('R',-12.6)],patios=[('L',-13.2,3.0,2.4)],meters=[('R',-10.0)]),
    part('se',-46,a=(8.0,18.7),wall=(5.65,14.0),ridge=(9.8,4.45),s=.49,walk='R',upper=False,clip=True,rake=(0,0),
         doors=[('R',17.0)],patios=[('L',13.0,3.0,2.4)],acs=[('L',17.0)]),
]
HOUSE=dict(parts=parts_,seed=246,wall='#bcbbaa',shutter='#38483c',door=('#33473b','#6e2f2a','#e0ddd2','#2f3f57'),
           chimneys=[(-13.5,1.9,7.75),(-5.2,1.4,9.65),(-.5,2.6,9.95),(4.3,1.1,9.55),(12.5,1.6,7.15)],
           skylights=[(-10.6,3.2),(5.6,5.0),(5.9,2.3)],vents=[(-7,4.5),(-2,5.0),(10,3.5),(-19,11),(14,-8)],
           walk=[('west',-18.0,-8.0,1.2),('b2',-12.6,-5.4,1.2),('tall',-5.4,.9,2.4),('b3',.9,7.5,1.6),('se',13.0,19.0,1.3)])

def draw(m,b,lod,pieces):condo(m,b,lod,IDS[0],A,SEAT[IDS[0]],HOUSE)
draw.angle=A
build=turned(draw)
