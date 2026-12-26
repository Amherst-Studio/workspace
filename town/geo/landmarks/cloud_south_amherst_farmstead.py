"""The surviving end of a long farm building in South Amherst (toa-15431), as it stands today. LOOKS UNPROVEN.

THREE QUARTERS OF THE RECORD'S OUTLINE IS GONE: of 424 m2, the long wing (about 327 m2) has no walls or roof. It is already only
footings in the 2019 aerial (USGS) and still so in 2023 and 2025 (MassGIS); the scan is flat ground there as well. Only the short
north wing (about 97 m2) stands. No picture of any wall was found, so every wall, door and window here is a plain invention.

MEASURED (public laser scan, key p): the gambrel roof of the north wing, ridge east-west about 4.5 m (rising 1 cm per metre to the
 east), upper slopes 0.39, lower slopes 0.73, break 1.66 m each side of the ridge (median error 4 cm); roof edges; ground heights.
FOUND (public aerials, tiles.arcgis.com USGS_Orthos_2019, orthos2023, Massachusetts_Aerial_Imagery_2025): dark roof; two rows of
 solar panels on the south slope in 2023 and 2025 (six small above, one long row below); a small white-capped stack on the north
 slope; a paved drive up to the south side; concrete footing strips and a low north foundation wall where the long wing stood.
INFERRED: an outbuilding (farm building or barn); footing positions traced from the aerials to about half a metre.
MADE UP: weathered board walls, their colour, all doors, windows, the loft door, lamp, concrete apron, footing heights (0.2 to 0.3 m).
"""
import os,sys,math
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import face,q,bx
from mesh import Mesh

NAME='cloud_south_amherst_farmstead';IDS=['toa-15431']
BOARD='#8b867c';BOARD2='#827d74';TRIM='#bab7ad';DOORC='#6f6a61';ROOF='#63605e';CAP='#504e4d';GLASS='#2c373c';CONC='#99968e';CONC2='#8d8a83'
DARK='#3a3b3b';ALU='#989b9d';PANEL='#33373f'
AT=(3.46,7.1);YAW=math.atan2(-.05271,.99861)                  # the north wing's own frame: x east along its south side, y north
U0,U1=-1.05,13.0;V0,V1=-.1,7.2;RV=3.71;HW=1.66;SU,SL=.394,.733
WU0,WU1,WV0,WV1=-.75,12.75,.12,6.98

def roof_z(u,v):
    t=abs(v-RV);return 4.45+.01*u-(SU*t if t<=HW else SU*HW+SL*(t-HW))

def up(m,pts,slot,color):
    """A face that looks upward, whatever the order given."""
    a=np.array(pts,float);n=np.cross(a[1]-a[0],a[2]-a[0]);m.poly(pts if n[2]>0 else pts[::-1],slot,color)

def both(m,pts,slot,color):m.poly(pts,slot,color);m.poly(pts[::-1],slot,color)

def wall(f,L,top,ops,color):
    """Board wall under the profile 'top' [(x,z)] with rectangular holes (x0,x1,z0,z1)."""
    xs=sorted({x for x,_ in top}|{v for o in ops for v in o[:2]})
    at=lambda x:float(np.interp(x,[p[0] for p in top],[p[1] for p in top]))
    for a,b in zip(xs,xs[1:]):
        lo=-.2
        for o in sorted((o for o in ops if o[0]<a+.001 and o[1]>b-.001),key=lambda o:o[2]):
            if o[2]>lo+.002:q(f,a,b,lo,o[2],0,color,'board_batten')
            lo=max(lo,o[3])
        f.poly([(a,0,lo),(b,0,lo),(b,0,at(b)),(a,0,at(a))],'board_batten',color)

def reveal(f,x0,x1,z0,z1,d):
    for P in ([(x0,d,z1),(x1,d,z1),(x1,0,z1),(x0,0,z1)],[(x0,0,z0),(x1,0,z0),(x1,d,z0),(x0,d,z0)],
              [(x0,d,z0),(x0,d,z1),(x0,0,z1),(x0,0,z0)],[(x1,0,z0),(x1,0,z1),(x1,d,z1),(x1,d,z0)]):f.poly(P,'wood',TRIM)

