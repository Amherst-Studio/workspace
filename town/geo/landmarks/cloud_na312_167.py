"""Sugarloaf Estates pool row.
MEASURED  B24 hip ends, raised center, pool annex at east below brick end.
FOUND  https://www.apartments.com/sugarloaf-estates-sunderland-ma/phep4qv/
shows the pool wall, white corner pipes, tan siding and low hip.
INFERRED  Doors on parking side, east pool access. MADE UP  Window bays and fixtures.
"""
import os,sys
from math import pi
from mesh import Mesh
sys.path.insert(0,os.path.dirname(__file__))
from cloud_na312_152 import span, FRAME, GLASS, SASH, ROOF

NAME='cloud_na312_167'
IDS=['na312-167']


def pool_end(s,lod):
    # East hip falls to the pool apron. West cheek dies into the brick wall.
    a,b,c,d=(38.85,-5.9,3.24),(45.75,-5.9,3.24),(45.75,3.65,3.24),(38.85,3.65,3.24)
    l,r=(38.85,-1.125,4.95),(40.98,-1.125,4.95)
    for face in ([a,b,r,l],[b,c,r],[c,d,l,r]):
        s.poly(face,'roof_asphalt',ROOF)
    for x,y,angle,width in [(38.85,-5.9,0,6.9),(45.75,-5.9,pi/2,9.55),(45.75,3.65,pi,6.9)]:
        w=Mesh()
        w.box(0,width,0,.1,-.45,3.24,'clapboard','#b4a88c',skip='blrud')
        w.box(0,width,-.17,.03,3.05,3.23,'paint',FRAME,skip='blr')
        for u in (.065,width-.065):
            w.box(u-.06,u+.06,-.042,.01,-.23,3.04,'paint',FRAME,skip='b')
        if angle==pi/2:
            w.box(3.94,5.26,-.06,.02,-.06,2.27,'wood',SASH,skip='b')
            w.box(4.09,5.11,-.083,-.06,.67,2.12,'glass',GLASS,skip='b')
            for u in (3.94,5.26):
                w.box(u-.065,u+.065,-.14,-.02,-.08,2.33,'paint',FRAME)
            w.box(3.86,5.34,-.15,0,2.26,2.37,'paint',FRAME)
            w.box(3.68,5.52,-.78,.01,-.32,-.08,'concrete','#98958a')
            if not lod:
                w.tube((5,-.16,.88),(5,-.16,1.21),.028,slot='metal',color=FRAME)
                for u in (1.3,7.72):
                    w.box(u-.52,u+.52,-.075,0,1.62,2.15,'metal',SASH)
                    for j in range(5):
                        w.box(u-.5,u+.5,-.14,-.065,1.65+j*.1,1.69+j*.1,'metal','#8c8980')
        else:
            for u in (1.72,4.85):
                w.box(u-.67,u+.67,-.042,0,1.02,2.32,'glass',GLASS)
                for v in (u-.66,u,u+.66):
                    w.box(v-.037,v+.037,-.098,.015,1,2.33,'paint',FRAME)
                w.box(u-.73,u+.73,-.12,.01,.92,1,'paint',FRAME)
        s.add(w,(x,y,0),angle)


def build(b,lod,m,pieces):
    s=Mesh()
    span(s,lod,-42.15,-25.95,-7.05,3.65,-1.66,9.11,.409,-1,
         [(1.75,1.02),(4.91,1.62),(8.12,0),(11.18,1.62),(14.27,1.02)],
         [(2,1.6),(5.2,1),(8.1,1),(11,1),(14.2,1.6)],.01)
    span(s,lod,-25.95,22.75,-8.75,3.65,-2.53,9.44,.409,0,
         [(2.1,1.05),(5.2,1.72),(8.2,0),(11.1,1.72),(14.25,1.05),
          (18.25,1.05),(21.3,1.72),(24.35,0),(27.4,1.72),(30.45,1.05),
          (34.45,1.05),(37.6,1.72),(40.5,0),(43.5,1.72),(46.6,1.05)],
         [(x,1.65 if j%5 in (1,3) else 1) for j,x in enumerate(
          [2,5.1,8.2,11.25,14.25,18.15,21.23,24.3,27.35,30.42,34.32,37.46,40.55,43.65,46.75])],
         [-.11,-.12,-.15])
    span(s,lod,22.75,38.85,-7.05,3.65,-1.69,9.11,.407,1,
         [(1.8,1.02),(4.85,1.66),(7.93,0),(11,1.66),(14.21,1)],
         [(1.8,1.02),(5,1.7),(8,1),(11.2,1.7),(14.3,1)],-.01)
    pool_end(s,lod)
    m.add(s,(-1.39,1.49,0),-.216592654)
