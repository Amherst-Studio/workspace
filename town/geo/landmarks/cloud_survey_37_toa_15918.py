"""White Pine Road Colonial-form house (toa-15918), 1997.

MEASURED: three roof ridges, north porch roof, south platform and street grade.
FOUND: 2023 and 2025 MassGIS show the same brown roofs, three small
rooflights, cream south platform and walk to the north entrance.
INFERRED: the street door is on the north and garage uses the east drive.
INVENTED: clapboards, openings, rooflight frames, porch posts and trim.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bx, face, lamp, q, wall
from mesh import Mesh

NAME = 'cloud_survey_37_toa_15918'
IDS = ['toa-15918']
SIDING = '#c9c29d'
TRIM = '#eee7d5'
ROOF = '#887252'
DECK = '#dad0b6'
FOUNDATION = '#969187'
FRAME = '#e8e5d8'


def sash(x, bottom, width=.92, height=1.40):
    return W(x,width,bottom,bottom+height,bars=(0,1),frame=FRAME,
             depth=.11,head=None,sill=False)


def entry(x,z):
    return W(x,1.04,z,z+2.10,door=True,leaf='#5b4a45',frame=TRIM,
             depth=.18, head=None)


def elevation(m,a,b,top,lod,openings=()):
    def draw(f,length):
        wall(f,length,-.79,top,SIDING,openings,lod,slot='clapboard')
        bx(f,.01,length-.01,-.02,.022,-.82,.04,FOUNDATION,'concrete')
        if not lod:
            for x in (0,length-.095):
                bx(f,x,x+.095,-.01,.038,.18,top,TRIM,'wood',skip='bd')
            for o in openings:
                x,y,z,w=[o[k] for k in ('x0','x1','z0','z1')]
                if o.get('garage'):
                    q(f,x+.02,y-.02,z+.03,w-.02,-.074,'#d5cdba','wood')
                    for h in (.49,.98,1.47,1.96):
                        q(f,x+.027,y-.027,z+h,z+h+.019,-.07,'#a69f8e','wood')
                for l,r,low,high in ((x-.072,x,z,w),(y,y+.072,z,w),
                                     (x-.072,y+.072,w,w+.072),(x-.072,y+.072,z-.048,z)):
                    bx(f,l,r,-.01,.03,low,high,TRIM,'wood')
    face(m,a,b,draw)


def gable(m,x0,x1,y0,y1,crest,peak,k,lod,openings=((),(),(),()),over=.34):
    def h(y):
        return peak-k*abs(y-crest)
    elevation(m,(x0,y0),(x1,y0),h(y0),lod,openings[0])
    elevation(m,(x1,y1),(x0,y1),h(y1),lod,openings[1])
    floor=min(h(y0),h(y1))
    elevation(m,(x1,y0),(x1,y1),floor,lod,openings[2])
    elevation(m,(x0,y1),(x0,y0),floor,lod,openings[3])
    for x,sign in ((x0,-1),(x1,1)):
        p=[(x,y0,floor),(x,y1,floor),(x,y1,h(y1)),(x,crest,peak),(x,y0,h(y0))]
        p = list(dict.fromkeys(p))
        m.poly(p if sign>0 else p[::-1],'clapboard',SIDING)
    for a,c in ((y0-over,crest),(crest,y1+over)):
        left,right=x0-over,x1+over
        p=[(left,a,h(a)),(right,a,h(a)),(right,c,h(c)),(left,c,h(c))]
        m.poly(p,'roof_asphalt',ROOF)
        if not lod:
            m.poly([(x,y,z-.105) for x,y,z in p[::-1]],'wood',TRIM)
            for x,side in ((left,-1),(right,1)):
                r=[(x,a,h(a)-.105),(x,c,h(c)-.105),(x,c,h(c)),(x,a,h(a))]
                m.poly(r if side>0 else r[::-1],'wood',TRIM)
            y=a if a<crest else c
            m.box(left+.025,right-.025,y-.025,y+.025,h(y)-.15,h(y)-.008,'wood',TRIM)


def build(b,lod,m,pieces):
    shell = Mesh()
    gable(shell,-6.47,5.11,-5.38,5.49,.31,10.44,.653,lod,(
        tuple(sash(x,z) for x in (1.2,4.2,7.1,10.1) for z in (1.18,4.15)
              if (x,z)!=(1.2,1.18)) +
        (W(1.32,1.69,.80,2.91,bars=(1,0),frame=TRIM,depth=.13,head=None,sill=False),),
        (entry(5.1,.24),sash(2.2,1.20),sash(8.7,1.20),sash(4.1,4.10),sash(7.1,4.10)),
        (sash(8.5,4.12),), (),
    ))
    gable(shell,5.06,12.49,-9.35,3.54,-2.88,8.18,.634,lod,(
        (sash(2.2,1.12),sash(5.5,1.12)),(sash(4.5,1.14),),
        (W(3.25,2.53,.05,2.37,door=True,glass='#716e62',leaf='#dfd9c8',
           head=None,depth=.12,garage=True),
         W(6.40,2.53,.05,2.37,door=True,glass='#716e62',leaf='#dfd9c8',
           head=None,depth=.12,garage=True),sash(9.85,1.18)), (),
    ))
    west=Mesh()
    gable(west,-5.35,7.87,6.35,12.13,9.26,10.48,1.23,lod,(
        (),tuple(sash(x,z) for x in (2.1,6.7,10.6) for z in (1.15,4.15)),
        (sash(2.8,1.18),sash(2.8,4.15)),(sash(2.8,1.18),sash(2.8,4.15)),
    ))
    shell.add(west,yaw=math.pi/2)
    # Projecting north entry roof and south deck are visible in both aerials.
    shell.box(-6.50,5.14,5.32,7.96,3.78,3.98,'roof_membrane','#6c6862')
    shell.box(-6.48,5.07,5.34,7.92,.06,.23,'concrete',DECK)
    shell.box(-1.92,-.35,7.85,8.31,.0,.16,'concrete',DECK)
    for x in (-6.35,-3.56,-.84,2.11,4.90):
        shell.box(x-.085,x+.085,7.61,7.79,.23,3.78,'wood',TRIM)
    shell.box(-12.04,-2.96,-7.85,-5.30,.60,.775,'wood',DECK)
    shell.box(-7.72,-2.96,-8.76,-7.85,.60,.775,'wood',DECK)
    shell.box(-5.98,-3.21,-9.03,-8.76,.60,.775,'wood',DECK)
    if not lod:
        for x in (-11.84,-9.7,-7.78,-3.13):
            shell.box(x-.07,x+.07,-7.74,-7.60,-.62,.65,'wood',TRIM)
        for x, y, z in ((-4.6,-.95,9.56),(-2.05,-.95,9.56),(.49,-.95,9.56)):
            y0,y1=y-.33,y+.33
            z0=10.44-.653*abs(y0-.31)+.045
            z1=10.44-.653*abs(y1-.31)+.045
            shell.poly([(x-.37,y0,z0),(x+.37,y0,z0),(x+.37,y1,z1),(x-.37,y1,z1)],
                       'glass','#655f57')
        face(shell,(5.1,5.49),(-6.47,5.49),lambda f,l:lamp(f,4.3,1.98))
    m.add(shell,yaw=math.radians(-2.688))
