"""Kestrel Lane contemporary house (toa-16246), 2001.

MEASURED: main wing and cross gable, stepped west wings, low projections.
FOUND: 2023 and 2025 MassGIS show a pale grey roof, central chimney,
separate driveway and path, and roofed projections facing the approach.
INFERRED: cream clapboard, a sheltered south door and southwest garage.
INVENTED: casings, openings, stoop dimensions and service details.
"""
import math
import os
import sys

sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bx, face, lamp, q, wall
from mesh import Mesh

NAME='cloud_survey_37_toa_16246'
IDS=['toa-16246']
CLAP='#d0b988'
TRIM='#eee8d7'
ROOF='#8a918c'
BASE='#9f9989'


def sash(x,z=1.05,w=.96,h=1.39):
    return W(x,w,z,z+h,bars=(0,1),depth=.14,frame=TRIM,head=None,sill=False)


def entry(x,z=.15,w=1.05,garage=False):
    return W(x,w,z,z+2.10,door=True,depth=.17,leaf='#655749',
             frame=TRIM,head=None,garage=garage)


def side(m,a,b,top,lod,ops=()):
    def draw(f,L):
        # The garage has its own panel; keep a reveal without pedestrian hardware.
        reveals = [dict(o, door=False, bars=(0,0), sill=False)
                   if o.get('garage') and not lod else o for o in ops]
        wall(f,L,-.46,top,CLAP,reveals,lod,slot='clapboard')
        bx(f,.018,L-.018,-.012,.018,-.47,.065,BASE,'concrete')
        if not lod:
            for x in (.01,L-.09):
                bx(f,x,x+.08,-.006,.027,.074,top,TRIM,'wood')
            for o in ops:
                x,y,z,w=(o[k] for k in ('x0','x1','z0','z1'))
                for l,r,p,t in ((x-.061,x,z,w),(y,y+.061,z,w),
                                (x-.061,y+.061,w,w+.061),(x-.061,y+.061,z-.039,z)):
                    bx(f,l,r,-.006,.036,p,t,TRIM,'wood')
                if o.get('garage'):
                    q(f,x+.02,y-.02,z+.02,w-.02,-.079,TRIM,'wood')
                    for h in (.48,.96,1.44,1.92):
                        q(f,x+.027,y-.027,z+h,z+h+.023,-.074,BASE,'wood')
    face(m,a,b,draw)


def gable(m,dims,crest,peak,low_pitch,high_pitch,lod,ops=((),(),(),()),over=.35):
    x0,x1,y0,y1=dims
    def h(v):
        return peak-(low_pitch if v<crest else high_pitch)*abs(v-crest)
    z0,z1=h(y0),h(y1)
    base=min(z0,z1)
    side(m,(x0,y0),(x1,y0),z0,lod,ops[0])
    side(m,(x1,y1),(x0,y1),z1,lod,ops[1])
    side(m,(x1,y0),(x1,y1),base,lod,ops[2])
    side(m,(x0,y1),(x0,y0),base,lod,ops[3])
    for x,positive in ((x0,False),(x1,True)):
        pts=list(dict.fromkeys([(x,y0,base),(x,y1,base),(x,y1,z1),(x,crest,peak),(x,y0,z0)]))
        m.poly(pts if positive else pts[::-1],'clapboard',CLAP)
    l,r=x0-over,x1+over
    for a,b in ((y0-over,crest),(crest,y1+over)):
        roof=[(l,a,h(a)),(r,a,h(a)),(r,b,h(b)),(l,b,h(b))]
        m.poly(roof,'roof_asphalt',ROOF)
        if not lod:
            m.poly([(x,y,z-.12) for x,y,z in roof[::-1]],'wood',TRIM)
            for x,high in ((l,False),(r,True)):
                fascia=[(x,a,h(a)-.12),(x,b,h(b)-.12),(x,b,h(b)),(x,a,h(a))]
                m.poly(fascia if high else fascia[::-1],'wood',TRIM)
            v=a if a<crest else b
            m.box(l+.028,r-.028,v-.023,v+.023,h(v)-.15,h(v)-.004,'wood',TRIM)