def casing(f,x0,x1,z0,z1,w=.1,sill=True):
    bx(f,x0-w,x0,0,.035,z0,z1,TRIM,'wood');bx(f,x1,x1+w,0,.035,z0,z1,TRIM,'wood');bx(f,x0-w-.03,x1+w+.03,0,.055,z1,z1+w,TRIM,'wood')
    if sill:bx(f,x0-w-.04,x1+w+.04,0,.09,z0-.07,z0,TRIM,'wood')

def window(f,x0,x1,z0,z1):
    reveal(f,x0,x1,z0,z1,.11);q(f,x0,x1,z0,z1,-.11,GLASS,'glass');casing(f,x0,x1,z0,z1)
    xm,zm=(x0+x1)/2,(z0+z1)/2
    for a,b,c,d,o in ((x0,x0+.05,z0,z1,-.075),(x1-.05,x1,z0,z1,-.075),(x0+.05,x1-.05,z0,z0+.06,-.075),(x0+.05,x1-.05,z1-.06,z1,-.075),
                      (x0+.05,x1-.05,zm-.025,zm+.025,-.065),(xm-.015,xm+.015,z0+.06,zm-.025,-.085),(xm-.015,xm+.015,zm+.025,z1-.06,-.085)):
        bx(f,a,b,o-.025,o,c,d,TRIM,'wood')

def man_door(f,x):
    """The main door: a board leaf with a small light, set back, on a concrete threshold."""
    x0,x1,z1,d=x-.5,x+.5,2.13,.15
    reveal(f,x0,x1,.02,z1,d);casing(f,x0,x1,.02,z1,.11,False)
    q(f,x0,x1,.02,z1,-d,DOORC,'wood')
    for k in range(1,6):bx(f,x0+k/6-.004,x0+k/6+.004,-d,-d+.008,.05,1.4,DARK,'wood')             # board joints
    for z in (.18,1.3):bx(f,x0+.06,x1-.06,-d+.008,-d+.035,z,z+.14,BOARD2,'wood')                 # ledges
    q(f,x-.25,x+.25,1.55,1.95,-d+.008,GLASS,'glass')
    for a,b,c,e in ((x-.3,x-.25,1.5,2.0),(x+.25,x+.3,1.5,2.0),(x-.25,x+.25,1.5,1.55),(x-.25,x+.25,1.95,2.0),(x-.012,x+.012,1.55,1.95)):
        bx(f,a,b,-d+.008,-d+.04,c,e,TRIM,'wood')
    bx(f,x1-.16,x1-.1,-d,-d+.03,.93,1.13,DARK,'metal');bx(f,x1-.15,x1-.11,-d+.07,-d+.1,.99,1.11,DARK,'metal','')      # latch
    bx(f,x1-.145,x1-.115,-d+.03,-d+.07,1.0,1.03,DARK,'metal')
    for z in (.3,1.34):bx(f,x0+.01,x0+.42,-d+.035,-d+.05,z,z+.05,DARK,'metal')                    # strap hinges
    bx(f,x0,x1,-d,.05,-.04,.03,CONC,'concrete','b')

def double_door(f,x,w=2.4):
    x0,x1,z1,d=x-w/2,x+w/2,2.2,.12
    reveal(f,x0,x1,.02,z1,d);casing(f,x0,x1,.02,z1,.11,False)
    q(f,x0,x1,.02,z1,-d,DOORC,'wood')
    for a,b,s in ((x0,x-.008,1),(x+.008,x1,-1)):
        for u,v,z,h in ((a+.03,a+.15,.06,2.16),(b-.15,b-.03,.06,2.16),(a+.15,b-.15,.06,.2),(a+.15,b-.15,2.02,2.16),(a+.15,b-.15,1.06,1.2)):
            bx(f,u,v,-d,-d+.028,z,h,BOARD,'wood')
        hx=a+.01 if s>0 else b-.6
        for z in (.35,1.75):bx(f,hx,hx+.59,-d+.03,-d+.045,z,z+.06,DARK,'metal')
    bx(f,x-.008,x+.008,-d,-d+.004,.02,z1,DARK,'wood')
    for s in (-.11,.08):bx(f,x+s,x+s+.03,-d+.06,-d+.09,.95,1.2,DARK,'metal','');bx(f,x+s,x+s+.03,-d,-d+.06,1.06,1.09,DARK,'metal')
    bx(f,x0,x1,-d,.05,-.04,.03,CONC,'concrete','b')

