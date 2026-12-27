"""North porch Cape with a steep window gable and long south ell.
Measured planes from 2024 MA_Western_1_B24. Card 7076 and the oblique
winter view establish porch, triple sash and east openings. See research.
"""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from old_campus_common import face, turned, q, bx, W, wall

NAME='cloud_toa_9263'
IDS=['toa-9263']
TRIM='#e8e6de'
LAP='#d9d6c9'
SLATE='#98938a'
BASE='#98978d'


def draw(m,b,lod,pieces):
    def plane(points):
        lo=[(x,y,z-.15) for x,y,z in points]
        m.poly(points,'roof_asphalt',SLATE)
        m.poly(lo[::-1],'wood',LAP)
        for i in range(len(lo)):
            if points[i][2]==points[i-1][2] and points[i][2]>5:continue
            m.poly([lo[i-1],lo[i],points[i],points[i-1]],'wood',TRIM)

    # The south ell terminates on the steeper south pitch.
    sr=lambda y:6.45+.82*y
    ell=lambda x:5.29-.65*abs(x+2.82)
    v=lambda x:(ell(x)-6.45)/.82
    p=-5.78
    t=.07
    y0=v(p)
    y1=v(t)
    y2=v(-2.82)
    plane([(x,y,sr(y)) for x,y in [(p,y0),(-2.82,y2),(t,y1),(t,-3.42),
           (8.22,-3.42),(8.22,.32),(p,.32)]])
    plane([(p,-9.42,ell(p)),(-2.82,-9.42,5.29),(-2.82,y2,5.29),(p,y0,ell(p))])
    plane([(-2.82,-9.42,5.29),(t,-9.42,ell(t)),(t,y1,ell(t)),(-2.82,y2,5.29)])

    # North plane breaks to a 0.31 pitch over the porch. The narrow
    # intersecting gable has a much steeper 1.40 pitch on each side.
    def slope(y):
        return max(6.978-.83*y,5.47-.31*y)
    def gable(x):
        return 6.22-1.40*abs(x-2.60)
    bend=1.508/.52
    def half(y):
        return (6.22-slope(y))/1.4
    tip=(6.978-6.22)/.83
    w=half(bend)
    a=2.60-half(6.36)
    c=2.60+half(6.36)
    plane([(x,y,slope(y)) for x,y in [(p,.32),(8.22,.32),(8.22,bend),
           (2.6+w,bend),(2.6,tip),(2.6-w,bend),(p,bend)]])
    plane([(x,y,slope(y)) for x,y in [(p,bend),(2.6-w,bend),(a,6.36),
           (.80,6.36),(.80,7.68),(p,7.68)]])
    plane([(x,y,slope(y)) for x,y in [(2.6+w,bend),(8.22,bend),(8.22,4.31),
           (4.84,4.31),(4.84,6.36),(c,6.36)]])
    plane([(x,y,gable(x)) for x,y in [(a,6.36),(2.6-w,bend),(2.6,tip),(2.6,6.36)]])
    plane([(x,y,gable(x)) for x,y in [(2.6,tip),(2.6+w,bend),(c,6.36),(2.6,6.36)]])
    m.box(-2.44,-1.53,.03,.66,6.25,7.47,'brick','#82594c')
    m.box(-2.49,-1.48,-.02,.71,7.47,7.58,'concrete','#968e81')

    def sash(x,width,n=1,z=1.33,h=1.40):
        return W(x,width,z,z+h,bars=(n-1,1),depth=.135,frame=TRIM,head=None,sill=False)
    def elevation(start,end,profile,ops=(),detail=None):
        def fn(f,L):
            e=min(z for x,z in profile)-.15
            q(f,0,L,-1.29,.53,0,BASE,'concrete')
            wall(f,L,.53,e,LAP,ops,lod,'clapboard')
            for (a,h),(b,j) in zip(profile,profile[1:]):
                pts=[(a,0,e),(b,0,e)]
                if j>e+.151:pts.append((b,0,j-.15))
                if h>e+.151:pts.append((a,0,h-.15))
                if len(pts)>2:f.poly(pts,'clapboard',LAP)
            for o in ops:
                x,y,z,t=[o[k] for k in ('x0','x1','z0','z1')]
                for u in (x-.034,y+.034):
                    bx(f,u-.034,u+.034,0,.075,z,t+.075,TRIM,'wood')
                bx(f,x,y,0,.08,t,t+.075,TRIM,'wood')
                if not o.get('door'):
                    bx(f,x-.095,y+.095,0,.14,z-.065,z,TRIM,'wood')
            if detail:detail(f)
        face(m,start,end,fn)
    def bow(f):
        # Bracketed white sill beneath three small-pane double hung lights.
        bx(f,.37,3.42,0,.21,1.17,1.30,TRIM,'wood')
        if lod:return
        for x in (.61,1.47,2.33,3.19):
            f.extrude([(-.19,1.17),(0,.89),(0,1.17)],x-.04,x+.04,'wood',TRIM)
        for i in range(3):
            for j in (1.5,):
                x=.50+(i+j/3)*.93
                bx(f,x-.011,x+.011,-.13,-.094,1.41,2.68,TRIM,'wood')
            for z in (1.68,2.40):
                bx(f,.50+i*.93,1.43+i*.93,-.13,-.088,z,z+.018,TRIM,'wood')
    elevation((4.49,6.04),(.99,6.04),
              [(4.49-x,max(gable(x),slope(6.04))) for x in (4.49,2.6,.99)],
              [sash(1.89,2.79,3)],bow)

    def door(f):
        bx(f,.89,2.07,-.23,.1,.713,.76,'#aba69c','metal')
        if not lod:
            bx(f,1.07,1.89,-.15,-.112,.94,1.55,'#cac6ba','wood')
            bx(f,1.03,1.93,-.15,-.13,2.39,2.43,TRIM,'wood')
            bx(f,2.23,2.40,0,.095,2.15,2.51,IRON,'metal')
            bx(f,2.25,2.38,.095,.145,2.20,2.44,'#e5d6aa','lit_glass')
    IRON='#3a3934'
    elevation((.99,4.03),(-5.46,4.03),[(0,slope(4.03)),(6.45,slope(4.03))],
              [W(1.48,1.04,.74,2.83,door=True,frame=TRIM,leaf=LAP,depth=.18),
               sash(4.06,1.39)],door)
    for x,y,z in [(4.49,4.03,6.04),(.99,6.04,4.03)]:
        elevation((x,y),(x,z),[(0,max(slope(y),gable(x))),(2.01,max(slope(z),gable(x)))])
    elevation((7.9,4.03),(4.49,4.03),[(0,slope(4.03)),(3.41,slope(4.03))],[sash(1.83,1.5,2)])
    for x,sign in [(-5.46,-1),(7.9,1)]:
        start,end=(-3.13,4.03) if sign==1 else (4.03,-3.13)
        ys=[-3.13,.32,bend,4.03][::sign]
        profile=[(abs(y-start),sr(y) if y<=.32 else slope(y)) for y in ys]
        elevation((x,start),(x,end),profile,[sash(2.19,1),sash(5.34,1)] if sign==1 else [])
    elevation((-.23,-3.13),(7.9,-3.13),[(0,sr(-3.13)),(8.13,sr(-3.13))])
    elevation((-5.46,-9.1),(-.23,-9.1),[(0,ell(-5.46)),(2.64,5.29),(5.23,ell(-.23))])
    for x,y,z in [(-5.46,-3.13,-9.1),(-.23,-9.1,-3.13)]:
        elevation((x,y),(x,z),[(0,ell(x)),(5.97,ell(x))])

    # Lattice skirt, turned post collars and straight stair clear of the rail.
    m.box(-5.48,.75,4.03,7.38,-.84,.58,'wood','#69665d')
    m.box(-5.54,.81,4.01,7.44,.58,.72,'wood',TRIM)
    m.box(-5.54,.81,7.19,7.42,2.82,3.07,'wood',TRIM)
    for x in (-5.33,-3.52,-1.31,.52):
        m.box(x-.058,x+.058,7.25,7.37,.71,2.85,'wood',TRIM)
        if not lod:
            for z in (.72,2.65):
                m.box(x-.088,x+.088,7.22,7.4,z,z+.16,'wood',TRIM)
    for l,r in [(-5.33,-3.52),(-3.52,-1.31),(.52,.74)]:
        m.box(l,r,7.26,7.36,1.55,1.63,'wood',TRIM)
        m.box(l,r,7.27,7.35,.79,.86,'wood',TRIM)
        count=round((r-l)/(.14 if not lod else .33))
        for j in range(1,count):
            x=l+j*(r-l)/count
            m.box(x-.018,x+.018,7.29,7.33,.85,1.56,'wood',TRIM)
    if not lod:
        for j in range(43):
            x=-5.16+j*.13
            for dx in [-.26,.26]:
                m.tube((x,7.395,-.05),(x+dx,7.395,.58),.021,n=4,slot='wood',color=TRIM)
    for i in range(4):
        m.box(-1.28,.49,7.44+i*.305,7.745+i*.305,-.41,.548-i*.172,'wood','#c9c8c2')


    # Close the outer end of the veranda, including lattice edge boards.
    for z in (.835,1.59):
        m.box(-5.37,-5.29,4.02,7.24,z-.04,z+.04,"wood",TRIM)
    for j in range(1,23 if not lod else 8):
        y=4.03+3.28*j/(23 if not lod else 8)
        m.box(-5.35,-5.31,y-.018,y+.018,.86,1.56,"wood",TRIM)
    for x in (-5.38,-3.51,-1.34):
        m.box(x-.065,x+.065,7.37,7.43,-.4,.58,"wood",TRIM)

    # Corner cap and water table at the triple window.
    for x in (1.04,4.42):
        m.box(x-.046,x+.046,6.02,6.11,.52,3.44,"wood",TRIM)
    m.box(1.,4.48,6.035,6.13,.54,.61,"wood",TRIM)
    if not lod:
        for x in (-5.36,7.8):
            m.box(x-.047,x+.047,-3.22,-3.12,.51,3.62,"wood",TRIM)
            m.box(x-.04,x+.04,-3.31,-3.22,-.3,3.37,"metal",TRIM)
            m.tube((x,-3.26,3.36),(x,-3.41,3.56),.051,n=6,slot="metal",color=TRIM)

draw.angle=12.35
build=turned(draw)
