"""Knightly Road Cape, Hadley.

MEASURED: offset principal ridges, two dormers, link and small rear ell.
FOUND: the MassGIS aerials show an approach loop, pale end elevations
and a pale patch on the west wing's south roof in 2025.
INFERRED: garage access on the driveway end and entrance on the loop.
MADE UP: unverified door and window positions, exact siding and trim.
"""
from math import radians
from pathlib import Path
import sys

from mesh import Mesh

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, q, wall

NAME = 'cloud_survey_45_ma_113170_905715'
IDS = ['ma-113170_905715']
SIDING = '#d1cfc2'
TRIM = '#e4e1d7'
ROOF = '#696961'
LIGHT_ROOF = '#cac9c0'


def side(mesh, a, b, top, lod, windows=(), doors=(), garage=False, floor=-.56, window_height=1.24):
    def draw(part, length):
        ops = [W(length*f,w,z,z+window_height,bars=(0,1),head=None,frame=TRIM,depth=.13)
               for f,w,z in windows]
        ops += [W(length*f,w,z,z+2.10,door=True,frame=TRIM,depth=.17,
                  leaf='#48534f',head=None,sill=False) for f,w,z in doors]
        if garage:
            ops += [W(length*f,2.63,-.05,2.15,bars=(0,0),head=None,frame=TRIM,
                      depth=.14,sill=False) for f in (.28,.72)]
        wall(part,length,floor,top,SIDING,ops,lod,'clapboard')
        if lod:
            return
        bx(part,.01,length-.01,0,.075,top-.15,top,TRIM,'wood')
        if garage:
            for f in (.28,.72):
                x=length*f
                q(part,x-1.22,x+1.22,-.04,2.10,-.115,'#acada3','wood')
                for z in (.38,.82,1.26,1.70):
                    q(part,x-1.22,x+1.22,z,z+.025,-.106,'#82867f','wood')
        for f,w,z in doors:
            x=length*f
            bx(part,x-w*.70,x+w*.70,0,.5,z-.29,z-.03,'#aca79b','stone')
            bx(part,x+w*.7,x+w*.8,0,.14,z+1.84,z+2.08,'#53524b','metal')
    face(mesh,a,b,draw)


def roof(mesh, west, east, profile, west_foot, east_foot):
    for (y0,z0,c),(y1,z1,_) in zip(profile,profile[1:]):
        mesh.poly([(west,y0,z0),(east,y0,z0),(east,y1,z1),(west,y1,z1)],
                  'roof_asphalt',c)
        for x, h, reverse in ((west,west_foot,True),(east,east_foot,False)):
            points=list(dict.fromkeys([(x,y0,h),(x,y1,h),(x,y1,z1),(x,y0,z0)]))
            if len(points)>2:
                mesh.poly(points[::-1] if reverse else points,'clapboard',SIDING)


def dormer(mesh,x,lod):
    a,b=x-.94,x+.94
    y,yr,ye=.56,-2.06,-1.45
    eave, ridge, base=6.29,7.19,4.94
    mesh.poly([(a,ye,eave),(x,yr,ridge),(x,y,ridge),(a,y,eave)],'roof_asphalt','#79786f')
    mesh.poly([(x,yr,ridge),(b,ye,eave),(b,y,eave),(x,y,ridge)],'roof_asphalt',ROOF)
    mesh.poly([(a,y,base),(a,ye,eave),(a,y,eave)],'clapboard',SIDING)
    mesh.poly([(b,y,eave),(b,ye,eave),(b,y,base)],'clapboard',SIDING)
    side(mesh,(b,y),(a,y),eave,lod,((.50,1.14,base+.40),),floor=base, window_height=.85)
    mesh.poly([(b,y,eave),(a,y,eave),(x,y,ridge)],'clapboard',SIDING)


def build(record,lod,mesh,pieces):
    m=Mesh()
    # Northwest wing with the updated pale roof surface on its low south lip.
    west,east,south,north=-12.92,-.74,-3.00,10.33
    west_profile=[(south,3.71,LIGHT_ROOF),(-.22,5.55,'#77766b'),
                  (2.83,7.56,ROOF),(north,2.82,ROOF)]
    roof(m,west,east,west_profile,2.82,2.82)
    side(m,(west,south),(east,south),3.71,lod,((.26,1.18,.89),(.73,1.20,.90)))
    side(m,(east,north),(west,north),2.82,lod,garage=True)
    side(m,(west,north),(west,south),2.82,lod,((.34,1.16,.85),(.64,1.14,.90)))
    side(m,(east,south),(east,north),2.82,lod,((.60,1.16,.85),))

    # The principal house faces the loop, with a taller lawn-facing rear.
    a,b,s,n=.43,12.51,-8.12,5.11
    primary=[(s,6.47,'#6f7157'),(-3.58,8.64,ROOF),
             (1.04,4.79,ROOF),(n,3.54,ROOF)]
    roof(m,a,b,primary,3.54,3.54)
    side(m,(a,s),(b,s),6.47,lod,
         ((.42,1.23,.82),(.79,1.20,.80),(.24,1.18,3.76),(.57,1.22,3.76),(.83,1.15,3.76)),
         ((.62,1.16,.28),))
    side(m,(b,s),(b,n),3.54,lod,((.23,1.20,.79),(.54,1.24,.83),(.81,1.12,.81)))
    side(m,(b,n),(a,n),3.54,lod,((.16,1.19,.84),(.35,1.10,.82),(.71,1.13,.82),(.86,1.07,.82)),
         ((.53,1.07,.20),))
    side(m,(a,n),(a,s),3.54,lod,((.16,1.08,.86),(.55,1.10,.83)))
    for x in (3.88,9.71):
        dormer(m,x,lod)

    # Small link at the west bend and the south projection recorded in the ring.
    link=[(-1.52,-7.76),(.43,-7.76),(.43,5.11),(-.74,5.11),(-.74,-3),(-1.52,-3)]
    m.poly([(*p,3.76) for p in link],'roof_asphalt','#717168')
    for i in (0,2,4,5):
        side(m,link[i],link[(i+1)%len(link)],3.76,lod)
    a,b,ys,yn=.43,6.47,-13.33,-8.12
    m.poly([(a,ys,3.67),(3.23,ys,4.83),(3.23,yn,4.83),(a,yn,3.67)],'roof_asphalt',ROOF)
    m.poly([(3.23,ys,4.83),(b,ys,3.67),(b,yn,3.67),(3.23,yn,4.83)],'roof_asphalt','#6f7157')
    m.poly([(a,ys,3.67),(b,ys,3.67),(3.23,ys,4.83)],'clapboard',SIDING)
    side(m,(a,ys),(b,ys),3.67,lod,((.72,1.20,.89),),((.29,1.02,.13),))
    side(m,(b,ys),(b,yn),3.67,lod,((.48,1.13,.87),))
    side(m,(a,yn),(a,ys),3.67,lod,((.55,1.10,.88),))
    mesh.add(m,yaw=radians(-13.58))