def lamp(f,x,z):
    bx(f,x-.05,x+.05,0,.04,z-.09,z+.11,DARK,'metal');bx(f,x-.06,x+.06,.04,.16,z-.07,z+.08,'#ded3ac','lit_glass','')
    bx(f,x-.09,x+.09,.02,.19,z+.08,z+.12,DARK,'metal','')

# doors and windows along each wall, x measured from the wall's left end seen from outside
SOUTH_WIN=[(1.7,2.6,.95,1.85),(11.6,12.5,.95,1.85)];MAIN=5.85;DOUBLE=9.1
NORTH_WIN=[(2.4,3.2,1.05,1.85),(8.6,9.4,1.05,1.85)]
WEST_WIN=[(2.95,3.85,1.0,1.9)];EAST_WIN=[(1.3,2.2,.95,1.85),(4.66,5.56,.95,1.85)];LOFT=(2.95,3.91,2.6,3.45)

def profile(p0,p1):
    """Underside of the roof along a wall."""
    L=math.dist(p0,p1);X={0.,L}
    if abs(p1[1]-p0[1])>.1:
        for v in (RV-HW,RV,RV+HW):X.add(abs(v-p0[1]))
    return [(x,roof_z(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L)-.05) for x in sorted(X)]

def wing(w,lod):
    C=[(WU0,WV0),(WU1,WV0),(WU1,WV1),(WU0,WV1)]
    for i,(name,color) in enumerate((('south',BOARD),('east',BOARD2),('north',BOARD2),('west',BOARD))):
        p0,p1=C[i],C[(i+1)%4]
        def side(f,L,name=name,color=color,p0=p0,p1=p1):
            top=profile(p0,p1)
            wins=dict(south=SOUTH_WIN,north=NORTH_WIN,west=WEST_WIN,east=EAST_WIN+[LOFT])[name]
            if lod:
                wall(f,L,top,[],color)
                for o in wins:q(f,*o,.03,GLASS if o!=LOFT else DOORC,'glass' if o!=LOFT else 'wood')
                if name=='south':q(f,MAIN-.5,MAIN+.5,0,2.13,.03,DOORC,'wood');q(f,DOUBLE-1.2,DOUBLE+1.2,0,2.2,.03,DOORC,'wood')
                return
            ops=list(wins)
            if name=='south':ops+=[(MAIN-.5,MAIN+.5,-.2,2.13),(DOUBLE-1.2,DOUBLE+1.2,-.2,2.2)]
            wall(f,L,top,ops,color)
            for o in wins:
                if o!=LOFT:window(f,*o)
            if name=='east':
                x0,x1,z0,z1=LOFT;reveal(f,x0,x1,z0,z1,.08);casing(f,x0,x1,z0,z1,.09);q(f,x0,x1,z0,z1,-.08,DOORC,'wood')
                for k in range(1,5):bx(f,x0+k*(x1-x0)/5-.004,x0+k*(x1-x0)/5+.004,-.08,-.07,z0,z1,DARK,'wood')
                for z in (z0+.12,z1-.18):bx(f,x0+.02,x0+.5,-.07,-.055,z,z+.05,DARK,'metal')
            if name=='south':
                for c,hw in ((MAIN,.5),(DOUBLE,1.2)):q(f,c-hw,c+hw,-.2,-.04,-.15,CONC,'concrete')
                man_door(f,MAIN);double_door(f,DOUBLE);lamp(f,MAIN+.9,1.85)
                for x in (.95,):                                                      # meter and its conduit
                    bx(f,x-.13,x+.13,0,.1,1.15,1.55,ALU,'metal');f.tube((x,-.1,1.38),(x,-.15,1.38),.07,n=8,slot='glass',color='#8fa0a8')
                    f.tube((x,-.05,1.55),(x,-.05,2.25),.022,n=6,slot='metal',color=ALU,caps=False)
            if name in('south','north'):                                              # sill board, corner boards
                gaps=[(MAIN-.62,MAIN+.62),(DOUBLE-1.32,DOUBLE+1.32)] if name=='south' else []
                a=0
                for g0,g1 in gaps+[(L,L)]:bx(f,a,g0,0,.03,-.05,.14,DOORC,'wood');a=g1
                z=top[0][1]
                for s in (0,L-.12):bx(f,s,s+.12,0,.03,.14,z-.04,TRIM,'wood')
        face(w,p0,p1,side)

    # the four true roof planes, with barge boards, eaves boards and soffits
    vs=[V0,RV-HW,RV,RV+HW,V1]
    for a,b in zip(vs,vs[1:]):
        up(w,[(U0,a,roof_z(U0,a)),(U1,a,roof_z(U1,a)),(U1,b,roof_z(U1,b)),(U0,b,roof_z(U0,b))],'roof_asphalt',ROOF)
        for u,s in ((U0,-1),(U1,1)):
            P=[(u,a,roof_z(u,a)-.17),(u,b,roof_z(u,b)-.17),(u,b,roof_z(u,b)),(u,a,roof_z(u,a))]
            w.poly(P if s>0 else P[::-1],'wood',TRIM)
            if not lod:
                i=u-s*(.3)
                Q=[(u,a,roof_z(u,a)-.17),(i,a,roof_z(i,a)-.17),(i,b,roof_z(i,b)-.17),(u,b,roof_z(u,b)-.17)]
                both(w,Q,'wood',TRIM)
    for v,s,wv in ((V0,-1,WV0),(V1,1,WV1)):
        P=[(U0,v,roof_z(U0,v)-.17),(U1,v,roof_z(U1,v)-.17),(U1,v,roof_z(U1,v)),(U0,v,roof_z(U0,v))]
        w.poly(P if s<0 else P[::-1],'wood',TRIM)
        if not lod:both(w,[(WU0,v,roof_z(WU0,v)-.17),(WU1,v,roof_z(WU1,v)-.17),(WU1,wv,roof_z(WU1,v)-.17),(WU0,wv,roof_z(WU0,v)-.17)],'wood',TRIM)

    # solar panels on the south slope: (distance below the ridge, from, to), first u, count, width
    for t0,t1,u0,n,wd in ((.3,1.25,.9,6,1.5),(1.75,3.3,.9,10,.95)):
        if lod:
            v0,v1,u1=RV-t1,RV-t0,u0+n*(wd+.14)-.14 if n==6 else u0+n*(wd+.03)-.03
            up(w,[(u0,v0,roof_z(u0,v0)+.09),(u1,v0,roof_z(u1,v0)+.09),(u1,v1,roof_z(u1,v1)+.09),(u0,v1,roof_z(u0,v1)+.09)],'glass',PANEL);continue
        gap=.14 if n==6 else .03
        for k in range(n):
            a=u0+k*(wd+gap);b=a+wd;v0,v1=RV-t1,RV-t0
            Q=lambda a,b,v0,v1,h:[(a,v0,roof_z(a,v0)+h),(b,v0,roof_z(b,v0)+h),(b,v1,roof_z(b,v1)+h),(a,v1,roof_z(a,v1)+h)]
            up(w,Q(a,b,v0,v1,.08),'metal',ALU);up(w,Q(a+.04,b-.04,v0+.035,v1-.035,.095),'glass',PANEL)
            E=Q(a,b,v0,v1,.08)
            for i in range(4):
                p,r=E[i],E[(i+1)%4];w.poly([(p[0],p[1],p[2]-.06),(r[0],r[1],r[2]-.06),r,p],'metal',DARK)
    if lod:return
    # ridge cap
    for v,h in ((RV-.16,-.16*SU),(RV+.16,-.16*SU)):
        up(w,[(U0,RV,roof_z(U0,RV)+.035),(U1,RV,roof_z(U1,RV)+.035),(U1,v,roof_z(U1,v)+.02),(U0,v,roof_z(U0,v)+.02)],'roof_asphalt',CAP)
    # the stack on the north slope
    x,y=3.6,RV+1.25;z=roof_z(x,y)
    w.box(x-.17,x+.17,y-.17,y+.17,z-.2,z+.42,'metal',DARK,'d');w.box(x-.25,x+.25,y-.25,y+.25,z+.42,z+.55,'metal','#cfcfca')
    # gutter on the south eave and a downpipe at the east end
    ze=roof_z(6,V0)-.075
    w.tube((U0+.1,V0-.06,ze),(U1-.1,V0-.06,ze),.048,n=8,slot='metal',color=ALU)
    w.tube((12.45,V0-.06,ze),(12.45,WV0-.06,ze-.3),.035,n=6,slot='metal',color=ALU,caps=False)
    w.tube((12.45,WV0-.06,ze-.3),(12.45,WV0-.06,.18),.035,n=6,slot='metal',color=ALU,caps=False)
    w.tube((12.45,WV0-.06,.18),(12.45,WV0-.4,.05),.035,n=6,slot='metal',color=ALU)
    # concrete apron before the doors
    for a,b,d in ((MAIN+WU0-.75,MAIN+WU0+.75,1.1),(DOUBLE+WU0-1.45,DOUBLE+WU0+1.45,1.5)):
        w.box(a,b,WV0-d,WV0-.03,-.18,.012,'concrete',CONC,'bd')

