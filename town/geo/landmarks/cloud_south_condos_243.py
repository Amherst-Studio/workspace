"""Condominium group of 1986 in south Amherst (toa-243): the low one of the group, with no tall middle. A short main wing,
hipped at both ends, and four low wings that leave it at about 45 degrees, two with a pair of garage doors.
Sources: out/research/toa-243.md. Family builder: cloud_south_condos_common.py.

MEASURED (laser scan, helper condo_fit.py and profiles, tree points over the south-east end left out): main ridge 6.85 m,
slope .68, hips; wing ridges 5.0-5.15 m, slope .50; two boxed chimneys on the main ridge.
MEASURED (record): the outline. SEEN (2025 aerial): driveway and court on the east side, trees over the south-east end.
INFERRED: faces with garage doors and entries. INVENTED: see the family file."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_south_condos_common import *

NAME='cloud_south_condos_243';IDS=['toa-243'];A=92.0;SEAT={'toa-243':-.38}

parts_=[
    part('main',0,a=(-11.1,11.05),wall=(-3.45,7.95),ridge=(2.25,6.85),s=.68,walk='R',upper=False,clip=True,rake=(0,0),
         hip={0:(-5.8,.72),1:(5.8,.72)},doors=[('R',-2.2),('R',2.4)],porches=[('R',-2.2,1.8,1.3),('R',2.4,1.8,1.3)],
         sliders=[('L',2.2)],decks=[('L',2.2,3.2,2.6)],patios=[('L',-2.2,3.0,2.4)],meters=[('L',0.0)]),
    part('ne',-45,a=(1.0,16.7),wall=(1.15,11.2),ridge=(6.15,5.15),s=.50,walk='R',upper=False,clip=True,rake=(0,.3),
         garages=[('R',9.6,2.6),('R',13.7,2.6)],sliders=[('L',13.0)],patios=[('L',13.0,3.0,2.3)],acs=[('L',9.5)]),
    part('nw',45,a=(2.0,12.5),wall=(-6.3,2.15),ridge=(-2.1,5.08),s=.50,walk='L',upper=False,clip=True,rake=(0,.3),
         sliders=[('E1',-2.1)],patios=[('E1',-2.1,3.0,2.3)],bays=[('R',9.0,2.2)],acs=[('R',11.3)]),
    part('sw',-45,a=(-12.7,-2.0),wall=(-5.9,2.7),ridge=(-1.7,5.08),s=.50,walk='R',upper=False,clip=True,rake=(.3,0),
         sliders=[('E0',-1.7)],patios=[('E0',-1.7,3.0,2.3)],bays=[('R',-9.5,2.2)],meters=[('L',-11.0)]),
    part('se',45,a=(-16.5,-3.0),wall=(1.9,11.7),ridge=(6.6,5.06),s=.50,walk='R',upper=False,clip=True,rake=(.3,0),
         garages=[('R',-14.4,2.6),('R',-11.0,2.6)],doors=[('R',-8.35)],porches=[('R',-8.35,1.7,1.2)],
         sliders=[('L',-13.0)],patios=[('L',-13.0,3.0,2.3)]),
]
HOUSE=dict(parts=parts_,seed=243,wall='#bcbbaa',shutter='#4c4f57',door=('#6e2f2a','#33473b','#e0ddd2','#2f3f57'),
           chimneys=[(5.75,2.2,7.75),(-5.75,2.2,7.75)],skylights=[(1.5,4.4),(-3.0,.2)],vents=[(3,3.5),(-1,4)],
           walk=[('main',-5.6,4.4,1.6)])

def draw(m,b,lod,pieces):condo(m,b,lod,IDS[0],A,SEAT[IDS[0]],HOUSE)
draw.angle=A
build=turned(draw)
