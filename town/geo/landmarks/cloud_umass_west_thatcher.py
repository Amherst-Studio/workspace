"""Thatcher House (Thatcher Hall), UMass Amherst, toa-3537: a long brick residence hall of the Northeast area with a gambrel roof.

MEASURED (2015 public laser scan): slate gambrel roof, ridge 14.3 m, break at 13.55 m, chimneys in pairs on the gable ends, cross
 roofs of the pavilions near both ends on both long sides, ground about 0.
MEASURED (record): outline.
FOUND (umass.edu/living residence directory, Northeast area page, photograph of the south end and west side, camera fitted to the
 scan): red brick, rusticated brick strips at the corners and pavilion edges, brick courses, cream cornice with blocks, pediments
 with a pair of windows and two round ones, pavilion windows with a triple in the middle, column porch with arched hood and iron
 rails at the south pavilion, dormers, the south end with arched door, round window, balcony window with round head, attic window,
 two round windows, half-oval louvre, parapet between the chimneys, stone by the corner, low black rail.
INFERRED (MassGIS 2021 aerial and the photograph of Johnson Hall, the same design): the north end, the second porch on the west,
 the count of the dormers and of the windows in the middle run.
MADE UP: the east side door and its flat hood, basement openings, lamps.

This file also holds the parts of the pair (Johnson House imports them). They are drawn in Thatcher's frame: u east across the bar,
 v north along it, z of Thatcher's scan; Johnson is the same drawing turned a quarter and raised. Wall frame: x along the wall,
 -y outward, z up.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_west_northeast_common import *
from cloud_umass_west_northeast_common import face,q,bx,shade,Mesh,up,pair,turned

BRICK='#9a574b';QUOIN='#904d43';LINTEL='#ab6455';CREAM='#ded8c4';CREAM2='#cec8b5';STONE='#c2bcae';SLATE='#6b7074';SLATE2='#62676c'
LEAD='#7b848b';DARK='#3a3f44';PIPE='#4d4f50';IRON='#232527'

HW,PF=6.55,6.9                              # half width of the bar and of its two pairs of pavilions
VE=26.86                                    # gable ends
VP0,VP1=11.3,22.8;VC=(VP0+VP1)/2;PH=(VP1-VP0)/2
ZW,ZB,ZR,UB=10.45,13.55,14.28,3.5           # lower roof at the wall face, its break, ridge
SL=(ZB-ZW)/(HW-UB);OV=.45;ZE=ZW-OV*SL
ZP=13.65;PS=(ZP-10.0)/(PH+.4)               # pediment ridge and slope
ZC=9.95                                     # top of the cornice
FLOORS=((1.72,3.85),(4.95,6.85),(7.75,9.2))
RUN=(1.05,3.2,5.35,7.5,9.65);DORMERS=(1.3,3.9,6.5,9.1,24.7)

def round_window(f,x,z,r,lod,keys=True,d=.03,n=12):
    P=lambda R,i:(x+R*math.cos(2*math.pi*i/n),z+R*math.sin(2*math.pi*i/n))
    f.poly([(a,-d,b) for a,b in (P(r,i) for i in range(n))],'glass','#323f47')
    for i in range(n):
        a,b,c,e=P(r,i),P(r+.12,i),P(r+.12,i+1),P(r,i+1)
        f.poly([(a[0],-d-.04,a[1]),(b[0],-d-.04,b[1]),(c[0],-d-.04,c[1]),(e[0],-d-.04,e[1])],'paint',CREAM)
    if lod:return
    for k in range(4):
        t=math.pi/4*k;ux,uz=math.cos(t),math.sin(t);px,pz=-uz*.015,ux*.015
        f.poly([(x-ux*r+px,-d-.008-.002*k,z-uz*r+pz),(x-ux*r-px,-d-.008-.002*k,z-uz*r-pz),(x+ux*r-px,-d-.008-.002*k,z+uz*r-pz),(x+ux*r+px,-d-.008-.002*k,z+uz*r+pz)],'paint',CREAM)
    if keys:
        for dx,dz,w,h in ((0,1,.09,.14),(0,-1,.09,.14),(1,0,.14,.09),(-1,0,.14,.09)):
            cx,cz=x+dx*(r+.22),z+dz*(r+.22);q(f,cx-w,cx+w,cz-h,cz+h,.03,STONE,'stone')

def louvre(f,x,z,rx,rz,lod):
    """Low half-oval vent: dark slats in a cream frame."""
    n=4 if lod else 10;P=lambda g,i:(x+(rx+g)*math.cos(math.pi*i/n),z+(rz+g)*math.sin(math.pi*i/n))
    f.poly([(a,-.02,b) for a,b in (P(0,i) for i in range(n+1))],'metal',DARK)
    for i in range(n):
        a,b,c,e=P(0,i),P(.13,i),P(.13,i+1),P(0,i+1)
        f.poly([(a[0],-.06,a[1]),(b[0],-.06,b[1]),(c[0],-.06,c[1]),(e[0],-.06,e[1])],'paint',CREAM)
    q(f,x-rx-.13,x+rx+.13,z-.12,z,.07,CREAM,'paint')
    if not lod:
        for k in (1,2,3):
            t=z+rz*k/4;w=rx*math.sqrt(1-(k/4)**2)-.04;q(f,x-w,x+w,t-.025,t+.025,.035,'#5c6064','metal')

def quoins(f,x0,x1,z0,z1,left):
    """Rusticated brick strip from x0 to x1: long and short blocks in turn; left = it hangs on its left edge."""
    z=z0;k=0
    while z+.44<z1:
        w=x1-x0 if k%2==0 else (x1-x0)*.72
        a,b=(x0,x0+w) if left else (x1-w,x1)
        bx(f,a,b,0,.07,z,z+.44,QUOIN,'brick','b');z+=.6;k+=1

def modillions(f,x0,x1,lod,d=0):
    if lod:return
    n=max(1,int((x1-x0)/.55));s=(x1-x0)/n
    for i in range(n):
        x=x0+s*(i+.5);bx(f,x-.07,x+.07,d+.08,d+.34,ZC-.26,ZC-.13,CREAM,'paint','bu')

def cornice(f,x0,x1,lod,d=0,mod=True,z=ZC):
    """Cream cornice between x0 and x1, d out from the wall."""
    if lod:q(f,x0,x1,z-.45,z,d+.3,CREAM,'paint');return
    bx(f,x0,x1,d,d+.08,z-.46,z-.26,CREAM,'paint','b');bx(f,x0,x1,d,d+.38,z-.13,z-.02,CREAM,'paint','b')
    bx(f,x0,x1,d,d+.44,z-.02,z+.05,LEAD,'metal','b')
    if mod:
        n=max(1,int((x1-x0)/.55));s=(x1-x0)/n
        for i in range(n):
            x=x0+s*(i+.5);bx(f,x-.07,x+.07,d+.08,d+.34,z-.26,z-.13,CREAM,'paint','bu')

def portico(f,x,zd,gz,lod,columns=True):
    """Doorway on the lawn side: two columns, entablature, arched hood, cream door with fanlight, stoop with iron rails."""
    zt=zd+2.95
    if lod:
        bx(f,x-1.5,x+1.5,0,1.1,zt,zt+.45,CREAM,'paint','b');q(f,x-1.25,x+1.25,zd,zt,.03,CREAM,'paint');q(f,x-.55,x+.55,zd,zd+2.13,.04,'#cfc59c','glass');return
    for s in (-1,1):
        bx(f,x+s*1.2-.16,x+s*1.2+.16,0,.07,zd,zt,CREAM,'paint','b')                     # pilaster on the wall
        cx=x+s*1.2
        bx(f,cx-.2,cx+.2,.72,1.12,zd,zd+.16,STONE,'stone','')
        f.tube((cx,-.92,zd+.16),(cx,-.92,zt-.14),.14,.115,n=10,slot='paint',color=CREAM,caps=False)
        bx(f,cx-.18,cx+.18,.74,1.1,zt-.14,zt,CREAM,'paint','')
        bx(f,x+s*.78-.09,x+s*.78+.09,0,.05,zd,zt-.1,CREAM2,'paint','b')
    bx(f,x-1.45,x+1.45,0,1.14,zt,zt+.3,CREAM,'paint','b');bx(f,x-1.56,x+1.56,0,1.26,zt+.3,zt+.42,CREAM2,'paint','b')
    n=8;A=[(x+1.3*math.cos(math.pi*(1-i/n)),zt+.42+.7*math.sin(math.pi*(1-i/n))) for i in range(n+1)]
    f.poly([(a,-1.16,b) for a,b in A][::-1],'paint',CREAM)
    for (a,za),(b,zb) in zip(A,A[1:]):f.poly([(a,-1.26,za+.07),(b,-1.26,zb+.07),(b,0,zb+.07),(a,0,za+.07)],'roof_seam',LEAD)
    for (a,za),(b,zb) in zip(A,A[1:]):f.poly([(a,-1.26,za-.02),(b,-1.26,zb-.02),(b,-1.26,zb+.07),(a,-1.26,za+.07)],'paint',CREAM2)
    door_set(f,x,zd)
    stoop(f,x,3.4,1.5,zd,gz)

def door_set(f,x,zd,leaf='#d3c89d',fan=True,w=1.1):
    """Door 2.1 m high on the wall face with frame, lights, handle and a fanlight."""
    a,b=x-w/2,x+w/2
    q(f,a,b,zd,zd+2.13,.012,'#1c2023','glass')
    for c,e,g,h in ((a+.01,a+.16,zd+.02,zd+2.11),(b-.16,b-.01,zd+.02,zd+2.11),(a+.16,b-.16,zd+.02,zd+.95),(a+.16,b-.16,zd+1.93,zd+2.11)):q(f,c,e,g,h,.04,leaf,'paint')
    q(f,a+.16,b-.16,zd+.95,zd+1.93,.022,'#3c4b54','glass')
    for i in (1,2):t=a+.16+(w-.32)*i/3;q(f,t-.014,t+.014,zd+.95,zd+1.93,.032,leaf,'paint')
    for i in (1,2,3):t=zd+.95+.98*i/4;q(f,a+.16,b-.16,t-.014,t+.014,.036,leaf,'paint')
    q(f,a+.28,b-.28,zd+.22,zd+.72,.05,shade(leaf,.9),'paint')
    bx(f,b-.13,b-.09,.04,.11,zd+.95,zd+1.22,'#b09a5e','metal','b')
    for c,e,g,h in ((a-.13,a,zd,zd+2.17),(b,b+.13,zd,zd+2.17),(a,b,zd+2.13,zd+2.21)):q(f,c,e,g,h,.05,CREAM,'paint')
    if fan:
        r=w/2;n=8;P=lambda R,i:(x+R*math.cos(math.pi*i/n),zd+2.22+R*math.sin(math.pi*i/n)*.75)
        f.poly([(p,-.03,t) for p,t in (P(r,i) for i in range(n+1))],'glass','#33424b')
        for i in range(n):
            a_,b_,c,e=P(r,i),P(r+.12,i),P(r+.12,i+1),P(r,i+1)
            f.poly([(a_[0],-.06,a_[1]),(b_[0],-.06,b_[1]),(c[0],-.06,c[1]),(e[0],-.06,e[1])],'paint',CREAM)
        for i in (2,4,6):
            p=P(r*.97,i);ux,uz=p[0]-x,p[1]-zd-2.22;l=math.hypot(ux,uz);px,pz=-uz/l*.014,ux/l*.014
            f.poly([(x+px,-.045,zd+2.22+pz),(x-px,-.045,zd+2.22-pz),(p[0]-px,-.045,p[1]-pz),(p[0]+px,-.045,p[1]+pz)],'paint',CREAM)

def stoop(f,x,w,d0,zd,gz,cap=2.6):
    """Landing d0 deep at threshold height zd, steps down to the ground, iron rails."""
    low=max(gz-.8,zd-cap);n=max(1,round((zd-gz)/.17));h=(zd-gz)/n
    bx(f,x-w/2,x+w/2,0,d0,low,zd-.02,'#a5a095','concrete','bd')
    for i in range(1,n):bx(f,x-w/2+.2,x+w/2-.2,d0+(i-1)*.29,d0+i*.29,low,zd-i*h,STONE if i%2 else '#aaa498','concrete','bd')
    d1=d0+max(0,n-1)*.29
    for s in (-1,1):
        t=x+s*(w/2-.25)
        rails(f,[(t,d0-.04,zd-.02),(t,d1,gz+h)],.95,1.4,.022)

def long_wall(m,lod,g,p0,p1,cols,doors=(),extra=None,basement=True,top=ZW,blocked=(),nobelt=()):
    """nobelt = [(x0, x1)] where the brick courses stop, so that they do not run into a corner strip."""
    """One wall from p0 to p1; cols = [(x, width, floors)]; doors = [(x, width)] mark where no window goes: (x, w, z0, z1)."""
    L=math.dist(p0,p1)
    def gz(x):x=min(L,max(0,x));return g(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L)
    ops=[]
    def free(x,w,a,b):return not any(abs(x-d[0])<(w+d[1])/2+.15 and a<d[3] and b>d[2] for d in blocked)
    for x,w,floors in cols:
        for r in floors:
            a,b=FLOORS[r]
            if a>gz(x)+.15 and free(x,w,a,b):ops.append(W(x,a,b,w))
        if basement and w<1.5:
            if gz(x)<.02 and free(x,w,.15,.8):ops.append(W(x,.15,.8,.9))
            if gz(x)<-1.75 and free(x,w,-1.6,-.25):ops.append(W(x,-1.6,-.25,w))
    ops+=[W(x,a,b,w,door=True) for x,w,a,b in doors]
    def fn(f,L):
        low=min(gz(L*i/12) for i in range(13))-.75
        wall(f,L,low,top,BRICK,ops,lod)
        if not lod:
            for o in ops:
                if not o.get('door') and o['z0']>1:q(f,o['x0']-.13,o['x1']+.13,o['z1']+.092,o['z1']+.33,.008,LINTEL,'brick')
            stop=[o for o in ops]+[W(d[0],0,99,d[1]) for d in blocked if d[2]<1.2]
            belt(f,L,stop,.98,1.14,.08,shade(BRICK,1.08))
            ops_=ops+[W((a+b)/2,0,99,b-a-.26) for a,b in nobelt]
            for z in (4.3,7.15):belt(f,L,ops_,z,z+.14,.035,shade(BRICK,1.1));belt(f,L,ops_,z+.14,z+.18,.045,'#a89a8c','stone')
        if extra:extra(f,L,gz)
        for i,(x,y,z) in enumerate(f.v):f.v[i]=(x,y,max(z,gz(x)-.75))
    face(m,p0,p1,fn)

def end_wall(m,lod,g,sign,fancy,door_ground):
    """Gable end: sign -1 south, +1 north. fancy = the arched door, round window and balcony window seen on Thatcher's south end."""
    p0,p1=((-HW,-VE),(HW,-VE)) if sign<0 else ((HW,VE),(-HW,VE));L=2*HW;c=HW
    gm=g(0,sign*VE);zd=door_ground if door_ground is not None else gm+.08
    cols=[(c-4.72,1.05,(0,1,2)),(c+4.72,1.05,(0,1,2))]+([] if fancy else [(c,1.05,(1,2))])
    block=[(c,1.3,zd-.3,zd+3.2)]+([(c,2.7,3.2,9.4)] if fancy else [])
    def extra(f,L,gz):
        # gable above the eaves: slopes, then the parapet between the chimneys
        P=[(0,ZW),(L,ZW),(c+UB,ZB),(c+UB,14.55),(c-UB,14.55),(c-UB,ZB)]
        f.poly([(x,0,z) for x,z in P],'brick',BRICK);f.poly([(x,.3,z) for x,z in P][::-1],'brick',BRICK)      # and its back above the roof
        f.poly([(c-UB,0,14.55),(c+UB,0,14.55),(c+UB,.3,14.55),(c-UB,.3,14.55)],'stone',STONE)
        flat=[W(c,9.98,11.6,1.0)]
        for o in flat:                                              # the attic window sits on the gable face
            q(f,o['x0'],o['x1'],o['z0'],o['z1'],.004,'#2b3940','glass')
            if not lod:pair(f,o['x0'],o['x1'],o['z0'],o['z1'],.024,1)
            for a,b,cc,e in ((o['x0']-.1,o['x0'],o['z0'],o['z1']),(o['x1'],o['x1']+.1,o['z0'],o['z1']),(o['x0']-.1,o['x1']+.1,o['z1'],o['z1']+.1),(o['x0']-.1,o['x1']+.1,o['z0']-.1,o['z0'])):q(f,a,b,cc,e,.035,CREAM,'paint')
        for s in (-1,1):round_window(f,c+s*3.75,11.05,.45,lod)
        louvre(f,c,13.25,.8,.48,lod)
        bx(f,c-UB+2.3,c+UB-2.3,0,.1,14.55,14.68,DARK,'metal','')
        # raking cornice up to the chimneys, and its short returns at the eaves
        for s in (-1,1):
            x0,z0=c+s*(HW+OV),ZE;x1,z1=c+s*UB,ZB+.02
            front=[(x0,-.3,z0-.3),(x1,-.3,z1-.3),(x1,-.3,z1+.06),(x0,-.3,z0+.06)]
            f.poly(front if s<0 else front[::-1],'paint',CREAM)
            if not lod:
                for a,b,col,sl in (((-.3,-.3),(0,-.3),CREAM2,'paint'),((-.34,.06),(0,.06),LEAD,'metal')):
                    pts=[(x0,a[0],z0+a[1]),(x0,b[0],z0+b[1]),(x1,b[0],z1+b[1]),(x1,a[0],z1+a[1])]
                    f.poly(pts if (s<0)==(sl=='paint') else pts[::-1],sl,col)
            u,v=sorted((x0,x0-s*1.0));cornice(f,u,v,lod,0,False)
            if lod:continue
            quoins(f,0 if s<0 else L-.68,.68 if s<0 else L,1.16,ZC-.45,s<0)
        if fancy:
            if lod:q(f,c-1.1,c+1.1,4.7,9.0,.05,CREAM,'paint')
            else:
                # balcony on two brackets, window in a frame with pilasters and a round head
                bx(f,c-1.45,c+1.45,0,.55,4.72,4.95,CREAM,'paint','b');bx(f,c-1.3,c+1.3,0,.45,4.95,5.15,CREAM2,'paint','b')
                for s in (-1,1):bx(f,c+s*.95-.12,c+s*.95+.12,0,.4,4.2,4.72,CREAM,'paint','bu')
                q(f,c-.55,c+.55,5.3,7.85,.02,'#2b3940','glass');pair(f,c-.55,c+.55,5.3,7.85,.035,3)
                for s in (-1,1):
                    bx(f,c+s*.74-.16,c+s*.74+.16,0,.14,5.15,7.82,CREAM,'paint','b');bx(f,c+s*.74-.2,c+s*.74+.2,0,.18,7.82,8.0,CREAM2,'paint','b')
                bx(f,c-1.0,c+1.0,0,.2,8.0,8.3,CREAM,'paint','b');bx(f,c-1.08,c+1.08,0,.3,8.3,8.42,CREAM2,'paint','b')
                A=[(c+.95*math.cos(math.pi*(1-i/8)),8.42+.55*math.sin(math.pi*(1-i/8))) for i in range(9)]
                f.poly([(a,-.12,b) for a,b in A],'paint',CREAM)
                for (a,za),(b,zb) in zip(A,A[1:]):
                    f.poly([(a,-.26,za-.04),(b,-.26,zb-.04),(b,-.26,zb+.08),(a,-.26,za+.08)],'paint',CREAM2)
                    f.poly([(a,-.26,za+.08),(b,-.26,zb+.08),(b,0,zb+.08),(a,0,za+.08)],'metal',LEAD)
                round_window(f,c,3.84,.42,lod,False)
                door_set(f,c,zd);bx(f,c+1.0,c+1.35,0,.2,zd+1.9,zd+2.1,'#8d9092','metal','b')
        elif not lod:
            door_set(f,c,zd,'#4c4a47',False,1.5);q(f,c-.014,c+.014,zd,zd+2.11,.055,'#26282a','metal');q(f,c-.75,c+.75,zd+2.21,zd+3.0,.03,'#33424b','glass')
            for i in range(1,6):t=c-.75+1.5*i/6;q(f,t-.015,t+.015,zd+2.21,zd+3.0,.042,CREAM,'paint')
            for a,b,cc,e in ((c-.88,c-.75,zd+2.21,zd+3.1),(c+.75,c+.88,zd+2.21,zd+3.1),(c-.75,c+.75,zd+3.0,zd+3.1)):q(f,a,b,cc,e,.05,CREAM,'paint')
            lamp(f,c-1.35,zd+1.9)
        if fancy and not lod:
            bx(f,.95,2.05,0,.1,gz(1.5)+.02,gz(1.5)+.62,STONE,'stone','b')              # the date stone by the corner
            rails(f,[(L-3.3,.5,gz(L-3.3)),(L-1.2,.5,gz(L-1.2))],1.0,.7,.022)
        if not lod:stoop(f,c,1.9,.9,zd,min(gz(c),zd-.02),1.5)
    long_wall(m,lod,g,p0,p1,cols,extra=extra,top=ZW,blocked=block,basement=False,nobelt=[(0,.7),(L-.7,L)])