# ------------------------------------------------------------ footings of the lost long wing (ring coordinates)
GX=(-9,-6,-3,0,3);GY=(-17,-13,-9,-5,-1,3,7,11,14)
GZ=((-.49,-.43,-.29,-.34,-.33),(-.23,-.04,.05,-.11,-.12),(-.11,-.04,.16,-.09,-.09),(.03,0,.19,-.06,-.03),(.05,.02,.19,-.03,-.02),
    (-.09,.02,.04,.02,.05),(-.05,.04,.07,.14,.16),(-.06,.04,.09,.21,.27),(-.07,.05,.13,.27,.35))

def ground(x,y):
    return float(np.interp(y,GY,[np.interp(x,GX,row) for row in GZ]))

def strip(m,p0,p1,width,h,color):
    """A low concrete strip that follows the ground."""
    p0,p1=np.array(p0,float),np.array(p1,float);d=p1-p0;L=np.linalg.norm(d);d/=L;s=np.array([-d[1],d[0]])*width/2
    n=max(1,int(L/2.5));P=[p0+d*L*i/n for i in range(n+1)]
    V=lambda c,z:(float(c[0]),float(c[1]),z)
    for a,b in zip(P,P[1:]):
        za,zb=ground(*a),ground(*b)
        up(m,[V(a-s,za+h),V(b-s,zb+h),V(b+s,zb+h),V(a+s,za+h)],'concrete',color)
        m.poly([V(a-s,za-.12),V(b-s,zb-.12),V(b-s,zb+h),V(a-s,za+h)],'concrete',color)
        m.poly([V(b+s,zb-.12),V(a+s,za-.12),V(a+s,za+h),V(b+s,zb+h)],'concrete',color)
    za,zb=ground(*p0),ground(*p1)
    m.poly([V(p0+s,za-.12),V(p0-s,za-.12),V(p0-s,za+h),V(p0+s,za+h)],'concrete',color)
    m.poly([V(p1-s,zb-.12),V(p1+s,zb-.12),V(p1+s,zb+h),V(p1-s,zb+h)],'concrete',color)

def footings(m):
    X=lambda x0,y:(x0+.052*y,y)                                    # the old wing's axis leans a little
    for x0,a,b,wd,h,c in ((-6.9,-14.5,8.0,.3,.14,CONC2),(-5.4,-14.3,6.6,.65,.18,CONC),(-1.6,-14.3,6.6,.35,.22,CONC2),(.5,-14.3,6.4,.3,.14,CONC2)):
        strip(m,X(x0,a),X(x0,b),wd,h,c)
    strip(m,X(-7.0,-14.75),X(.7,-14.75),.35,.16,CONC2)             # south end
    strip(m,(-7.45,8.25),(1.7,8.25),.35,.2,CONC)                   # cross wall
    strip(m,(-7.45,11.95),(1.9,11.75),.3,.3,CONC)                  # the north foundation wall
    for x in (-7.3,-5.2,-3.0):strip(m,(x,8.45),(x+.19,11.75),.3,.24,CONC2)

def build(b,lod,m,pieces):
    w=Mesh();wing(w,lod);m.add(w,at=(*AT,0),yaw=YAW)
    if not lod:footings(m)
