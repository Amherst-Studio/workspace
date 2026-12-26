"""Butternut Farm, South Amherst: the western of the three new buildings.

MEASURED scan/ma-115455_898678.npz, in a frame turned -30 degrees: long two-storey wing 9.14 m (south part) and 9.59 m (north part, with
 two dormers to the east), lower gabled north end 6.65 m, one-storey gabled link 4.75 m, south-eastern wing 9.70 and 9.13 m with one
 dormer to the north; porch roofs about 2.8 to 3.5 m. Ground along the walls within 0.3 m of the floor: default seat.
FOUND, INFERRED, MADE UP: see cloud_south_village_butternut_farm_common.py. Aerial: MassGIS 2025
 https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025/MapServer
The front (porches, dormers) faces east and north, onto the drive; the small back porches face west and south.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mesh import Mesh
from cloud_south_village_butternut_farm_common import *

NAME,IDS='cloud_south_village_butternut_farm_b',['ma-115455_898678']

G,U,T=.9,3.65,6.45

def build(b,lod,m,pieces):
    k=Mesh('t')
    bs=Wing('v',-4.46,9.14,.668,-10.0,1.05,-8.0,3.0,(.3,0))
    bn=Wing('v',-3.61,9.59,.667,-9.4,1.5,1.5,12.0,(0,.3),col=RED2)
    ne=Wing('v',-3.85,6.65,.63,-10.9,1.6,11.8,16.8,(0,.25))
    link=Wing('u',-5.0,4.75,.5,-8.8,-1.2,.6,4.15,(0,0),col=RED2)
    sw=Wing('u',-6.6,9.7,.66,-12.1,-1.2,3.9,9.8,(.25,0),col=RED2)
    se=Wing('u',-7.55,9.13,.66,-13.1,-2.0,9.6,18.9,(0,.3))
    for w in (bs,bn,ne,link,sw,se):w.draw(k,lod)
    for s0,s1 in ((2.0,4.9),(8.5,10.9)):shed_dormer(k,lod,bn,'hi',s0,s1,8.35,.28,('d',))
    shed_dormer(k,lod,sw,'hi',4.3,6.9,8.35,.27,('d',))
    op=lambda w,side,items:openings(k,lod,w,side,items)

    # long wing, east face to the drive
    op(bn,'hi',[(3.3,0,'D'),(6.4,G,'p'),(9.6,0,'D'),(3.4,U,'p'),(6.5,U,'s+a'),(9.7,U,'p')])
    op(bs,'hi',[(-.1,G,'s'),(.4,U,'s')])
    op(bn,'lo',[(2.9,G,'p'),(5.3,0,'D'),(8.6,0,'D'),(10.9,G,'s'),(3.1,U,'p'),(6.0,U,'s'),(8.4,U,'p+a'),(10.9,U,'s')])
    op(bs,'lo',[(-6.0,G,'p'),(-2.8,0,'D'),(.2,G,'p'),(-6.0,U,'p'),(-2.6,U,'s'),(.2,U,'p')])
    op(bs,'e0',[(-7.5,G,'s'),(-2.2,G,'p'),(-7.4,U,'s'),(-2.3,U,'p+a'),(-4.46,6.4,'m')])
    op(bn,'e1',[(-3.6,7.4,'m')])
    op(ne,'e1',[(-7.6,G,'p'),(-1.4,G,'s'),(-3.85,3.7,'s')])
    op(ne,'hi',[(14.5,0,'H')]);op(ne,'lo',[(14.3,.75,'s')])
    porch(k,lod,('u',1.2,1),1.7,11.3,1.4,3.2,2.75,gaps=((2.7,3.9),(9.0,10.2)))

    # south-eastern wing: the north side looks onto the drive
    op(sw,'hi',[(5.6,0,'H'),(8.3,G,'s'),(8.4,U,'s')])
    op(se,'hi',[(11.5,0,'D'),(13.9,G,'p'),(16.8,0,'D'),(11.5,U,'p'),(14.1,U,'s+a'),(16.6,U,'p')])
    op(sw,'lo',[(4.9,0,'D'),(8.2,G,'p'),(5.45,U,'p'),(8.2,U,'s')])
    op(se,'lo',[(11.3,G,'s'),(13.4,0,'D'),(16.6,G,'p'),(11.4,U,'p+a'),(13.9,U,'s'),(16.6,U,'p')])
    op(se,'e1',[(-10.6,G,'p'),(-4.6,G,'s'),(-10.5,U,'s'),(-4.7,U,'p+a'),(-7.55,6.4,'m')])
    op(sw,'e0',[(-9.8,U,'s'),(-3.2,U,'s'),(-6.6,6.9,'m')])
    porch(k,lod,('v',-2.3,1),10.0,18.4,1.2,3.1,2.75,gaps=((10.9,12.1),(16.2,17.4)))

    # small gabled porches at the backs
    gable_porch(k,lod,('v',-11.8,-1),4.9,2.9,3.6,3.75,3.0)
    gable_porch(k,lod,('v',-12.8,-1),13.4,3.2,3.6,3.75,3.0)
    gable_porch(k,lod,('u',-9.7,-1),-2.8,3.8,3.0,3.7,3.0)
    gable_porch(k,lod,('u',-9.1,-1),5.3,3.0,2.8,3.6,3.0)
    gable_porch(k,lod,('u',-9.1,-1),8.6,2.4,2.0,2.75,2.3,posts=False)

    extras(k,lod,bn,'hi',drains=(1.9,11.5),vents=((8.0,2.7),(5.0,5.3)))
    extras(k,lod,bs,'lo',meters=(-4.9,),drains=(-7.5,),vents=((1.7,2.7),(-4.4,5.2)))
    extras(k,lod,se,'hi',drains=(18.35,),vents=((15.4,5.2),))
    extras(k,lod,se,'lo',drains=(18.35,10.0),vents=((15.0,2.6),))
    pipes(k,lod,bs,((-5,-6.2),(-1,-6.8)))
    pipes(k,lod,bn,((5,-6.0),(9,-5.6)))
    pipes(k,lod,se,((12,-9.0),(16,-9.2)))
    finish(m,k,-30)
