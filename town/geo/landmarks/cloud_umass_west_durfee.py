"""Durfee Range: the Durfee Conservatory greenhouses, UMass Amherst (toa-10765). A tall central glass house with a low
wing to the west and one to the east, white metal frame, glass curved at the eaves, on a low concrete wall.

MEASURED (2015 public laser scan, upper envelope of the returns): ridge and eave heights and roof slopes of the three houses
 and of the two entrance porches. MEASURED (record): outline.
FOUND (UMass College of Natural Sciences, history of the Durfee Conservatory, part 8, and its renovation pages): built 1954
 by a greenhouse maker, aluminium alloy frame on a poured concrete foundation, one curved pane along the eaves, double-door
 entrances in the central house; interior photographs show benches and dense planting. MassGIS aerials 2019 to 2025: the
 same outline, white frame, closely spaced bars, some roof bays whitened.
INFERRED: bar spacing from the aerials; the porches as glazed lobbies with the doors.
MADE UP: every detail of the walls and doors (no photograph of the outside was found), the vents' positions, the green and
 brown tints in the lower panes that stand for planting and benches behind the opaque glass of the game, colours.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mesh import Mesh
from old_campus_common import turned

NAME='cloud_umass_west_durfee';IDS=['toa-10765'];SEAT={'toa-10765':-.33}
FR='#cfd2ce';FR2='#b9bdba';CONC='#a5a198';CAP='#bbb7ad';METAL='#8d9294'
GL=('#748a8f','#7d9296','#6c8288','#81959a');WHITE='#aab4b2'
LOW=('#566a5f','#5f7364','#4f6359','#65706a','#626760','#6b7d7c')
BASE=.85
#        u0      u1     vc   half  eave  curve-in, curve-top, ridge
WEST=(-24.27,-8.93, .12,3.70,1.45,.55,2.22,3.72)
MID =( -8.93, 8.77,-.03,5.88,2.60,.58,3.80,6.42)
EAST=(  8.77,24.25,-.19,3.66,1.92,.55,2.72,4.35)

def up(m,pts,slot,col,dirn):
    n=[0,0,0]
    for i in range(len(pts)):
        a,b=pts[i],pts[(i+1)%len(pts)]
        n[0]+=a[1]*b[2]-a[2]*b[1];n[1]+=a[2]*b[0]-a[0]*b[2];n[2]+=a[0]*b[1]-a[1]*b[0]
    m.poly(pts if sum(x*y for x,y in zip(n,dirn))>0 else pts[::-1],slot,col)

def profile(h,lod):
    """Right half, from the base to the ridge: (distance from the centre line, height)."""
    _,_,_,w,ze,ci,zc,zr=h;w-=.05;pts=[(w,BASE),(w,ze)];n=1 if lod else 4
    for i in range(1,n+1):
        t=i/n;a,b,c=(1-t)**2,2*t*(1-t),t*t
        pts.append((a*w+b*w+c*(w-ci),a*ze+b*(zc-.12)+c*zc))
    pts.append((0,zr));return pts

def height(p,d):
    d=abs(d)
    for (a,za),(b,zb) in zip(p[::-1],p[::-1][1:]):
        if a<=d<=b:return za+(zb-za)*(d-a)/(b-a) if b>a else max(za,zb)
    return p[1][1]

def house(m,h,lod,wi):
    u0,u1,vc,w=h[:4];p=profile(h,lod)
    n=1 if lod else round((u1-u0)/.74);du=(u1-u0)/n
    for s in (-1,1):
        for k,((d0,z0),(d1,z1)) in enumerate(zip(p,p[1:])):
            out=(0,s*(z1-z0),d0-d1);L=math.hypot(z1-z0,d0-d1);ny,nz=s*(z1-z0)/L,(d0-d1)/L
            roof=k==len(p)-2;cuts=[0,1] if lod or not roof else [0,.34,.67,1]
            for i in range(n):
                a,b=u0+i*du,u0+(i+1)*du;r=(i*7+k*3+(s>0)*5+wi*11)
                col=GL[r%4]
                if roof and s>0 and wi==0 and 3<=i<=8:col=WHITE
                if lod:col=GL[1] if k else LOW[0]
                for t0,t1 in zip(cuts,cuts[1:]):
                    A,B=(d0+(d1-d0)*t0,z0+(z1-z0)*t0),(d0+(d1-d0)*t1,z0+(z1-z0)*t1)
                    if k==0 and not lod:                           # planting seen dimly in the lower part of the wall panes
                        cut=A[1]+(B[1]-A[1])*(.3,.55,.42,.72,.36,.62,.48)[(i*3+wi+(s>0))%7]
                        up(m,[(a,vc+s*A[0],A[1]),(b,vc+s*A[0],A[1]),(b,vc+s*A[0],cut),(a,vc+s*A[0],cut)],'glass',LOW[r%len(LOW)],out)
                        up(m,[(a,vc+s*A[0],cut),(b,vc+s*A[0],cut),(b,vc+s*B[0],B[1]),(a,vc+s*B[0],B[1])],'glass',col,out)
                    else:up(m,[(a,vc+s*A[0],A[1]),(b,vc+s*A[0],A[1]),(b,vc+s*B[0],B[1]),(a,vc+s*B[0],B[1])],'glass',col,out)
            if lod:continue
            for i in range(n+1):                                   # glazing bars, a rib every fifth
                x=min(max(u0+i*du,u0+.035),u1-.035);rib=i%5==0;hw,t=(.045,.07) if rib else (.022,.04)
                A,B=(vc+s*d0,z0),(vc+s*d1,z1);Ao=(A[0]+ny*t,A[1]+nz*t);Bo=(B[0]+ny*t,B[1]+nz*t)
                up(m,[(x-hw,*Ao),(x+hw,*Ao),(x+hw,*Bo),(x-hw,*Bo)],'paint',FR,out)
                for e in (-1,1):up(m,[(x+e*hw,*A),(x+e*hw,*Ao),(x+e*hw,*Bo),(x+e*hw,*B)],'paint',FR2,(e,0,0))
        if lod:continue
        # purlins along the house
        d0,z0=p[-2];marks=[(p[1],.05),(p[-2],.05),((d0*.66,z0+(p[-1][1]-z0)*.34),.028),((d0*.33,z0+(p[-1][1]-z0)*.67),.028),((p[0][0],(BASE+p[1][1])/2),.022)]
        for (d,z),r in marks:m.tube((u0+.02,vc+s*(d+.025),z+.02),(u1-.02,vc+s*(d+.025),z+.02),r,n=4,slot='paint',color=FR,caps=False)
    zr=p[-1][1]
    m.box(u0,u1,vc-.11,vc+.11,zr-.03,zr+.07,'metal',METAL,'d' if lod else '')
    if lod:return
    d0,z0=p[-2];sl=(zr-z0)/d0
    for s in (-1,1):                                               # hinged ridge vents, some a little open
        x=u0+1.0+(0 if s<0 else 1.6)
        while x+2.2<u1-.6:
            lift=.14 if (int(x)+wi)%3 else .05;A=(vc+s*.12,zr+.05);B=(vc+s*.72,zr-.72*sl+.07+lift)
            up(m,[(x,*A),(x+2.2,*A),(x+2.2,*B),(x,*B)],'glass',GL[3],(0,s*sl,1))
            for xx in (x,x+.73,x+1.47,x+2.2):m.tube((xx,A[0],A[1]+.015),(xx,B[0],B[1]+.015),.022,n=4,slot='paint',color=FR,caps=False)
            m.tube((x,B[0],B[1]+.015),(x+2.2,B[0],B[1]+.015),.032,n=4,slot='paint',color=FR,caps=False)
            x+=3.4

def gable(m,h,lod,u,sign,wi,band):
    """Glazed end wall at u, facing sign along u."""
    _,_,vc,w=h[:4];p=profile(h,lod);half=p[0][0]
    ring=[(-d,z) for d,z in p]+[(d,z) for d,z in p[::-1][1:]]
    u-=sign*.05
    if lod:
        up(m,[(u,vc+d,z) for d,z in ring],'glass',GL[0],(sign,0,0));return
    n=round(2*half/.74);cuts=[-half+2*half*i/n for i in range(n+1)]
    for i,(a,b) in enumerate(zip(cuts,cuts[1:])):
        mids=[d for d,z in ring[1:-1] if a<d<b]
        zm=(1.25,1.6,1.4,1.85,1.3)[(i*3+wi)%5]
        up(m,[(u,vc+a,BASE),(u,vc+b,BASE),(u,vc+b,zm),(u,vc+a,zm)],'glass',LOW[(i*5+wi)%len(LOW)],(sign,0,0))
        top=[(a,height(p,a))]+[(d,height(p,d)) for d in mids]+[(b,height(p,b))]
        pts=[(u,vc+a,zm),(u,vc+b,zm)]+[(u,vc+d,max(z,zm+.01)) for d,z in top[::-1]]
        up(m,pts,'glass',GL[(i+wi)%4],(sign,0,0))
    f=u+sign*.04
    for i,a in enumerate(cuts[1:-1],1):
        m.box(u,f,vc+a-.025,vc+a+.025,BASE,height(p,a)-.04,'paint',FR,'l' if sign>0 else 'r')
    for z,dp,t in ((2.0,.052,.035),(1.4,.046,.02)):m.box(u,u+sign*dp,vc-half+.04,vc+half-.04,z-t,z+t,'paint',FR,'l' if sign>0 else 'r')
    f=u+sign*.09                                                   # white end frame following the roof
    for (a,za),(b,zb) in zip(ring,ring[1:]):
        ina,inb=(a*(1-band/max(half,.1)),za-band*.4),(b*(1-band/max(half,.1)),zb-band*.4)
        if abs(a-b)<.02:ina=(a-math.copysign(band*.6,a),za);inb=(b-math.copysign(band*.6,b),zb)
        up(m,[(f,vc+a,za+.02),(f,vc+b,zb+.02),(f,vc+inb[0],inb[1]),(f,vc+ina[0],ina[1])],'paint',FR,(sign,0,0))
        oa,ob=(a+math.copysign(.025,a) if a else 0),(b+math.copysign(.025,b) if b else 0)
        up(m,[(u,vc+oa,za+.02),(u,vc+ob,zb+.02),(f,vc+ob,zb+.02),(f,vc+oa,za+.02)],'paint',FR2,(0,(a+b),1))

def base(m,x0,x1,y0,y1,z=BASE):
    m.box(x0,x1,y0,y1,-.8,z-.08,'concrete',CONC,'d')
    m.box(x0-.03,x1+.03,y0-.03,y1+.03,z-.08,z,'concrete',CAP,'d')

def walls(m):
    for h,ends in ((WEST,(True,False)),(MID,(True,True)),(EAST,(False,True))):
        u0,u1,vc,w=h[:4];a=u0+(.03 if ends[0] else 0);b=u1-(.03 if ends[1] else 0)
        for s in (-1,1):base(m,a+.2,b-.2,*sorted((vc+s*(w-.23),vc+s*(w-.03))))
        for e,x in zip(ends,(a,b)):
            if e:base(m,*sorted((x,x+(.2 if x==a else -.2))),vc-w+.03,vc+w-.03)

def porch(m,lod,u0,u1,y_in,y_out,floor,top):
    s=1 if y_out>y_in else -1;f=y_out-s*.14;uc=(u0+u1)/2
    m.box(u0,u1,y_in,y_out-s*.02,-.8,floor,'concrete',CONC,'d')
    for x,e in ((u0+.06,-1),(u1-.06,1)):                           # glazed sides
        up(m,[(x,y_in,floor),(x,f,floor),(x,f,top-.18),(x,y_in,top-.18)],'glass',GL[2],(e,0,0))
        if lod:continue
        for k in range(1,4):
            y=y_in+(f-y_in)*k/4;m.box(x-.035,x+.035,y-.03,y+.03,floor,top-.18,'paint',FR,'du')
        for z in (floor+.06,floor+.95):m.box(x-.045,x+.045,min(y_in,f),max(y_in,f),z-.06,z+.06,'paint',FR,'d')
    m.box(u0-.02,u1+.02,min(y_in,y_out),max(y_in,y_out),top-.18,top,'metal',FR,'')
    zt=top-.18
    if lod:
        up(m,[(u0,f,floor),(u1,f,floor),(u1,f,zt),(u0,f,zt)],'glass',GL[0],(0,s,0));return
    def q(x0,x1,z0,z1,d,col,slot='paint'):
        y=f+s*d;up(m,[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],slot,col,(0,s,0))
    def bx(x0,x1,z0,z1,d0,d1,col,slot='paint'):
        m.box(x0,x1,*sorted((f+s*d0,f+s*d1)),z0,z1,slot,col,'')
    for x in (u0+.08,uc-.82,uc+.82,u1-.08):bx(x-.07,x+.07,floor,zt,-.08,.09,FR)
    head=min(floor+2.1,zt-.05)
    bx(uc-.75,uc+.75,head,zt,-.06,.07,FR)
    for a,b in ((u0+.15,uc-.89),(uc+.89,u1-.15)):
        if b-a>.05:q(a,b,floor,zt,-.02,GL[1],'glass')
    for e in (-1,1):
        a,b=sorted((uc+e*.012,uc+e*.75));q(a,b,floor+.02,head,-.02,'#5c6f73','glass')
        for x0,x1,z0,z1 in ((a,a+.09,floor+.02,head),(b-.09,b,floor+.02,head),(a+.09,b-.09,head-.11,head),(a+.09,b-.09,floor+.02,floor+.32),(a+.09,b-.09,floor+1.0,floor+1.1)):
            bx(x0,x1,z0,z1,-.015,.035,FR2)
        hx=uc+e*.13;bx(hx-.018,hx+.018,floor+.95,floor+1.25,.075,.11,'#585c5e','metal')
        for z in (floor+.97,floor+1.2):bx(hx-.015,hx+.015,z,z+.03,.035,.075,'#585c5e','metal')
    lx=uc+1.02;bx(lx-.08,lx+.08,floor+1.7,floor+1.93,.09,.2,'#e6ddb6','lit_glass');bx(lx-.11,lx+.11,floor+1.93,floor+1.99,.09,.23,'#33373a','metal')

def draw(m,b,lod,pieces):
    for wi,h in enumerate((WEST,MID,EAST)):house(m,h,lod,wi)
    gable(m,WEST,lod,WEST[0],-1,1,.16)
    gable(m,EAST,lod,EAST[1],1,2,.16)
    gable(m,MID,lod,MID[0],-1,3,.3)
    gable(m,MID,lod,MID[1],1,4,.3)
    walls(m)
    porch(m,lod,-1.29,1.40,5.80,8.60,.42,2.68)
    porch(m,lod,-1.41,1.17,-5.86,-8.28,0.0,2.3)

draw.angle=2.0
build=turned(draw)
