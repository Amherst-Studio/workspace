"""River Drive area Cape, Hadley.

MEASURED: plan axis, long main ridge, low perimeter and garage planes,
dormer spacing and roof heights from the footprint and scan.
FOUND: 2023 and 2025 MassGIS aerials show three north dormers, a terrace
on the opposite side and an attached east wing reached by the drive.
INFERRED: the north side is the street approach. Ground floor openings
and exact cladding are unverified.
MADE UP: sash, door treatment, trim and terrace access details.
"""
from math import radians
from pathlib import Path
import sys

from mesh import Mesh

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, q, wall

NAME = 'cloud_survey_45_ma_112234_906512'
IDS = ['ma-112234_906512']
WALL = '#c8c7bb'
TRIM = '#e1ded2'
GLASS = '#344145'
ROOF = '#67665f'
SUN_ROOF = '#75736a'


def panel(mesh, points, color=ROOF):
    mesh.poly(points, 'roof_asphalt', color)


def gable(mesh, points):
    mesh.poly(list(dict.fromkeys(points)), 'clapboard', WALL)


def facade(mesh, start, end, top, lod, windows=(), doors=(), garage=False, base=-.56):
    def draw(part, length):
        openings = [
            W(length*f, w, z, z+1.28, bars=(0,1), head=None, frame=TRIM,
              glass=GLASS, depth=.14)
            for f,w,z in windows
        ]
        openings.extend(W(length*f, w, z, z+2.10, door=True, depth=.16,
                          leaf='#526054', frame=TRIM, head=None, sill=False)
                        for f,w,z in doors)
        if garage:
            openings.extend(W(length*f, 2.59, -.22, 2.12, bars=(0,0),
                              head=None, depth=.16, sill=False, frame=TRIM,
                              glass='#9e9c8f') for f in (.27,.73))
        wall(part,length,base,top,WALL,openings,lod,'clapboard')
        if lod:
            return
        if garage:
            for f in (.27,.73):
                x=length*f
                q(part,x-1.20,x+1.20,-.20,2.03,-.12,'#b9b7a9','wood')
                for z in (.25,.72,1.19,1.66):
                    q(part,x-1.20,x+1.20,z,z+.025,-.109,'#86857a','wood')
        bx(part,.015,length-.015,0,.095,top-.20,top,TRIM,'wood')
        for f,w,z in doors:
            x=length*f
            bx(part,x-w*.68,x+w*.68,0,.55,z-.27,z-.025,'#a4a097','stone')
            bx(part,x+w*.67,x+w*.79,0,.16,z+1.76,z+2.02,'#4a4a42','metal')
    face(mesh,start,end,draw)