def chimneys(m,lod):
    for sv in (-1,1):
        for su in (-1,1):
            u0,u1=sorted((su*1.2,su*UB));v0,v1=sorted((sv*(VE+.02),sv*(VE-1.3)))
            m.box(u0,u1,v0,v1,13.4,16.2,'brick',BRICK,'d')
            m.box(u0-.08,u1+.08,v0-.08,v1+.08,16.2,16.36,'brick',QUOIN,'')
            m.box(u0-.02,u1+.02,v0-.02,v1+.02,16.36,16.46,'metal',DARK,'d')

def roofs(m,lod):
    V=VE-.02
    for s in (-1,1):
        col=SLATE if s<0 else SLATE2
        up(m,[(s*(HW+OV),-V,ZE),(s*(HW+OV),V,ZE),(s*UB,V,ZB),(s*UB,-V,ZB)],'roof_slate',col)
        up(m,[(s*UB,-V+.3,ZB),(s*UB,V-.3,ZB),(0,V-.3,ZR),(0,-V+.3,ZR)],'roof_slate',col)
    if not lod:
        m.tube((0,-V+.3,ZR+.02),(0,V-.3,ZR+.02),.08,n=5,slot='metal',color=LEAD)
        for s in (-1,1):m.tube((s*UB,-V+.1,ZB+.03),(s*UB,V-.1,ZB+.03),.06,n=4,slot='metal',color=LEAD)
    # pediment roofs over the four pavilions
    ze=10.0;F=PF+.45;um=HW+OV-(ze-ZE)/SL;ub=UB;uc=(ZR-ZP)/((ZR-ZB)/UB)
    for su in (-1,1):
        for sv in (-1,1):
            c=sv*VC;db=(ZP-ZB)/PS
            for e in (-1,1):
                pts=[(su*F,c+e*(PH+.4),ze),(su*um,c+e*(PH+.4),ze),(su*ub,c+e*db,ZB),(su*uc,c,ZP),(su*F,c,ZP)]
                up(m,pts,'roof_slate',SLATE2 if e<0 else SLATE)
            if not lod:m.tube((su*F,c,ZP+.03),(su*uc,c,ZP+.03),.06,n=4,slot='metal',color=LEAD)

