"""Condominium group of 1986 in south Amherst (toa-234): a low west end with two garage doors, taller homes that step up and
down at the party walls, a hipped turn, a short cross gable to the north-east and a wing to the south-east that ends in a
cross gable with two garage doors. Sources: out/research/toa-234.md. Family builder: cloud_south_condos_common.py.

MEASURED (laser scan, helper condo_fit.py): west end ridge 5.8 m, slope .69; then ridges 7.4 m (south eave 4.4), 8.7 m
(two storeys, eaves 5.45), 7.4 m, 6.1 m, each with its own ridge line; the last one falls away to the east; south-east wing
ridge 4.3 m, slope .49, with a cross gable at its end (4.25 m) and one at the turn (4.3 m); two small front gablets 5.3 m;
roofs of entry porches 2.9 m; boxed chimneys. MEASURED (record): the outline. SEEN (2025 aerial): grey shingles, garages at
asphalt, walk along the south side. INFERRED: which faces have garage doors and entries. INVENTED: see the family file."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_south_condos_common import *

NAME='cloud_south_condos_234';IDS=['toa-234'];A=0.0;SEAT={'toa-234':-.85}

parts_=[
    part('gabw',90,a=(-4.65,-2.3),wall=(12.05,14.5),ridge=(13.45,5.35),s=.4,floor=.2,rake=(.3,0),over=.22,walk='R'),
    part('gabe',90,a=(-4.65,-2.3),wall=(-.4,1.9),ridge=(.75,5.3),s=.4,floor=.2,rake=(.3,0),over=.22),
    part('tall',0,a=(-11.6,-2.8),wall=(-2.2,7.0),ridge=(2.5,8.71),s=.68,floor=.2,rake=(.14,.14),
         doors=[('R',-10.6),('R',-3.9)],porches=[('R',-10.6,1.8,1.35,2.35),('R',-3.9,1.8,1.35,2.35)],
         patios=[('L',-8.6,3.4,2.4)],acs=[('L',-5.0)]),
    part('mid',0,a=(-14.6,-11.6),wall=(-3.5,7.2),ridge=(.55,7.37),s=.69,floor=.2,rake=(.14,.02),patios=[('L',-13.0,2.6,2.2)]),
    part('east',0,a=(-2.8,.45),wall=(-3.5,7.2),ridge=(.8,7.4),s=.69,floor=.2,rake=(.02,.14),sliders=[('L',-1.2)]),
    part('stub',45,a=(3.0,12.25),wall=(-6.7,1.9),ridge=(-2.4,4.29),s=.49,floor=-.3,sliders=[('E1',-2.4)],upper=False),
    part('turn',0,a=(.45,10.7),wall=(-3.75,7.2),ridge=(1.8,6.11),s=.70,floor=-.1,rake=(.14,.25),hip={1:(5.3,.70)},
         doors=[('R',2.6)],porches=[('R',2.6,1.7,1.1,2.02)],patios=[('L',2.6,3.0,2.3)],upper=False,clip=True),
    part('se',-45,a=(1.5,12.5),wall=(.68,9.45),ridge=(5.1,4.30),s=.49,floor=-.35,doors=[('R',8.3),('R',11.7)],
         porches=[('R',8.3,1.6,1.1,1.9)],patios=[('L',10.4,3.2,2.4)],acs=[('L',7.4)],upper=False,clip=True),
    part('end',45,a=(.75,9.45),wall=(-21.5,-12.3),ridge=(-16.85,4.24),s=.45,floor=-.35,walk='L',
         garages=[('R',2.9,2.6),('R',7.0,2.6)],upper=False),
    part('west',0,a=(-21.8,-14.6),wall=(-1.8,7.45),ridge=(2.7,5.82),s=.69,floor=.3,rake=(.3,.02),
         garages=[('R',-19.7,2.6),('R',-16.6,2.6)],meters=[('E0',5.6)],upper=False),
]
HOUSE=dict(parts=parts_,seed=234,wall='#bcbbaa',shutter='#4a5550',
           chimneys=[(-11.25,2.0,9.65),(-7.5,2.55,9.95),(-2.95,1.55,9.45),(4.9,1.9,6.95),(12.4,-5.0,5.4)],
           skylights=[(-1.2,4.7),(-18.6,5.3)],vents=[(-13,3.4),(-6,5.0),(1.0,4.6),(-20.5,4.4),(8.5,-1.5),(15.5,-9.0),(2.5,7.6)],
           walk=[('tall',-14.8,0.0,3.7),('turn',-.6,5.6,2.6),('se',5.6,16.0,1.6)])

def draw(m,b,lod,pieces):condo(m,b,lod,IDS[0],A,SEAT[IDS[0]],HOUSE)
draw.angle=A
build=turned(draw)
