"""Condominium group of 1986 in south Amherst (toa-248): a main wing with five ridge steps (tall in the middle), a low block
with two garage doors at its north end, a south-west wing and a low cross gable on that wing's south-east side.
Sources: out/research/toa-248.md. Family builder: cloud_south_condos_common.py.

MEASURED (laser scan, helper condo_fit.py and profiles, tree points over both ends left out): main wing ridges from the
south 6.72 / 7.23 / 8.59 / 7.35 / 5.93 m, slopes .69-.72; south-west wing 5.1 m, slope .50; cross gable about 4.9 m;
boxed chimneys.
MEASURED (record): the outline. SEEN (2025 aerial): asphalt towards the north end, walk on the west side, trees over both
ends. INFERRED: faces with garage doors and entries. INVENTED: see the family file."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_south_condos_common import *

NAME='cloud_south_condos_248';IDS=['toa-248'];A=116.0;SEAT={'toa-248':-.30}

parts_=[
    part('stub',39,a=(-13.3,-5.0),wall=(-1.2,7.5),ridge=(3.4,4.9),s=.50,walk='L',upper=False,clip=True,rake=(.3,0),
         sliders=[('E0',3.2)],patios=[('E0',3.2,3.0,2.3)]),
    part('tall',0,a=(1.5,10.0),wall=(-6.8,2.5),ridge=(-2.3,8.59),s=.69,walk='L',rake=(.12,.12),
         doors=[('L',3.7),('L',7.9)],porches=[('L',3.7,1.8,1.3),('L',7.9,1.8,1.3)],sliders=[('R',7.0)],
         decks=[('R',7.0,3.2,2.6)],patios=[('R',3.2,3.0,2.4)],meters=[('R',5.0)]),
    part('n1',0,a=(10.0,13.5),wall=(-7.0,4.2),ridge=(-.7,7.35),s=.72,walk='L',rake=(.12,.12),shutter=False,
         doors=[('L',11.7)],porches=[('L',11.7,1.8,1.3)],bays=[('R',11.7,2.0)]),
    part('m3',0,a=(-1.5,1.5),wall=(-6.9,4.5),ridge=(-.2,7.23),s=.69,walk='L',rake=(.12,.12),
         doors=[('L',0.0)],porches=[('L',0.0,1.7,1.2)],sliders=[('R',0.0)],patios=[('R',0.0,2.6,2.4)]),
    part('ms',0,a=(-12.2,-1.5),wall=(-6.7,4.7),ridge=(-.8,6.72),s=.70,walk='L',upper=False,clip=True,rake=(0,.12),
         hip={0:(-7.2,.70)},doors=[('L',-3.6)],porches=[('L',-3.6,1.7,1.2)],bays=[('R',-4.0,2.2)]),
    part('bs',0,a=(13.5,20.5),wall=(-6.7,3.1),ridge=(-1.6,5.93),s=.70,walk='L',upper=False,rake=(.12,.3),
         garages=[('E1',-4.0,2.6),('E1',.4,2.6)],blank=('E1',),patios=[('R',17.0,3.0,2.4)],acs=[('R',15.0)]),
    part('sw',-51,a=(-18.3,-3.0),wall=(-10.5,-1.6),ridge=(-6.0,5.12),s=.50,walk='L',upper=False,clip=True,rake=(.3,0),
         doors=[('L',-9.5)],porches=[('L',-9.5,1.7,1.2)],sliders=[('E0',-6.0)],patios=[('E0',-6.0,3.0,2.3)],
         meters=[('R',-12.0)],acs=[('R',-15.0)]),
]
HOUSE=dict(parts=parts_,seed=248,wall='#bcbbaa',shutter='#57323a',door=('#33473b','#2f3f57','#e0ddd2','#6e2f2a'),
           chimneys=[(10.7,-.8,8.9),(6.3,-1.95,9.8),(2.05,-.9,9.4),(-6.3,-.3,7.7),(-9.7,4.1,6.0)],
           skylights=[(12,1.3),(-.2,1.2)],vents=[(17,-4),(5,-5),(-3,-4),(-13,6)],
           walk=[('ms',-5.0,-1.5,1.5),('m3',-1.5,1.5,1.6),('tall',1.5,10.0,2.3),('n1',10.0,13.5,1.7),('sw',-13.0,-7.0,1.3)])

def draw(m,b,lod,pieces):condo(m,b,lod,IDS[0],A,SEAT[IDS[0]],HOUSE)
draw.angle=A
build=turned(draw)
