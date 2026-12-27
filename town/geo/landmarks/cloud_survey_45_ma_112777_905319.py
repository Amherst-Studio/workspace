"""Stockbridge Street Colonial, Hadley.

MEASURED: L-shaped footprint, lower west roof, high central hip, and
low north and south projections. Tall returns at the southwest edge
are tree canopy visible in both state aerials.
FOUND: 2023 and 2025 MassGIS aerials show the approach, gray-brown roofs,
a chimney, and the terrace behind the main block.
INFERRED: driveway-facing entrance and garage access; sage clapboards,
cream trim and sash arrangement. Door hood and rails are approximate.
"""
from math import radians
from pathlib import Path
import sys

from mesh import Mesh

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, q, wall

NAME = 'cloud_survey_45_ma_112777_905319'
IDS = ['ma-112777_905319']
WALL = '#a8af91'
TRIM = '#e2ddc8'
ROOF = '#777469'
LIGHT = '#858175'


def side(mesh,a,b,eave,lod,windows=(),door=None,garage=False,fascia=.32):
    def draw(m,length):
        apertures=[W(length*f,.94,z,z+1.37,bars=(0,1),frame=TRIM,
                     head=None,sill=False,depth=.15) for f,z in windows]
        if door:
            apertures += [W(length*door,1.10,.28,2.38,door=True,frame=TRIM,
                            leaf='#4c594b',head=None,sill=False,depth=.16)]
        if garage:
            apertures += [W(length*f,2.55,.03,2.16,bars=(0,0),sill=False,
                            head=None,frame=TRIM,depth=.16) for f in (.27,.73)]
        wall(m,length,-1.37,eave,WALL,apertures,lod,'clapboard')
        if lod:
            return
        if fascia:
            bx(m,.012,length-.012,0,fascia,eave-.20,eave,TRIM,'wood')
        bx(m,.012,length-.012,0,.058,-1.36,-.08,'#8b887e','stone')
        for f,z in windows:
            x=length*f
            for h in (z-.048,z+1.37):
                bx(m,x-.55,x+.55,0,.075,h,h+.048,TRIM,'wood')
        if door:
            x=length*door
            bx(m,x-.79,x+.79,0,.68,-.12,.08,'#a7a091','stone')
            bx(m,x-.70,x+.70,0,.40,.08,.26,'#aaa699','stone')
            bx(m,x-.91,x+.91,0,.66,2.62,2.77,TRIM,'wood')
            q(m,x-.91,x+.91,2.77,2.84,.664,ROOF,'roof_asphalt')
        if garage:
            for f in (.27,.73):
                x=length*f
                q(m,x-1.19,x+1.19,.05,2.11,-.13,'#adae9e','wood')
                for h in (.47,.89,1.31,1.73):
                    q(m,x-1.19,x+1.19,h,h+.027,-.119,'#818271','wood')
    face(mesh,a,b,draw)


def build(record,lod,mesh,pieces):
    m=Mesh()
    # West wing. Roof ridge follows the long driveway elevation.
    a,b,s,n=-12.50,-.22,-7.52,4.39
    e,z,yr=3.85,5.64,.02
    m.poly([(a-.33,s-.30,e),(b,s-.30,e),(b,yr,z),(a-.33,yr,z)],'roof_asphalt',LIGHT)
    m.poly([(a-.33,yr,z),(b,yr,z),(b,n+.33,e),(a-.33,n+.33,e)],'roof_asphalt',ROOF)
    m.poly([(a,n,e),(a,s,e),(a,yr,z)],'clapboard',WALL)
    side(m,(a,n),(a,s),e,lod,((.22,.39),(.58,.39),(.83,.39)))
    side(m,(a,s),(b,s),e,lod,((.20,.33),(.50,.33),(.78,.33)))
    side(m,(b,n),(a,n),e,lod,garage=True)

    # Central hip with short ridge above the east block.
    w,east,y0,y1=-.22,10.19,-4.51,5.15
    e,h=6.98,8.82
    sw,se,ne,nw=(w,y0,e),(east,y0,e),(east,y1,e),(w,y1,e)
    rt,rb=(5.51,1.18,h),(5.51,-.31,h)
    for points,c in (([sw,se,rb],LIGHT),([se,ne,rt,rb],LIGHT),
                     ([ne,nw,rt],ROOF),([nw,sw,rb,rt],ROOF)):
        m.poly(points,'roof_asphalt',c)
    side(m,(east,y0),(east,y1),e,lod,[(f,z) for f in (.19,.45,.73,.88) for z in (.78,3.97)])
    side(m,(w,y1),(w,y0),e,lod,((.26,4.98),(.55,4.94),(.82,4.98)))
    side(m,(east,y1),(w,y1),e,lod,((.26,4.90),(.73,4.90)))
    side(m,(w,y0),(east,y0),e,lod,((.25,4.91),(.49,4.90),(.74,4.90)))

    # Low driveway-facing gable, with a clipped west corner at the link.
    w,east,n=.77,10.19,10.23
    sr=5.15
    e,z,c=4.12,5.64,5.56
    m.poly([(w-.30,sr,e),(c,sr,z),(c,n+.32,z),(w-.30,n+.32,e)],'roof_asphalt',ROOF)
    m.poly([(c,sr,z),(east+.32,sr,e),(east+.32,n+.32,e),(c,n+.32,z)],'roof_asphalt',LIGHT)
    m.poly([(east,n,e),(w,n,e),(c,n,z)],'clapboard',WALL)
    side(m,(east,n),(w,n),e,lod,((.18,1.10),(.37,1.10),(.77,1.10)),door=.56)
    side(m,(w,n),(w,sr),e,lod,((.29,1.14),(.68,1.14)))
    side(m,(east,sr),(east,n),e,lod,((.34,1.14),(.69,1.14)))
    link=[(-3.24,4.39),(w,4.39),(w,7.49)]
    m.poly([(*link[0],3.85),(*link[1],4.20),(*link[2],4.20)],'roof_asphalt',LIGHT)
    side(m,link[2],link[0],3.85,lod,fascia=0)
    m.poly([(*link[2],3.85),(*link[0],3.85),(*link[2],4.20)],'clapboard',WALL)
    side(m,link[1],link[2],4.20,lod,fascia=0)

    # Lower rear lean-to between the high roof and the surveyed terrace.
    a,b,s,n=-.22,10.19,-7.52,-4.51
    m.poly([(a,s-.32,4.05),(b,s-.32,4.05),(b,n,5.07),(a,n,5.07)],'roof_asphalt',LIGHT)
    for p,q_ in (((a,n),(a,s)),((b,s),(b,n))):
        h1=4.05 if p[1]<q_[1] else 5.07
        h2=5.07 if p[1]<q_[1] else 4.05
        side(m,p,q_,4.05,lod,((.52,1.13),))
        m.poly(list(dict.fromkeys([(*p,4.05),(*q_,4.05),(*q_,h2),(*p,h1)])),'clapboard',WALL)
    side(m,(a,s),(b,s),4.05,lod,((.18,.82),(.72,.82),(.86,.82)),door=.44)
    m.box(a+.15,b-.15,s-1.23,s,-1.0,.16,'concrete','#b4ad9e')
    m.box(5.14,5.81,-1.49,-.81,8.28,9.40,'brick','#847361','d')
    m.box(5.06,5.89,-1.57,-.73,9.40,9.50,'stone','#a19b8b','d')
    mesh.add(m,yaw=radians(-36.04))