def dormer(m,lod,su,v):
    z0,z1,w=11.0,12.62,.62;uf=UB+(ZB-z0)/SL+.02;ub=UB+(ZB-z1-.12)/SL
    def fn(f,L):
        x=w
        q(f,0,2*w,z0,z1,0,CREAM,'paint')
        q(f,.14,2*w-.14,z0+.18,z1-.18,.004,'#2b3940','glass')
        if not lod:
            pair(f,.14,2*w-.14,z0+.18,z1-.18,.024,int(abs(v*7)))
            bx(f,.04,2*w-.04,0,.08,z0+.08,z0+.18,CREAM2,'paint','b')
        D=uf-ub
        for x0,s in ((0,-1),(2*w,1)):
            pts=[(x0,0,z0),(x0,0,z1),(x0,D,z1)]
            f.poly(pts if s<0 else pts[::-1],'roof_slate',SLATE2)
        bx(f,-.14,2*w+.14,-D,.16,z1,z1+.12,CREAM,'paint','')
        f.poly([(-.16,-.18,z1+.13),(2*w+.16,-.18,z1+.13),(w,-.18,z1+.42)],'paint',CREAM)
        f.poly([(-.16,-.18,z1+.13),(w,-.18,z1+.42),(w,D,z1+.3),(-.16,D,z1+.13)],'roof_slate',SLATE)
        f.poly([(w,-.18,z1+.42),(2*w+.16,-.18,z1+.13),(2*w+.16,D,z1+.13),(w,D,z1+.3)],'roof_slate',SLATE2)
    a,b=((su*uf,v-w),(su*uf,v+w)) if su>0 else ((su*uf,v+w),(su*uf,v-w))
    face(m,a,b,fn)

