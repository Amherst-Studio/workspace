"""North porch house. Card 2198 gives shutter groups, recessed entry and
porch posts. Survey planes and blind sides documented in toa-9255.md.
"""
import sys, os
sys.path.insert(0,os.path.dirname(__file__))
from old_campus_common import face, turned, W, wall, q, bx

NAME='cloud_toa_9255'
IDS=['toa-9255']
MILK='#e4e2e3'
CASING='#f1f0eb'
PINE='#293b33'
GRAY='#93918c'
PLINTH='#795346'


def draw(m,b,lod,pieces):
    def plane(points):
        lower=[(x,y,z-.16) for x,y,z in points]
        m.poly(points,'roof_asphalt',GRAY)
        m.poly(lower[::-1],'wood',MILK)
        for i in range(len(points)):
            if points[i][2]==points[i-1][2]==9.14:continue
            m.poly([lower[i-1],lower[i],points[i],points[i-1]],'wood',CASING)

    # Transverse main ridge. The east roof edge advances slightly at the back.
    plane([(-4.03,-4.00,6.47),(5.35,-4.00,6.47),(5.35,.76,9.14),(-4.03,.76,9.14)])
    plane([(-4.03,.76,9.14),(5.35,.76,9.14),(5.35,5.33,6.56),(-4.03,5.33,6.56)])
    plane([(-3.31,-6.51,3.44),(4.81,-6.51,3.44),(4.81,-3.22,4.32),(-3.31,-3.22,4.32)])
    # Low hipped sunroom on the west.
    a=(-7.29,-3.59,3.56);c=(-7.29,1.82,3.56)
    s=(-4.48,-.89,4.38);t=(-3.6,-.89,4.38)
    plane([a,s,c])
    plane([a,(-3.6,-3.59,3.56),t,s])
    plane([s,t,(-3.6,1.82,3.56),c])
    # Front porch hip and short ridge against the clapboards.
    l=(.49,7.64,3.44);r=(4.66,7.64,3.44)
    h=(2.575,5.60,4.07);k=(2.575,4.92,4.07)
    plane([h,r,l])
    plane([(.49,4.92,3.44),k,h,l])
    plane([k,(4.66,4.92,3.44),r,h])

    def window(x,z,w=1.02,n=1):
        return W(x,w,z,z+1.55,frame=CASING,depth=.135,bars=(n-1,1),head=None,sill=False)
    def north(f,L):
        ops=[window(2.16,4.24),window(6.34,4.24),window(5.98,1.49,1.81,2),
             W(2.28,1.08,.71,2.81,door=True,leaf='#4b4136',frame=CASING,depth=.19)]
        q(f,0,L,-1.16,.68,0,PLINTH,'brick')
        wall(f,L,.68,6.57,MILK,ops,lod,'clapboard')
        for o in ops:
            a,b,u,v=[o[i] for i in ('x0','x1','z0','z1')]
            if not o.get('door'):
                for x in [a-.23,b+.23]:
                    bx(f,x-.16,x+.16,.001,.065,u,v,PINE,'wood',skip='')
                    if not lod:
                        for j in range(15):
                            z=u+.09+j*.094
                            bx(f,x-.125,x+.125,.06,.078,z,z+.031,'#38483a','wood')
            for x in (a-.036,b+.036):
                bx(f,x-.036,x+.036,0,.07,u,v+.08,CASING,'wood')
            bx(f,a,b,0,.074,v,v+.08,CASING,'wood')
            if not o.get('door'):
                bx(f,a-.075,b+.075,0,.12,u-.06,u,CASING,'wood')
            elif not lod:
                bx(f,a,b,-.20,.09,.68,.72,'#a49982','metal')
                bx(f,a-.39,a-.22,0,.15,2.17,2.48,'#49473f','metal')
                bx(f,a-.36,a-.25,.15,.17,2.21,2.44,'#dccbaa','lit_glass')
                bx(f,a+.19,b-.19,-.16,-.12,.87,1.41,'#594d42','wood')
    face(m,(5.04,5.02),(-3.72,5.02),north)
    for x,sign in [(-3.72,-1),(5.04,1)]:
        def end(f,L):
            q(f,0,L,-1.16,.68,0,PLINTH,'brick')
            peak=.76+3.28 if sign==1 else 5.02-.76
            f.poly([(0,0,.68),(L,0,.68),(L,0,6.57 if sign==1 else 6.72),
                    (peak,0,8.98),(0,0,6.72 if sign==1 else 6.57)],'clapboard',MILK)
        face(m,(x,-3.28 if sign==1 else 5.02),(x,5.02 if sign==1 else -3.28),end)
    def panel(a,b,ha,hb,ops=()):
        def side(f,L):
            q(f,0,L,-1.16,.68,0,PLINTH,'brick')
            wall(f,L,.68,min(ha,hb),MILK,ops,lod,'clapboard')
            if ha!=hb:
                f.poly([(0,0,min(ha,hb)),(L,0,min(ha,hb)),(L if hb>ha else 0,0,max(ha,hb))],'clapboard',MILK)
        face(m,a,b,side)
    panel((-3.72,-3.28),(5.04,-3.28),6.72,6.72)
    panel((-3.05,-6.19),(4.52,-6.19),3.37,3.37)
    panel((4.52,-6.19),(4.52,-3.28),3.37,4.15)
    panel((-3.05,-3.28),(-3.05,-6.19),4.15,3.37)
    panel((-6.99,-3.27),(-3.72,-3.27),3.49,3.49)
    panel((-6.99,1.52),(-6.99,-3.27),3.49,3.49)
    panel((-3.72,1.52),(-6.99,1.52),3.49,3.49,[window(1.64,1.37,2.56,3)])

    m.box(-.26,.76,.48,1.04,8.85,10.14,'brick','#846656')
    m.box(-.32,.82,.42,1.1,10.14,10.23,'concrete','#948879')
    # Open centre between short solid porch rails. Posts meet the ring beam.
    m.box(.75,4.4,5.01,7.37,-.48,.69,'wood','#bcb9af')
    for x in (1.,4.15):
        m.box(x-.084,x+.084,5.02,7.39,3.04,3.31,'wood',CASING)
        for y in (5.17,7.27):
            m.box(x-.082,x+.082,y-.082,y+.082,.68,3.05,'wood',CASING)
            if not lod:
                for z in (.675,2.92):m.box(x-.117,x+.117,y-.117,y+.117,z,z+.11,'wood',CASING)
        m.box(x-.061,x+.061,5.03,7.22,.69,1.42,'clapboard',MILK)
        m.box(x-.093,x+.093,5.03,7.22,1.42,1.49,'wood',CASING)
    m.box(.86,4.29,7.18,7.36,3.03,3.30,'wood',CASING)
    for l,r in [(1.08,2.04),(3.48,4.07)]:
        m.box(l,r,7.21,7.33,.69,1.42,'clapboard',MILK)
        m.box(l,r,7.18,7.36,1.42,1.49,'wood',CASING)
    for j in range(3):
        m.box(2.05,3.47,7.37+j*.305,7.675+j*.305,-.28,.54-j*.15,'concrete','#a69f93')
    # Drip edge and corner returns on the rear shed.
    m.box(-3.29,4.79,-6.58,-6.48,3.28,3.40,'metal',CASING)
    for x in (-2.92,4.39):
        m.box(x-.055,x+.055,-6.24,-6.17,.68,3.36,'wood',CASING)
        m.box(x-.041,x+.041,-6.36,-6.25,.04,3.23,'metal',MILK)
        m.tube((x,-6.3,3.19),(x,-6.53,3.34),.055,n=6,slot='metal',color=MILK)
    # The outer riser falls 25 mm from east to west over its width.
    low=[(2.05,8.285,-.28),(3.47,8.285,-.28),(3.47,8.59,-.28),(2.05,8.59,-.28)]
    high=[(x,y,.065 if x<2.5 else .09) for x,y,_ in low]
    m.poly(high,'concrete','#a69f93')
    m.poly(low[::-1],'concrete','#a69f93')
    for i in range(4):
        m.poly([low[i-1],low[i],high[i],high[i-1]],'concrete','#a69f93')
    for x in (-3.66,4.98):
        m.box(x-.055,x+.055,5.,5.09,.68,6.55,'wood',CASING)
        if not lod:
            m.box(x-.044,x+.044,5.09,5.175,.22,6.42,'metal',MILK)
            m.tube((x,5.13,6.4),(x,5.31,6.47),.052,n=6,slot='metal',color=MILK)


draw.angle=10.5
build=turned(draw)
