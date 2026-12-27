"""Amherst Colonial with a diagonal driveway wing. Exterior only.

MEASURED: steep main gable, polygonal north bay, dormer and asymmetric
diagonal roof in lidar. FOUND: northwest drive, rear dormers and gray
shingles in the MassGIS and Esri imagery. INFERRED: garage doors, bay glazing
and threshold positions. MADE UP: all other façade materials and openings.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
from old_campus_common import Mesh,W,bx,face,q,turned,wall

ID='toa-15396'
IDS=[ID]
NAME='cloud_survey_17_toa_15396'
SEAT={ID:0.0}
ASPHALT='#6a706d'
SIDING='#b7b8a9'
TRIM='#dedacf'
BASE='#8a8c7e'


def w(x,z,width=1.08,height=1.32,bars=(1,1)):
    return W(x,width,z,z+height,depth=.16,frame=TRIM,bars=bars,head=False)


def d(x,z,width=1.11):
    return W(x,width,z,z+2.10,door=True,depth=.195,frame=TRIM,leaf='#555d51',head=False)


def skins(f,length,cuts,opening,lod,base):
    eave=min(h for _,h in cuts)-.115
    ops=[o for o in opening if o['z0']>base+.015 and o['z1']<eave-.055]
    wall(f,length,base,eave,SIDING,ops,lod,'clapboard')
    for (x,h),(y,k) in zip(cuts,cuts[1:]):
        if k>eave+.117:
            f.poly([(x,0,eave),(y,0,eave),(y,0,k-.115)],'clapboard',SIDING)
        if h>eave+.117:
            f.poly([(x,0,eave),(y,0,k-.115),(x,0,h-.115)],'clapboard',SIDING)
        f.poly([(x,0,h-.115),(y,0,k-.115),(y,0,k),(x,0,h)],'paint',TRIM)
    if not lod:
        for o in ops:
            if o.get('door'):
                x,y,z=o['x0'],o['x1'],o['z0']
                bx(f,x-.16,y+.16,.012,.53,-.10,z,BASE,'concrete')
                bx(f,y+.17,y+.28,.017,.147,z+1.64,z+1.94,'#585e55','metal')


def ridge(mesh,bounds,axis,profile,openings,lod,base=-.78):
    x0,y0,x1,y1=bounds
    limits=(y0,y1) if axis==0 else (x0,x1)
    for (u,z),(v,h) in zip(profile,profile[1:]):
        l,r=limits
        if axis==0:
            p=[(u,l,z),(v,l,h),(v,r,h),(u,r,z)]
        else:
            p=[(r,u,z),(r,v,h),(l,v,h),(l,u,z)]
        mesh.poly(p,'roof_asphalt',ASPHALT)
    ring=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    for i,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])):
        if a[axis]==b[axis]:
            h=profile[0][1] if a[axis]==profile[0][0] else profile[-1][1]
            cuts=[(0,h),(math.dist(a,b),h)]
        else:
            cuts=sorted((abs(x-a[axis]),z) for x,z in profile)
        face(mesh,a,b,lambda f,L:skins(f,L,cuts,openings.get(i,()),lod,base))


def bay(mesh,lod):
    points=[(-15.17,.63),(-14.02,.54),(-10.09,.51),(-9.15,2.36),
            (-10.14,4.72),(-13.52,4.65),(-15.09,3.53)]
    center=(-12.21,2.34,9.32)
    for i,(a,b) in enumerate(zip(points,points[1:]+points[:1])):
        mesh.poly([(*a,6.34),(*b,6.34),center],'roof_asphalt',ASPHALT)
        if i<2:
            openings=()
        else:
            middle=math.dist(a,b)/2
            width=1.32 if math.dist(a,b)>2.6 else .83
            openings=(w(middle,.97,width),w(middle,3.67,width))
        face(mesh,a,b,lambda f,L:skins(f,L,[(0,6.34),(L,6.34)],openings,lod,-.78))


def draw(mesh,b,lod,pieces):
    ridge(mesh,(-13.83,-7.58,3.76,2.92),1,
          ((-7.58,6.06),(-2.47,10.96),(2.92,5.80)),
          {0:(w(2.1,1.09),w(5.9,1.05),w(9.41,1.10,1.51),w(13.32,1.1),w(15.84,3.38),
              w(2.1,3.41),w(5.9,3.41),w(9.41,3.41),w(13.32,3.49)),
           1:(w(7.31,3.4),),
           2:(w(3.20,1.03),w(15.02,1.01),d(8.84,.24,1.50),
              w(3.20,3.65),w(6.83,3.63),w(10.85,3.62),w(15.02,3.63)),
           3:(w(2.09,1.02,1.5),w(5.8,1.24),w(2.09,3.59))},lod)
    bay(mesh,lod)

    # South slope dormers, placed on the three recognizable aerial projections.
    for x,z in ((-10.76,9.55),(-6.15,9.64),(-2.15,9.52)):
        roof=( (x-.74,z-.55),(x,z),(x+.74,z-.55) )
        ridge(mesh,(x-.74,-6.70,x+.74,-3.27),0,roof,
              {0:(w(.74,z-1.52,.69,.72,(1,1)),)},lod,base=6.52)
    ridge(mesh,(-4.43,.08,-1.15,2.66),0,
          ((-4.43,6.55),(-2.80,8.86),(-1.15,6.55)),
          {},lod,base=5.58)
    ridge(mesh,(.78,-8.01,3.79,-4.50),0,
          ((.78,6.55),(2.05,8.85),(3.79,7.02)),
          {0:(w(1.39,3.60,1.17),)},lod)

    # Diagonal garage measured in an independent frame. The northwest
    # roof plane is steeper than the long rear plane.
    wing=Mesh()
    ridge(wing,(-6.03,-4.27,6.53,3.38),1,
          ((-4.27,5.52),(-1.04,6.86),(3.38,2.96)),
          {0:(w(2.03,1.0,1.55),w(7.12,1.0,1.62),d(11.0,.25)),
           1:(w(2.55,1.09,1.5),w(5.65,1.07)),
           3:(w(1.79,1.08),)},lod)
    ridge(wing,(-.76,.25,2.03,2.64),0,
          ((-.76,4.56),(.61,6.65),(2.03,4.70)),
          {2:(w(1.39,3.56,.72,.69),)},lod,base=3.15)

    def garage(f,L):
        for x in (2.68,8.72):
            bx(f,x-1.46,x+1.46,.01,.061,.14,2.52,TRIM,'paint')
            q(f,x-1.36,x+1.36,.16,2.46,.071,'#a3a79d','paint')
            if not lod:
                for z in (.63,1.08,1.53,1.98):
                    q(f,x-1.34,x+1.34,z,z+.023,.083,'#777d73','paint')
    face(wing,(6.53,3.38),(-6.03,3.38),garage)
    mesh.add(wing,at=(6.804,6.722,0),yaw=math.radians(45.38))

    ridge(mesh,(3.64,-6.78,11.45,-1.35),1,
          ((-6.78,3.55),(-4.22,4.48),(-1.35,3.52)),
          {0:(w(1.74,1.04,1.42),w(6.11,1.1,1.33)),
           1:(w(1.78,1.03,1.37),d(3.92,.29)),
           2:(w(2.95,1.08,1.55),)},lod)
    ridge(mesh,(4.76,-9.42,9.24,-6.62),0,
          ((4.76,3.54),(7.04,4.21),(9.24,3.45)),
          {0:(w(2.19,1.04,1.85),),1:(w(1.31,.99,1.16),),3:(w(1.34,1.06,1.15),)},lod)
    if not lod:
        mesh.box(11.40,11.61,-4.92,-4.47,.92,1.47,'metal','#777e74','l')
        mesh.tube((11.55,-4.72,.18),(11.55,-4.72,.95),.028,.028,6,'metal','#777e74')


draw.angle=-3.48
build=turned(draw)
