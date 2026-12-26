"""Condominium group of 1986 in south Amherst (toa-257): three wings in a shallow V, a taller hipped middle, two low side
wings that end in cross gables with two garage doors each, and a short cross gable at the outer side of each turn.
Sources: out/research/toa-257.md. Family builder: cloud_south_condos_common.py.

MEASURED (laser scan, helper condo_fit.py): middle ridge 6.65 m, slope .70, hipped at both ends; side wings ridge 4.85 m,
slope .49, cross gables at their ends 4.8 m; the two cross gables at the turns about 4.8 m; boxed chimneys.
MEASURED (record): the outline. SEEN (2025 aerial): grey shingles, asphalt at both ends, walk on the inner side of the V.
INFERRED: faces with garage doors and entries. INVENTED: see the family file."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_south_condos_common import *

NAME='cloud_south_condos_257';IDS=['toa-257'];A=-24.0;SEAT={'toa-257':-.23}

parts_=[
    part('stubw',44,a=(-13.55,-6.0),wall=(-3.4,4.9),ridge=(.75,4.8),s=.47,walk='L',rake=(.3,0),upper=False,
         meters=[('E0',3.4)],sliders=[('E0',-.3)]),
    part('stubs',-46,a=(4.0,13.6),wall=(-3.15,5.15),ridge=(1.0,4.75),s=.48,walk='L',rake=(0,.3),upper=False,
         sliders=[('E1',-.6)]),
    part('mid',0,a=(-11.0,10.3),wall=(-9.3,1.75),ridge=(-3.7,6.66),s=.70,walk='L',clip=True,upper=False,
         hip={0:(-5.65,.72),1:(5.0,.73)},doors=[('L',-1.9),('L',2.1)],porches=[('L',-1.9,1.9,1.3,2.2),('L',2.1,1.9,1.3,2.2)],
         patios=[('R',-1.6,3.2,2.5),('R',2.4,3.2,2.5)]),
    part('nwend',44,a=(-10.6,-2.0),wall=(11.1,19.45),ridge=(15.25,4.78),s=.44,walk='E1',upper=False,
         garages=[('E1',13.3,2.6),('E1',17.3,2.6)]),
    part('eend',134,a=(-10.4,-1.85),wall=(-19.8,-11.2),ridge=(-15.4,4.8),s=.45,walk='E1',upper=False,
         garages=[('E1',-17.6,2.6),('E1',-13.4,2.6)]),
    part('nw',-46,a=(-15.5,0.0),wall=(-10.55,-2.0),ridge=(-6.45,4.86),s=.49,walk='L',clip=True,upper=False,rake=(0,0),
         doors=[('L',-7.3)],porches=[('L',-7.3,1.7,1.2,2.2)],patios=[('R',-8.0,3.2,2.4)],acs=[('R',-5.6)]),
    part('e',44,a=(2.0,15.5),wall=(-10.38,-1.85),ridge=(-6.1,4.86),s=.48,walk='L',clip=True,upper=False,rake=(0,0),
         doors=[('L',8.2)],porches=[('L',8.2,1.7,1.2,2.2)],patios=[('R',10.0,3.2,2.4)],acs=[('R',7.4)]),
]
HOUSE=dict(parts=parts_,seed=257,wall='#bcbbaa',shutter='#57403a',
           chimneys=[(-5.9,-4.0,7.6),(4.8,-4.0,7.55),(-13.1,3.5,5.6),(11.9,2.8,5.8)],
           skylights=[(1.0,-6.0)],vents=[(-2,-2.0),(3,-5.5),(-12,5.0),(10,2.0),(-8,-6.0)],
           walk=[('nw',-10.0,-3.5,1.9),('mid',-4.0,4.3,1.9),('e',4.5,12.0,1.9)])

def draw(m,b,lod,pieces):condo(m,b,lod,IDS[0],A,SEAT[IDS[0]],HOUSE)
draw.angle=A
build=turned(draw)