def pediment(f,L,lod,gz):
    """Brick pediment over a pavilion wall of length L, with a pair of windows and two small round ones."""
    c=L/2;over=PH+.4-c;ze=10.0
    f.poly([(0,0,ZC),(L,0,ZC),(L,0,ZP-PS*c-.04),(c,0,ZP-.04),(0,0,ZP-PS*c-.04)],'brick',BRICK)
    for s in (-1,1):
        x0,x1=c+s*(c+over),c
        P=[(x0,-.34,ze-.3),(x1,-.34,ZP-.3),(x1,-.34,ZP+.05),(x0,-.34,ze+.05)];f.poly(P if s<0 else P[::-1],'paint',CREAM)
        if lod:continue
        for dz,d0,col,sl,low in ((-.3,-.34,CREAM2,'paint',True),(.05,-.38,LEAD,'metal',False)):
            P=[(x0,d0,ze+dz),(x0,0,ze+dz),(x1,0,ZP+dz),(x1,d0,ZP+dz)];f.poly(P if (s<0)==low else P[::-1],sl,col)
        n=10
        for i in range(1,n):
            t=i/n;x=x0+(x1-x0)*t;z=ze+(ZP-ze)*t-.42;bx(f,x-.07,x+.07,0,.26,z,z+.11,CREAM,'paint','b')
    for x in (c-.33,c+.33):
        q(f,x-.3,x+.3,10.5,11.85,.004,'#2b3940','glass')
        if not lod:pair(f,x-.3,x+.3,10.5,11.85,.022,int(x*3))
    q(f,c-.75,c+.75,11.85,11.97,.03,CREAM,'paint');q(f,c-.75,c+.75,10.36,10.5,.03,CREAM,'paint')
    for x in (c-.69,c,c+.69):q(f,x-.06,x+.06,10.5,11.85,.03,CREAM,'paint')
    for s in (-1,1):round_window(f,c+s*1.95,11.0,.28,lod,True,.02,8)

