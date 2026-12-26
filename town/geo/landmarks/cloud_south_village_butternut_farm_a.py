"""Butternut Farm, South Amherst: the eastern of the three new buildings.

MEASURED scan/ma-115561_898662.npz, in a frame turned 2.9 degrees: north wing 9.15 and 9.71 m at its two ridges (slope 0.66), lower
 one-storey gabled link 4.75 m, south wing 9.7 and 9.16 m with two wall dormers to the north, lower west end 6.67 m, porch roofs
 about 2.9 to 3.3 m. Ground along the walls within 0.3 m of the floor: default seat.
FOUND, INFERRED, MADE UP: see cloud_south_village_butternut_farm_common.py. Aerial: MassGIS 2025
 https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025/MapServer
The front (porches, dormers) faces west and north, onto the drive; the back gable porches face the wood to the south.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mesh import Mesh
from cloud_south_village_butternut_farm_common import *

NAME,IDS='cloud_south_village_butternut_farm_a',['ma-115561_898662']

G,U,T=.9,3.65,6.45                                     # sill heights: ground floor, upper floor, attic

def build(b,lod,m,pieces):
    k=Mesh('t')
    n1=Wing('v',6.85,9.15,.665,1.3,12.4,7.9,17.7,(0,.3))
    n2=Wing('v',5.9,9.71,.67,.5,11.4,2.45,8.1,(.65,0),col=RED2)
    link=Wing('v',4.4,4.75,.5,.3,8.4,-.8,3.3,(0,0),col=RED2)
    se=Wing('u',-6.1,9.15,.66,-11.35,-.75,-2.6,8.45,(0,.25))
    sm=Wing('u',-5.35,9.71,.655,-10.85,.3,-12.45,-2.5,(.25,.25),col=RED2)
    we=Wing('u',-5.7,6.67,.64,-11.5,-.2,-17.4,-12.2,(.25,0))
    for w in (n1,n2,link,se,sm,we):w.draw(k,lod)
    for s0,s1 in ((-11.6,-8.9),(-5.4,-2.6)):shed_dormer(k,lod,sm,'hi',s0,s1,8.3,.33,('d',))
    shed_dormer(k,lod,n2,'lo',3.3,5.8,8.3,.28,('d',))
    op=lambda w,side,items:openings(k,lod,w,side,items)

    # north wing: porch to the drive, stoops at the back
    op(n1,'lo',[(10.0,0,'D'),(12.6,G,'p'),(15.3,0,'D'),(10.0,U,'p'),(12.7,U,'s+a'),(15.4,U,'p')])
    op(n1,'hi',[(10.0,G,'p'),(12.5,0,'D'),(15.8,G,'s'),(10.0,U,'p'),(13.0,U,'s'),(15.8,U,'p+a')])
    op(n1,'e1',[(4.0,G,'s'),(9.6,G,'p'),(4.0,U,'s'),(9.6,U,'p'),(6.85,T,'m')])
    op(n2,'lo',[(4.6,G,'p'),(6.9,G,'s'),(6.9,U,'s')])
    op(n2,'hi',[(5.5,G,'p'),(5.5,U,'p')])
    op(n2,'e0',[(9.8,G,'s'),(9.8,U,'s'),(1.9,U,'s'),(5.9,6.7,'m')])
    op(link,'lo',[(1.6,0,'H')]);op(link,'hi',[(1.5,G,'p')])
    porch(k,lod,('u',1.6,-1),8.4,17.3,1.5,3.3,2.92,gaps=((9.4,10.6),(14.7,15.9)))
    porch(k,lod,('u',12.1,1),8.6,14.6,2.6,3.45,2.9,gaps=((11.9,13.1),),slot='roof_asphalt')
    porch(k,lod,('u',11.1,1),2.4,8.6,2.9,2.55,2.05,slot='roof_asphalt')

    # south wing
    op(sm,'hi',[(-10.3,0,'D'),(-7.2,G,'p'),(-4.0,0,'D'),(-10.2,U,'p'),(-7.2,U,'s'),(-4.0,U,'p')])
    op(sm,'lo',[(-10.6,G,'p'),(-7.3,0,'D'),(-4.6,G,'s'),(-10.6,U,'p+a'),(-7.3,U,'s'),(-4.4,U,'p')])
    op(se,'lo',[(-.4,G,'p'),(2.7,0,'D'),(5.9,G,'p'),(-.4,U,'p'),(2.8,U,'s'),(5.9,U,'p')])
    op(se,'hi',[(-1.4,G,'s'),(1.1,3.9,'m'),(7.4,3.9,'m')])
    op(se,'e1',[(-8.7,G,'s'),(-3.6,G,'p'),(-8.6,U,'s'),(-3.6,U,'s+a'),(-6.1,6.4,'m')])
    op(sm,'e0',[(-5.35,7.2,'m')])
    op(we,'e0',[(-8.2,G,'p'),(-3.0,G,'s'),(-5.7,3.5,'m')])
    op(we,'hi',[(-15.0,0,'D'),(-13.0,G,'s')])
    op(we,'lo',[(-16.0,0,'D'),(-13.7,G,'p')])
    porch(k,lod,('v',0,1),-13.9,-3.0,1.85,3.3,2.78,gaps=((-10.9,-9.7),(-4.6,-3.4),(-13.9,-13.2)))
    for x,n,w in ((-15.8,-11.2,3.2),(-7.3,-10.55,3.6),(2.8,-11.05,3.8)):gable_porch(k,lod,('v',n,-1),x,w,3.75,3.75,3.0)

    extras(k,lod,n1,'lo',drains=(17.25,),vents=((11.3,2.55),))
    extras(k,lod,n1,'hi',drains=(8.3,17.2),vents=((11.3,5.0),(14.4,2.6)))
    extras(k,lod,se,'lo',drains=(8.05,-2.3),vents=((1.2,2.7),(4.4,5.3)))
    extras(k,lod,sm,'lo',drains=(-11.95,),vents=((-8.9,2.7),(-5.9,5.3)))
    extras(k,lod,we,'lo',meters=(-12.95,),drains=(-16.95,))
    pipes(k,lod,n1,((11,8.6),(14.5,8.4),(12,5.0)))
    pipes(k,lod,se,((1.5,-7.8),(5.5,-7.6)))
    pipes(k,lod,sm,((-7,-7.4),(-10,-7.0)))
    finish(m,k,2.9)
