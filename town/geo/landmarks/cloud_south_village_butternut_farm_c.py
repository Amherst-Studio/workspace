"""Butternut Farm, South Amherst: the middle one of the three new buildings, on a slope.

MEASURED scan/ma-115501_898688.npz, in a frame turned -13 degrees: north wing 11.9 and 12.4 m with a flat-roofed dormer to the east,
 gabled link 7.35 m, south wing 11.85 m (ridge north-south) with a 9.8 m part to the west carrying two dormers, lower west end 6.65 m,
 a deck at 3.0 m along the west side and porch roofs at about 5.6 m on the east, where the ground stands 2.9 m higher than on the west.
 So the west side shows three storeys and the east side two.
 SEAT -1.15: the game ground here lies 1.15 m under the scan's (west walls: scan 0.0, game -1.15; east walls: scan 2.9, game 1.7);
 with it the model keeps the scan's heights and both sides meet their ground.
FOUND, INFERRED, MADE UP: see cloud_south_village_butternut_farm_common.py. Aerial: MassGIS 2025
 https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025/MapServer
The front is on both long sides: the upper entries face east (the farmhouse's parking), the deck and ground-floor doors face west and
north-west onto the drive and the playground.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mesh import Mesh
from cloud_south_village_butternut_farm_common import *

NAME,IDS='cloud_south_village_butternut_farm_c',['ma-115501_898688']
SEAT={'ma-115501_898688':-1.15}

G,E,U,A=.9,3.0,3.75,6.3                                 # sill: lower floor, floor of the east side and deck, middle row, top row

def build(b,lod,m,pieces):
    k=Mesh('t')
    n1=Wing('v',7.67,11.88,.661,2.1,13.1,7.8,17.7,(0,.3))
    n2=Wing('v',7.06,12.42,.669,1.3,12.3,2.3,8.0,(.3,0),col=RED2)
    link=Wing('v',5.5,7.35,.45,1.8,9.2,-1.4,2.7,(0,0),col=RED2)
    se=Wing('v',4.0,11.85,.655,-1.3,9.6,-11.3,-1.0,(.3,.3))
    sm=Wing('u',-6.0,9.8,.66,-11.2,-1.0,-10.7,-1.0,(.2,0),col=RED2)
    we=Wing('u',-6.8,6.65,.655,-13.0,-.9,-15.8,-10.7,(.25,0))
    for w in (n1,n2,link,se,sm,we):w.draw(k,lod)
    shed_dormer(k,lod,n2,'hi',2.9,7.6,10.95,.3,('d','d'))
    for s0,s1 in ((-10.5,-7.4),(-4.1,-1.3)):shed_dormer(k,lod,sm,'hi',s0,s1,8.4,.26,('d',))
    op=lambda w,side,items:openings(k,lod,w,side,items)

    # west side of the north wing: lower floor under the deck, doors on the deck, windows above
    op(n1,'lo',[(9.6,G,'p'),(12.0,0,'D'),(15.0,G,'p'),(9.6,E,'H'),(11.8,3.95,'s'),(14.2,E,'H'),(16.2,3.95,'s'),(9.8,A,'s'),(12.2,A,'s'),(15.2,A,'s+a')])
    op(n2,'lo',[(5.2,G,'p'),(5.0,E,'H'),(3.3,3.95,'s'),(5.2,A,'s')])
    op(n1,'e1',[(5.0,G,'s'),(5.0,U,'s'),(10.2,U,'p'),(5.0,A,'s'),(10.2,A,'s'),(7.67,9.6,'m')])
    x0,x1,y0,y1=-.6,2.4,-.8,16.8
    for u0,u1,v0,v1 in ((x0,x1,y0,y1),):
        k.box(u0,u1,v0,v1,2.84,3.0,'wood',DECK)
        k.box(u0-.05,u0+.05,v0+.02,v1-.02,2.6,2.95,'paint',TRM)
    posts=[y0+.15+(y1-y0-.3)*j/6 for j in range(7)]
    for y in posts:
        k.box(x0+.02,x0+.18,y-.08,y+.08,-.5,2.84,'paint','#9a8b72')
        if lod==0:k.box(x0,x1,y-.05,y+.05,2.62,2.83,'wood','#8c7e68')
    deckface=('u',x0,1)
    if lod==0:
        rail(k,deckface,y0+1.35,y1-.05,.07,3.0)
        rail(k,('v',y1,-1),x0+.1,x1-.02,.07,3.0)
        rail(k,('v',y0,1),x0+1.35,x1-.02,.07,3.0)
    stair(k,lod,('v',y0,1),x0,x0-4.6,.02,1.3,3.0,.02)

    # east side of the north wing and the dormer: two storeys above the higher ground
    op(n1,'hi',[(9.6,E,'D'),(12.4,U,'p'),(15.6,E,'D'),(9.7,A,'p'),(12.6,A,'s+a'),(15.6,A,'p')])
    op(n2,'hi',[(5.2,E,'D'),(5.2,A,'p+a')])
    op(n2,'e0',[(10.6,U,'s'),(10.6,A,'s'),(7.06,9.0,'m')])
    porch(k,lod,('u',12.8,1),8.1,17.3,1.6,6.0,5.55,floor=3.05,gaps=((9.0,10.2),(15.0,16.2)))
    porch(k,lod,('u',12.0,1),2.6,8.1,1.6,6.0,5.55,floor=3.05,railing=False)

    # south wing: east face on the higher ground
    op(se,'hi',[(-9.3,U,'p'),(-6.4,E,'D'),(-3.4,U,'p'),(-9.3,A,'p'),(-6.3,A,'s'),(-3.4,A,'p+a')])
    porch(k,lod,('u',9.3,1),-10.6,-1.5,1.2,6.0,5.5,floor=3.05,gaps=((-7.0,-5.8),),railing=False)
    op(se,'e0',[(.4,G,'s'),(2.0,U,'p'),(6.6,U,'s'),(2.0,A,'p'),(6.6,A,'p'),(4.0,9.3,'m')])
    op(se,'e1',[(.45,0,'DD'),(.45,3.65,'p'),(.45,A,'p'),(4.0,9.3,'m')])
    op(sm,'hi',[(-8.8,0,'D'),(-6.0,G,'p'),(-2.8,G,'p'),(-8.8,U,'p'),(-6.0,U,'s'),(-2.7,U,'p+a')])
    op(sm,'lo',[(-9.0,G,'p'),(-5.4,0,'D'),(-2.6,G,'p'),(-9.0,U,'p'),(-5.6,U,'s'),(-2.7,U,'p')])
    op(sm,'e0',[(-6.0,7.4,'m')])

    # low west end
    op(we,'e0',[(-9.6,G,'p'),(-4.4,G,'p'),(-6.8,3.5,'m')])
    op(we,'hi',[(-14.0,0,'D'),(-12.0,G,'s')])
    op(we,'lo',[(-14.0,0,'D'),(-11.9,G,'s')])
    gable_porch(k,lod,('v',-12.7,-1),-13.4,3.4,2.2,3.6,2.95)
    gable_porch(k,lod,('v',-10.9,-1),-5.4,3.4,3.5,3.75,3.0)

    extras(k,lod,n1,'lo',drains=(17.25,),vents=((13.1,8.0),))
    extras(k,lod,n1,'hi',drains=(17.25,8.3),vents=((11.0,8.0),(14.1,8.0)))
    extras(k,lod,sm,'lo',drains=(-10.3,),vents=((-7.2,2.7),(-4.0,5.3)))
    extras(k,lod,we,'lo',meters=(-13.2,),drains=(-15.35,))
    pipes(k,lod,n1,((10,10.4),(14,10.2),(12,5.0)))
    pipes(k,lod,se,((-7,6.0),(-4,5.8)))
    pipes(k,lod,sm,((-7,-7.6),))
    finish(m,k,-13)