def build(record,lod,mesh,pieces):
    local=Mesh()
    left,right,back,front=-13.15,5.36,-3.82,9.33
    inner_l,inner_r=-10.72,2.90
    eave=3.35
    profile=[(back,3.93),(-3.0,4.63),(1.00,7.84),(6.55,4.16),(front,eave)]

    # The main gable rises inside the low raking skirts at each end.
    for (a,za),(b,zb) in zip(profile,profile[1:]):
        color=SUN_ROOF if b<=1 else ROOF
        panel(local,[(inner_l,a,za),(inner_r,a,za),(inner_r,b,zb),(inner_l,b,zb)],color)
        zl0=eave+.39*(inner_l-left)
        zr0=eave+.38*(right-inner_r)
        al,bl=min(za,zl0),min(zb,zl0)
        ar,br=min(za,zr0),min(zb,zr0)
        panel(local,[(left,a,eave),(inner_l,a,al),(inner_l,b,bl),(left,b,eave)],SUN_ROOF)
        panel(local,[(inner_r,a,ar),(right,a,eave),(right,b,eave),(inner_r,b,br)],SUN_ROOF)
        if za>al or zb>bl:
            gable(local,[(inner_l,a,al),(inner_l,a,za),(inner_l,b,zb),(inner_l,b,bl)])
        if za>ar or zb>br:
            gable(local,[(inner_r,b,br),(inner_r,b,zb),(inner_r,a,za),(inner_r,a,ar)])
    gable(local,[(inner_l,back,eave),(inner_r,back,eave),(inner_r,back,profile[0][1]),(inner_l,back,profile[0][1])])
    gable(local,[(left,back,eave),(inner_l,back,eave),
                 (inner_l,back,profile[0][1])])
    gable(local,[(inner_r,back,eave),(right,back,eave),
                 (inner_r,back,profile[0][1])])
    for start,end,ws,ds in (
        ((left,back),(inner_l,back),((.52,1.02,.77),),()),
        ((inner_l,back),(inner_r,back),((.16,1.28,.78),(.81,1.59,.67)),((.46,1.7,.30),)),
        ((inner_r,back),(3.97,back),(),()),
        ((right,.82),(right,front),((.32,1.12,.81),(.71,1.05,.81)),()),
        ((right,front),(left,front),((.14,1.17,.84),(.30,1.20,.84),(.65,1.17,.84),(.82,1.17,.84)),((.48,1.05,.34),)),
        ((left,front),(left,back),((.21,1.02,.82),(.51,1.11,.82),(.79,1.05,.81)),()),
    ):
        facade(local,start,end,eave,lod,ws,ds)

    # Each dormer terminates at its intersection with the north roof plane.
    for x,width,peak in ((-8.45,2.02,6.77),(-4.00,2.85,7.25),(.46,1.90,6.77)):
        lo,hi=x-width/2,x+width/2
        y0=6.46
        z0=4.14
        z1=peak-.64
        yr=1+(7.84-peak)*5.55/3.68
        ye=1+(7.84-z1)*5.55/3.68
        panel(local,[(lo,ye,z1),(x,yr,peak),(x,y0,peak),(lo,y0,z1)],SUN_ROOF)
        panel(local,[(x,yr,peak),(hi,ye,z1),(hi,y0,z1),(x,y0,peak)],ROOF)
        for edge,flip in ((lo,False),(hi,True)):
            cheek=[(edge,y0,z0),(edge,ye,z1),(edge,y0,z1)]
            local.poly(cheek[::-1] if flip else cheek,'clapboard',WALL)
        facade(local,(hi,y0),(lo,y0),z1,lod,((.50,min(1.16,width*.61),z0+.25),),base=z0)
        local.poly([(hi,y0,z1),(lo,y0,z1),(x,y0,peak)],'clapboard',WALL)

    # Lower longitudinal gable of the east wing.
    gl,gr,gs,gn,crest,gh=3.97,12.77,-12.47,.82,9.47,5.10
    panel(local,[(gl,gs,eave),(crest,gs,gh),(crest,gn,gh),(gl,gn,eave)],ROOF)
    panel(local,[(crest,gs,gh),(gr,gs,eave),(gr,gn,eave),(crest,gn,gh)],SUN_ROOF)
    for a,b,ws,garage in (
        ((gl,gs),(gr,gs),((.36,1.05,.78),(.71,1.05,.78)),False),
        ((gr,gs),(gr,gn),((.50,1.04,.81),),True),
        ((gr,gn),(right,gn),((.31,1.04,.81),),False),
        ((gl,back),(gl,gs),((.39,1.07,.83),),False),
    ):
        facade(local,a,b,eave,lod,ws,garage=garage)
    local.poly([(gl,gs,eave),(gr,gs,eave),(crest,gs,gh)],'clapboard',WALL)
    local.poly([(gr,gn,eave),(right,gn,eave),(right,gn,3.79),(crest,gn,gh)],'clapboard',WALL)

    # South terrace and the chimney visible above it.
    local.box(-12.9,3.75,-7.4,back,-.56,.22,'concrete','#b6b1a3')
    local.box(-4.46,-3.60,-1.45,-.63,5.57,7.11,'brick','#7c7266','d')
    if not lod:
        local.box(-4.52,-3.54,-1.51,-.57,7.11,7.20,'stone','#a39b8a','d')
        for x in (-12.8,-10.2,-7.5,-.4,2.1,3.65):
            local.box(x-.045,x+.045,-7.31,-7.22,.22,1.12,'wood',TRIM)
        for lo,hi in ((-12.8,-7.5),(-.4,3.65)):
            local.box(lo,hi,-7.31,-7.22,1.12,1.20,'wood',TRIM)
    mesh.add(local,yaw=radians(18.53))