def build(b,lod,m,pieces):
    r=Mesh()
    gable(r,(-5.06,2.86,-5.24,6.87),.27,8.80,.562,.387,lod,(
        (sash(1.4,1.0),entry(6.51,.18),sash(3.20,1.03)),
        (sash(2.15,1.06),sash(5.61,1.03),sash(1.73,3.89),sash(4.31,4.02)),
        (),(),
    ))
    cross=Mesh()
    gable(cross,(-4.28,7.19,-8.07,.39),-3.73,10.24,1.014,.963,lod,(
        (), (sash(8.84,1.12,1.09),sash(8.84,4.01,1.03)),
        (sash(1.84,1.13),sash(3.70,1.08),sash(2.83,4.10,1.02)),
        (sash(5.82,1.03,1.31),sash(5.82,3.92,1.28)),
    ))
    r.add(cross,yaw=math.pi/2)
    gable(r,(7.76,12.55,-5.97,6.66),.72,8.56,.447,.432,lod,(
        (sash(2.86,1.04,1.21),),
        (sash(2.21,1.10,1.26),),
        (sash(3.42,1.0),sash(6.13,1.07,1.15),sash(9.81,1.05),
         sash(6.13,3.24,.92,1.23)),(),
    ))
    west=Mesh()
    gable(west,(-9.20,.19,2.83,11.17),6.87,7.25,.973,.935,lod,(
        (sash(3.71,1.03),), (sash(2.24,1.08),sash(6.10,1.04)),
        (), (entry(2.28,.09,2.62,True),entry(5.91,.09,2.62,True)),
    ),over=.33)
    r.add(west,yaw=math.pi/2)
    north=Mesh()
    gable(north,(.38,8.39,1.59,9.48),5.68,5.08,.34,.405,lod,(
        (sash(3.26,.98),sash(6.59,.98)), (sash(2.62,.93,1.32),sash(5.65,.95)),
        (sash(2.17,.99),sash(5.54,1.0)),(),
    ),over=.33)
    r.add(north,yaw=math.pi/2)
    side(r,(-10.89,3.92),(-10.89,.61),3.36,lod,(sash(1.61,.93,1.39),))
    side(r,(-10.89,.61),(-9.38,.61),3.36,lod)
    side(r,(-9.38,3.92),(-10.89,3.92),3.66,lod)
    r.poly([(-11.13,.45,3.32),(-9.38,.45,3.86),(-9.38,4.09,3.86),
            (-11.13,4.09,3.32)],'roof_asphalt',ROOF)

    # The approach ends at a small sheltered entry below the cross gable.
    r.box(.02,2.91,-7.09,-5.19,-.08,.155,'concrete',BASE)
    r.box(-.06,2.98,-7.48,-7.06,-.12,.054,'stone',BASE)
    r.box(-.07,3.11,-7.27,-5.20,2.56,2.72,'wood',TRIM)
    r.poly([(-.08,-7.31,2.72),(3.12,-7.31,2.72),(3.12,-5.20,2.93),
            (-.08,-5.20,2.93)],'roof_asphalt',ROOF)
    for x,right in ((-.08,False),(3.12,True)):
        porch=[(x,-7.31,2.72),(x,-5.20,2.71),(x,-5.20,2.93)]
        r.poly(porch if right else porch[::-1],'wood',TRIM)
    if not lod:
        for x in (.04,2.92):
            r.box(x-.069,x+.069,-7.20,-7.06,.155,2.58,'wood',TRIM)
        face(r,(-5.06,-5.24),(2.86,-5.24),lambda f,L:lamp(f,7.23,1.96))
        r.box(3.82,4.42,.56,1.19,9.74,10.68,'brick','#826a5f')
        r.box(3.76,4.48,.50,1.25,10.68,10.79,'concrete','#b8b1a3')
    m.add(r,yaw=math.radians(26.55))
