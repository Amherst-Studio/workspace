"""Condominium group of 1986 in south Amherst (toa-226), the longest: a main wing with five ridge steps (tall in the middle),
a low wing to the north and one to the south-west, each ending in a cross gable, and a cross gable at the outer side of each
turn. Sources: out/research/toa-226.md. Family builder: cloud_south_condos_common.py.

MEASURED (laser scan, helper condo_fit.py, tree points left out): main wing ridges from the south-west 6.45 / 7.15 / 8.52 /
7.15 / 6.47 m, slopes .69-.70, the ridge line moving between them; hipped at both ends; side wings 4.68 m, slope .49; cross
gables at their ends 4.66 and 4.71 m and at the turns 4.74 and 4.67 m; boxed chimneys.
MEASURED (record): the outline. SEEN (2025 aerial): asphalt at the south-west end, walk along the north-west side with
gablets, trees on both sides. INFERRED: faces with garage doors and entries. INVENTED: see the family file."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_south_condos_common import *

NAME='cloud_south_condos_226';IDS=['toa-226'];A=63.0;SEAT={'toa-226':-.07}

parts_=[
    part('wend',45,a=(-15.3,-6.75),wall=(17.2,25.7),ridge=(21.45,4.66),s=.46,walk='R',upper=False,clip=True,
         garages=[('L',-13.0,2.6),('L',-8.9,2.6)],blank=('L',)),
    part('nend',-45,a=(6.2,15.8),wall=(17.2,25.6),ridge=(21.4,4.71),s=.49,walk='R',upper=False,clip=True,
         sliders=[('E1',21.4)],patios=[('E1',21.4,3.0,2.3)],bays=[('L',11.0,2.3)]),
    part('sstub',45,a=(-18.2,-13.0),wall=(2.7,11.1),ridge=(6.9,4.74),s=.44,walk='R',upper=False,clip=True,rake=(.3,0),
         sliders=[('E0',6.9)],patios=[('E0',6.9,3.0,2.3)]),
    part('nstub',-45,a=(10.0,18.1),wall=(2.4,11.0),ridge=(6.8,4.67),s=.49,walk='L',upper=False,clip=True,rake=(0,.3),
         bays=[('E1',6.8,2.2)]),
    part('tall',0,a=(-4.5,4.0),wall=(-8.4,1.1),ridge=(-3.5,8.52),s=.70,walk='L',rake=(.12,.12),
         doors=[('L',-.9),('L',2.5)],porches=[('L',-.9,1.8,1.3),('L',2.5,1.8,1.3)],sliders=[('R',-1.8)],
         decks=[('R',-1.8,3.2,2.6)],patios=[('R',2.0,3.0,2.4)],meters=[('R',.6)]),
    part('m2',0,a=(-7.5,-4.5),wall=(-8.4,3.1),ridge=(-1.55,7.17),s=.69,walk='L',rake=(.12,.12),shutter=False,
         doors=[('L',-6.0)],porches=[('L',-6.0,1.8,1.3)],bays=[('R',-6.0,2.0)]),
    part('m4',0,a=(4.0,7.5),wall=(-8.4,3.2),ridge=(-1.5,7.15),s=.68,walk='L',rake=(.12,.12),
         doors=[('L',5.8)],porches=[('L',5.8,1.8,1.3)],sliders=[('R',5.6)],patios=[('R',5.6,2.8,2.4)]),
    part('m5',0,a=(7.5,17.6),wall=(-8.4,3.0),ridge=(-2.5,6.47),s=.70,walk='L',upper=False,clip=True,rake=(.12,0),
         hip={1:(12.2,.70)},shutter=False,doors=[('L',9.6)],porches=[('L',9.6,1.7,1.2)],patios=[('R',9.6,3.0,2.4)],acs=[('R',8.4)]),
    part('bs',0,a=(-18.3,-7.5),wall=(-8.4,2.8),ridge=(-2.6,6.45),s=.70,walk='L',upper=False,clip=True,rake=(0,.12),
         hip={0:(-12.9,.70)},doors=[('L',-10.0)],porches=[('L',-10.0,1.7,1.2)],patios=[('R',-9.8,3.0,2.4)],acs=[('R',-8.6)]),
    part('sw',-45,a=(-21.6,-6.0),wall=(-14.9,-6.6),ridge=(-10.7,4.64),s=.49,walk='L',upper=False,clip=True,rake=(0,0),
         doors=[('L',-13.5)],porches=[('L',-13.5,1.7,1.2)],patios=[('R',-16.0,3.0,2.4)],meters=[('R',-10.0)],acs=[('R',-13.0)]),
    part('north',45,a=(6.0,22.0),wall=(-14.8,-6.2),ridge=(-10.45,4.69),s=.50,walk='L',upper=False,clip=True,rake=(0,0),
         doors=[('L',10.5),('L',14.6)],porches=[('L',10.5,1.7,1.2),('L',14.6,1.7,1.2)],patios=[('R',15.0,3.0,2.4)],acs=[('R',19.0)]),
]
HOUSE=dict(parts=parts_,seed=226,wall='#bcbbaa',shutter='#2f3a44',door=('#33473b','#6e2f2a','#2f3f57','#4a4a46','#e0ddd2'),
           chimneys=[(-4.5,-1.7,9.2),(.4,-3.0,9.5),(4.5,-1.7,9.45),(12.8,-2.1,7.45),(-13.1,-2.3,7.4)],
           skylights=[(-6.6,1.0),(5.6,.9)],vents=[(-19.7,-10),(19.8,4.6),(-9,-5),(2,-6),(9,-4)],
           walk=[('m2',-7.5,-4.5,1.6),('tall',-4.5,4.0,2.4),('m4',4.0,8.0,1.6),('sw',-21.0,-10.0,1.3),('north',8.0,16.6,1.3)])

def draw(m,b,lod,pieces):condo(m,b,lod,IDS[0],A,SEAT[IDS[0]],HOUSE)
draw.angle=A
build=turned(draw)