def sides(m,lod,g,side,porches,extra_doors):
    """One long face. side -1 west (lawn), +1 east. porches = pavilion centres with a portico (v); extra_doors = [(v, z)]."""
    def P(v):return (side*HW,v)
    def seg(v0,v1,u,cols,extra=None,blocked=(),doors=(),nobelt=(),top=ZW):
        a,b=(v0,v1) if side>0 else (v1,v0)                        # walk so that the outside is on the right
        X=lambda v:(v-a)*(1 if b>a else -1)
        long_wall(m,lod,g,(side*u,a),(side*u,b),[(X(v),w,fl) for v,w,fl in cols],extra=(lambda f,L,gz:extra(f,L,gz,X)) if extra else None,
                  blocked=[(X(v),w,c,d) for v,w,c,d in blocked],top=top,nobelt=[tuple(sorted((X(p_),X(q_)))) for p_,q_ in nobelt])
    # end bays
    for sv in (-1,1):
        v0,v1=sorted((sv*VP1,sv*VE))
        def end(f,L,gz,X,sv=sv):
            a,b=sorted((X(sv*(VP1+.46)),X(sv*VE)));cornice(f,a,b,lod)
            x=X(sv*(VE-.34));
            if not lod:
                quoins(f,x-.34,x+.34,1.16,ZC-.45,x<L/2)
                t=X(sv*(VP1+.3));downpipe(f,t,gz(t),ZC-.4)
        seg(v0,v1,HW,[(sv*24.5,1.1,(0,1,2))],end,nobelt=[(sv*(VE-.7),sv*VE)])
    # pavilions
    for sv in (-1,1):
        c=sv*VC;porch=c in porches;zd=max(g(side*PF,c)+.55,.7 if g(side*PF,c)>-.5 else -9) if porch else None
        cols=[(c-3.1,1.1,(0,1,2)),(c+3.1,1.1,(0,1,2)),(c,2.45,(1,2))]+([] if porch else [(c,1.1,(0,))])
        def pav(f,L,gz,X,c=c,porch=porch,zd=zd):
            cornice(f,-.3,L+.3,lod,.02)
            pediment(f,L,lod,gz)
            if not lod:
                quoins(f,0,.62,1.16,ZC-.45,True);quoins(f,L-.62,L,1.16,ZC-.45,False)
                for x in (X(c)-.42,X(c)+.42):
                    for r in (1,2):
                        a,b=FLOORS[r];q(f,x-.06,x+.06,a,b,-.1,CREAM,'paint')
            if porch:portico(f,X(c),zd,gz(X(c)),lod)
        seg(c-PH,c+PH,PF,cols,pav,[(c,3.1,zd-.2,zd+3.9)] if porch else [],nobelt=[(c-PH,c-PH+.64),(c+PH-.64,c+PH)],top=ZC)
        for v in (c-PH,c+PH):                                     # the returns of the pavilion
            inner=(v==c-PH)==(side>0)
            a,b=((side*HW,v),(side*PF,v)) if inner else ((side*PF,v),(side*HW,v))
            face(m,a,b,lambda f,L:(q(f,0,L,g(side*PF,v)-.5,ZC,0,BRICK),cornice(f,0,L,lod,0,False)))
    # middle run
    def run(f,L,gz,X):
        cornice(f,.46,L-.46,lod)
        for v,zd,porch in extra_doors:
            x=X(v)
            if porch:portico(f,x,zd,gz(x),lod);continue
            if lod:
                q(f,x-.6,x+.6,zd,zd+2.2,.03,'#4c4a47','glass');continue
            door_set(f,x,zd,'#4c4a47',False);lamp(f,x+1.0,zd+1.9)
            bx(f,x-1.0,x+1.0,0,.9,zd+2.38,zd+2.52,CREAM,'paint','b')
            for t in (-.85,.85):bx(f,x+t-.05,x+t+.05,0,.55,zd+2.12,zd+2.38,CREAM2,'paint','bu')
            stoop(f,x,1.9,.9,zd,min(gz(x),zd-.02),1.5)
        if not lod:
            for v in (-VP0+.3,VP0-.3):x=X(v);downpipe(f,x,gz(x),ZC-.4)
    seg(-VP0,VP0,HW,[(s*v,1.0,(0,1,2)) for s in (-1,1) for v in RUN],run,[(v,3.1 if pc else 1.5,zd-.3,zd+(3.9 if pc else 2.7)) for v,zd,pc in extra_doors])

def bar_hall(m,lod,g,west_porches,east_porches,west_doors,east_doors,ends):
    """ends = {sign: (fancy, door height or None)}"""
    sides(m,lod,g,-1,west_porches,west_doors);sides(m,lod,g,1,east_porches,east_doors)
    for s,(fancy,zd) in ends.items():end_wall(m,lod,g,s,fancy,zd)
    roofs(m,lod);chimneys(m,lod)
    for su in (-1,1):
        for s in (-1,1):
            for v in DORMERS:dormer(m,lod,su,s*v)

def place_turned(src,m,dz):
    """Turn the drawing a quarter (u, v) -> (-v, u) and raise it."""
    i=len(m.v)
    for x,y,z in src.v:m.v.append((-y,x,z+dz))
    for idx,sl,co,sm in src.f:m.f.append((tuple(k+i for k in idx),sl,co,sm))

# ------------------------------------------------------------ this hall
NAME='cloud_umass_west_thatcher';IDS=['toa-3537'];A=1.2;SEAT={'toa-3537':-.38}
# ground of the 2015 scan round this building (u, v, z)
G=ground_of([(-8.5,-26,.02),(-8.5,-17,-.08),(-8.5,-8,-.1),(-8.5,0,-.05),(-8.5,8,0),(-8.5,17,-.13),(-8.5,25,-.34),
 (-5,-28.3,.02),(0,-28.3,.06),(5,-28.3,.29),(8.5,-25,.29),(8.5,-18,.23),(8.5,-9.6,.3),(8.5,-3,.09),(8.5,3,.04),(8.5,10,.02),(8.5,17,-.06),(8.5,25,-.16),
 (5,28.5,-.18),(0,28.5,-.21),(-5,28.5,-.34)])

def draw(m,b,lod,pieces):
    d=Mesh();bar_hall(d,lod,G,(-VC,VC),(),[],[(-9.6,.45,False)],{-1:(True,None),1:(False,None)});m.add(d)
draw.angle=A
build=turned(draw)
