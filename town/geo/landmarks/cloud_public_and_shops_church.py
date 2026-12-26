"""North Hadley Congregational Church (ma-111034_904802): the white Greek Revival meetinghouse of 1834 on River Drive beside Lake
Warner, its square tower and eight-sided spire at the road end, a hipped rear part and the gabled wing to the south.

FOUND (mass.historicbuildingsct.com/?p=207 and waymarking.com pages WM16AEF, wm16AEH, wm16AH9; their photographs):
 built 1834, steeple of 1854, rear additions 1865 and 1898; white front of flush boards with four pilasters, entablature and pediment;
 one double door with rows of small raised panels under a blind panel; two tall windows with a dark transom; a round-headed window with
 two black shutters in the pediment; "1834" board left of the door, black notice board right of it; steps with black iron rails; a lamp
 post; clapboard sides with three tall windows; square tower with one tall louvred opening on each face; eight-sided base and spire;
 gilt weather vane; brick chimney towards the back; a rail along the south-west side.
MEASURED (2015 public laser scan): main ridge 11.95 m, eaves 8.6 m, slope .50; tower cornice 15.6 m; eight-sided base to 17.2 m; spire to
 27.3 m, vane to about 28.6; wing ridge 9.5 m, slope .66; hipped rear part 9.75 m; chimney 12.5 m. The scan lies about 1.6 m south-west of
 the record's outline; the model follows the scan.
INFERRED: floor 1.0 m above the scan's zero; window and door heights from the photographs.
MADE UP: every window and door of the rear part and the wing, the back stair, the ramp's line and the small roof over the side door,
 basement windows, downpipes, meter, air unit, colours.
SEAT: 0, the ground file has no general offset (the ground falls towards the lake).
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_route9_west_common import *

NAME='cloud_public_and_shops_church';IDS=['ma-111034_904802'];A=-28.0;SEAT={'ma-111034_904802':0.}
WAL='#e3e5e3';FRW='#e8e9e6';TR='#eff0ec';BAS='#8d8980';RF='#c4c7c5';RF2='#d0d3d1';BLK='#212325';IR='#242527';GILT='#c4a44c'
GL=('#1f292e','#242c2b','#1c252b');CONC='#a7a399'
F=1.0                                                   # floor at the front door
U0,U1,V0,V1=-14.65,3.95,-4.4,8.25;VC=1.92                # main walls and ridge line
TU=-12.5                                                # tower centre
ENT=7.1;COR=8.22                                        # capitals and underside of the cornice

def ground_(ring):
    p=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'scan','ground-public-and-shops.txt')
    s=open(p).read().split(f'## {IDS[0]}\n')[1].split('## ')[0];E=[]
    for l in s.splitlines():
        if l.startswith('edge '):
            k=int(l.split()[1]);h=[float(x) for x in l.split(': ')[1].split()];E.append((ring[k],ring[(k+1)%len(ring)],h if len(h)>1 else h*2))
    def g(u,v):
        best=(1e9,0)
        for a,b,h in E:
            L=math.dist(a,b) or 1;t=max(0,min(1,((u-a[0])*(b[0]-a[0])+(v-a[1])*(b[1]-a[1]))/L/L));d=math.dist((u,v),(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t))
            if d<best[0]:x=t*(len(h)-1);k=min(int(x),len(h)-2);best=(d,h[k]+(h[k+1]-h[k])*(x-k))
        return best[1]
    return g

# ------------------------------------------------------------ wall parts
def tall(x,w,k=0,z0=2.35,z1=6.05):
    return dict(shop(x,w,z0,z1,1,0,TR,glass=GL[k%3],depth=.13,case=TR),tall=True)

def small(x,z0,w=1.0,h=1.6,k=0):
    return shop(x,w,z0,z0+h,1,1,TR,glass=GL[k%3],depth=.12,case=TR)

def glazing(f,o):
    """Transom with a fan of leading, the meeting rail and thin leads of the coloured glass."""
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];c=(x0+x1)/2;zt=z1-.74;zm=(z0+zt)/2
    bx(f,x0,x1,-.13,-.03,zt-.07,zt+.07,TR,'wood','lr');bx(f,x0,x1,-.11,-.05,zm-.035,zm+.035,TR,'wood','lr')
    lead='#59605e';d=-.092
    for a in range(1,6):
        t=math.pi*a/6;ux,uz=math.cos(t),math.sin(t);r0,r1=.08,min((x1-x0)*.46/(abs(ux)+.01),.56/(uz+.01));px,pz=-uz*.01,ux*.01;z=zt+.08
        f.poly([(c+ux*r0+px,-d,z+uz*r0+pz),(c+ux*r0-px,-d,z+uz*r0-pz),(c+ux*r1-px,-d,z+uz*r1-pz),(c+ux*r1+px,-d,z+uz*r1+pz)],'paint',lead)
    for a,b in ((x0+.09,c-.03),(c+.03,x1-.09)):
        m_=(a+b)/2
        for x in (m_-.14,m_+.14):
            for za,zb in ((z0+.12,zm-.04),(zm+.04,zt-.08)):q(f,x-.008,x+.008,za,zb,d,lead,'paint')
    bx(f,x0-.14,x1+.14,0,.11,z0-.11,z0-.012,TR,'wood','b')

def pilaster(f,x0,x1,z0=F-.25):
    bx(f,x0-.05,x1+.05,0,.16,z0,z0+.32,TR,'paint','b');bx(f,x0,x1,0,.11,z0+.32,ENT-.3,FRW,'paint','bud')
    bx(f,x0-.03,x1+.03,0,.14,ENT-.3,ENT-.2,TR,'paint','b');bx(f,x0-.02,x1+.02,0,.13,ENT-.2,ENT-.1,TR,'paint','b')
    bx(f,x0-.09,x1+.09,0,.2,ENT-.1,ENT,TR,'paint','b')

def rake(f,x0,z0,x1,z1,d=.3):
    """Raking cornice under the roof edge of a gable."""
    for t,b,p in ((-.02,-.17,d),(-.17,-.3,d*.5)):
        P=[(x0,z0+b),(x1,z1+b),(x1,z1+t),(x0,z0+t)];f.poly([(x,-p,z) for x,z in P],'paint',TR)
        f.poly([(x0,0,z0+b),(x1,0,z1+b),(x1,-p,z1+b),(x0,-p,z0+b)],'paint',shade(TR,.9))
        f.poly([(x0,-p,z0+t),(x1,-p,z1+t),(x1,0,z1+t),(x0,0,z0+t)],'paint',TR)

def door_leaves(f,o):
    """Double door of many small raised panels, the blind panel above, the frame with corner blocks."""
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];c=(x0+x1)/2;zt=z0+2.6;co='#dfe0dc'
    q(f,x0,x1,z0,z1,-.09,co,'paint')
    def panels(a,b,za,zb,nx,nz):
        w=(b-a)/nx;h=(zb-za)/nz
        for i in range(nx):
            for j in range(nz):bx(f,a+i*w+.07,a+(i+1)*w-.07,-.09,-.062,za+j*h+.07,za+(j+1)*h-.07,shade(co,1.04),'paint','b')
    panels(x0+.04,c-.03,z0+.14,zt-.06,2,6);panels(c+.03,x1-.04,z0+.14,zt-.06,2,6);panels(x0+.04,x1-.04,zt+.08,z1-.04,4,2)
    q(f,c-.01,c+.01,z0,zt,-.086,'#8d8e89','paint');bx(f,x0,x1,-.09,-.03,zt,zt+.08,TR,'paint','lr')
    for x in (c-.12,c+.08):bx(f,x,x+.04,-.09,-.02,z0+1.05,z0+1.2,IR,'metal','b')
    for x in (x0-.3,x1+.12):bx(f,x,x+.18,0,.08,z0,z1,TR,'paint','bd');bx(f,x-.02,x+.2,0,.12,z1,z1+.22,TR,'paint','b')
    bx(f,x0-.12,x1+.12,0,.07,z1+.02,z1+.18,TR,'paint','blr');bx(f,x0-.36,x1+.36,0,.16,z1+.22,z1+.3,TR,'paint','b')

def pediment_window(f,c,lod):
    w=.76;z0,z1=9.35,10.82;r=w/2;zs=z1-r;n=8;K=BLK
    A=[(c-r*math.cos(math.pi*i/n),zs+r*math.sin(math.pi*i/n)) for i in range(n+1)]
    f.poly([(c-r,-.015,z0),(c+r,-.015,z0)]+[(x,-.015,z) for x,z in A[::-1]],'glass',GL[0])
    if lod:return
    for (xa,za),(xb,zb) in zip(A,A[1:]):
        oa=((xa-c)*1.16+c,(za-zs)*1.16+zs);ob=((xb-c)*1.16+c,(zb-zs)*1.16+zs)
        f.poly([(oa[0],-.05,oa[1]),(xa,-.05,za),(xb,-.05,zb),(ob[0],-.05,ob[1])],'paint',TR)
    for x in (c-r-.06,c+r):bx(f,x,x+.06,0,.05,z0,zs,TR,'paint','bu')
    bx(f,c-r-.1,c+r+.1,0,.1,z0-.09,z0,TR,'paint','b')
    bx(f,c-.018,c+.018,.015,.04,z0,z1-.02,TR,'paint','bu')
    for z in (z0+.55,zs):bx(f,c-r,c+r,.015,.04,z-.018,z+.018,TR,'paint','blr')
    for s in (-1,1):                                    # shutters with a quarter-round head
        a=c+s*(r+.08);b=c+s*(r+.48)
        P=[(a,z0),(b,z0),(b,zs-.02)]+[(a+s*.4*math.cos(math.pi/2*i/5),zs-.02+.4*math.sin(math.pi/2*i/5)) for i in range(1,6)]
        if s<0:P=P[::-1]
        f.poly([(x,-.05,z) for x,z in P],'paint',K)
        for z in [z0+.14+.13*i for i in range(9)]:q(f,min(a,b)+.06,max(a,b)-.06,z,z+.05,.056,'#34373a','paint')

def front(f,L,o,lod):
    c=L/2
    # entablature and the level cornice of the pediment
    bx(f,.02,L-.02,0,.06,ENT,ENT+.16,TR,'paint','b');bx(f,.02,L-.02,0,.09,ENT+.16,ENT+.22,TR,'paint','b')
    bx(f,.005,L-.005,0,.04,ENT+.22,COR,FRW,'paint','bud')
    bx(f,-.14,L+.14,0,.14,COR,COR+.16,TR,'paint','b');bx(f,-.33,L+.33,0,.33,COR+.16,COR+.44,TR,'paint','b')
    bx(f,-.36,L+.36,0,.36,COR+.44,COR+.53,TR,'paint','b')
    za=11.93-.5*(c-.0);k=.5
    rake(f,-.3,COR+.75,c,11.93,.34);rake(f,c,11.93,L+.3,COR+.75,.34)
    pediment_window(f,c,lod)
    if lod:
        for x0,x1 in ((0,.8),(c-2.32,c-1.62),(c+1.62,c+2.32),(L-.8,L)):bx(f,x0+.01,x1-.01,0,.1,F-.25,ENT,FRW,'paint','bd')
        for t in (-1,1):q(f,c+t*.78-.4,c+t*.78+.4,F,F,.03,FRW,'paint')
        return
    for x0,x1 in ((.02,.82),(c-2.3,c-1.6),(c+1.6,c+2.3),(L-.82,L-.02)):pilaster(f,x0,x1)
    for w in o:
        if w.get('tall'):glazing(f,w)
        if w.get('door'):door_leaves(f,w)
    # the year board and the notice board
    x=c-1.95;bx(f,x-.28,x+.28,.11,.14,F+1.72,F+2.0,'#dcdcd6','paint','b');letters(f,'1834',x,-.142,F+1.78,.17,0,.008,'paint',BLK,'serif',lod)
    x=c+1.78;bx(f,x-.5,x+.5,.11,.2,F+.72,F+2.28,TR,'paint','b');q(f,x-.41,x+.41,F+.8,F+1.82,.205,'#17181a','paint')
    q(f,x-.41,x+.41,F+1.9,F+2.2,.205,'#232528','paint')
    letters(f,'NORTH HADLEY',x,-.209,F+2.06,.062,0,.006,'paint','#e9e9e4','serif',lod)
    letters(f,'CONGREGATIONAL CHURCH',x,-.209,F+1.95,.038,0,.006,'paint','#e9e9e4','serif',lod)
    for t,z in (('SUNDAY WORSHIP',F+1.62),('ALL ARE WELCOME',F+1.3)):letters(f,t,x,-.209,z,.046,0,.006,'paint','#e9e9e4','serif',lod)

def side_eaves(f,L,low,top,x0,x1):
    """Frieze and cornice along the long sides of the main house."""
    bx(f,x0,x1,0,.05,ENT+.02,ENT+.18,TR,'paint','b');bx(f,x0,x1,0,.025,ENT+.18,COR+.13,FRW,'paint','bud')
    bx(f,x0,x1,0,.12,COR+.13,COR+.29,TR,'paint','b');bx(f,x0,x1,0,.28,COR+.29,top-.012,TR,'paint','b')

def draw(m,b,lod,pieces):
    g=ground_(square(uv(b['ring'],A)))
    H=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.2);HW=dict(slot='roof_asphalt',color=RF2,trim=TR,thick=.2)
    main=Body((-15.0,4.25,-4.75,8.6),[(0,.5,11.95-.5*VC),(0,-.5,11.95+.5*VC)],**H)
    annex=Body((4.0,8.9,-1.0,5.1),[(0,.4,9.75-.4*1.85),(0,-.4,9.75+.4*1.85),(-.45,0,9.75+.45*6.5)],**H)
    wing=Body((1.3,11.9,-16.0,.2),[(.66,0,9.5-.66*6.6),(-.66,0,9.5+.66*6.6)],**HW)
    def Z(name,u0,u1,v0,v1,bodies):
        p=shp.geometry.polygon.orient(box(u0,v0,u1,v1));return dict(name=name,poly=p,deck=0,top=.4,roof=True,o=dict(bodies=bodies))
    wp=shp.geometry.polygon.orient(box(1.6,-15.7,11.6,0).difference(box(U0,V0,U1,V1)))
    zones=[Z('main',U0,U1,V0,V1,[main]),dict(name='wing',poly=wp,deck=0,top=.4,roof=True,o=dict(bodies=[wing])),
        Z('annex',U1,8.6,0,4.8,[annex,wing])]
    def look(z,nb,L,s,a0,a1):
        X=along(s,a0);n=z['name'];o=[];lo=min(a0[1],a1[1]) if s in 'EW' else min(a0[0],a1[0]);hi=lo+L;ground=nb is None
        inside=lambda c,w=1.0:lo+w/2+.2<c<hi-w/2-.2
        front_=n=='main' and s=='W' and L>10
        if front_:
            c=L/2;o=[tall(c-3.9,1.42,0),tall(c+3.9,1.42,2),
                dict(door(c,F,1.8,3.62,'#dfe0dc',TR,glass=False,nostep=True),x0=c-.9,x1=c+.9)]
        elif n=='main' and s in 'NS' and L>8:
            o=[tall(X(c),1.22,i) for i,c in enumerate((-11.3,-6.0,-.7)) if inside(c,1.22)]
            if s=='N':o+=[shop(X(c),.9,.05,.55,1,0,TR,glass=GL[1],depth=.12,case=TR) for c in (-8.6,-3.3)]
        elif n=='annex':
            if s=='N':o=[small(X(c),z0,.95,1.5,k) for c in (5.3,7.4) for k,z0 in enumerate((1.9,4.5)) if inside(c,.95)]
            elif s=='E' and L>3:
                o=[door(X(1.3),F,1.0,2.15,'#d8dad6',TR,glass=False,case=TR,nostep=True),small(X(3.6),1.9,.95,1.5,1),small(X(1.3),4.5,.95,1.5,2),small(X(3.6),4.5,.95,1.5,0)]
        elif n=='wing':
            if s=='E' and L>8:
                for i,c in enumerate((-13.6,-10.2,-6.8,-3.4)):
                    o+=[small(X(c),1.85,1.0,1.7,i),small(X(c),4.2,1.0,1.45,i+1),shop(X(c),.95,-.55,.05,1,0,TR,glass=GL[1],depth=.12,case=TR)]
            elif s=='W' and L>6:
                o=[small(X(c),1.85,1.0,1.7,i) for i,c in enumerate((-13.3,-9.9)) if inside(c)]
                o+=[small(X(c),4.2,1.0,1.4,i+1) for i,c in enumerate((-13.3,-9.9,-6.2)) if inside(c)]
                if inside(-5.6):o+=[door(X(-5.6),F,1.0,2.15,'#d8dad6',TR,glass=False,case=TR,nostep=True)]
            elif s=='S' and L>7:
                o=[small(X(c),z0,1.0,h,k) for c in (3.6,6.6,9.6) for k,(z0,h) in enumerate(((1.85,1.7),(4.2,1.4)))]
        def dress(f,L,o):
            if lod:
                if front_:front(f,L,o,lod)
                return
            low=at(f.low,L/2);top=min(at(f.top,.05),at(f.top,L-.05,False))
            if front_:front(f,L,o,lod)
            else:
                for w in o:
                    if w.get('tall'):glazing(f,w)
                    elif w.get('door'):
                        for za,zb in ((w['z0']+.2,w['z0']+.9),(w['z0']+1.1,w['z1']-.2)):bx(f,w['x0']+.14,w['x1']-.14,-.11,-.075,za,zb,'#cfd1cd','paint','b')
                        bx(f,w['x1']-.16,w['x1']-.11,-.11,-.04,w['z0']+1.0,w['z0']+1.08,IR,'metal','b')
            if n=='main' and s in 'NS' and L>8:
                side_eaves(f,L,low,top,.01,L-.01)
                fx,bk=(.0,L) if s=='S' else (L,0.)       # which end of the wall is the road end
                corner=lambda x:bx(f,max(.012,x-.3),min(L-.012,x+.3),0,.07,max(low,F-.25),ENT,TR,'paint','bu')
                corner(.0 if s=='S' else L)
                bx(f,L-.2 if s=='S' else .012,L-.012 if s=='S' else .2,0,.05,max(low,F-.25),ENT,TR,'paint','bu')
                xs=L-.42 if s=='S' else .42
                if ground:spout(f,xs,COR+.1,TR)
                for i,w in enumerate(o):
                    if w.get('tall') and i%2==0:streaks(f,w['x0'],w['x1'],w['z0']-.12,WAL,'clapboard',i)
                if s=='S' and inside(-3.4,.3):
                    x=X(-3.4);bx(f,x-.1,x+.1,0,.22,6.0,6.18,'#3c3f42','metal','b');f.tube((x,-.03,.6),(x,-.03,6.0),.012,n=4,slot='metal',color='#8b8e90',caps=False)
            elif n=='main' and not front_:
                if s=='E':rakes_(f,L)
            if n=='wing':
                if s=='S' and L>7:
                    rakes_(f,L);louvre(f,L/2,.8,7.3,8.2)
                if s=='N' and ground:rakes_(f,L)
                if low<3:corner_boards(f,max(low,-1.0),max(.5,top-.05),TR,.17)
                if s in 'EW' and low<3:bx(f,f.ends[0]+.01,f.ends[1]-.01,0,.07,top-.3,top-.02,TR,'paint','b')
                if s=='E' and L>8:spout(f,.35,color=TR);spout(f,L-.4,color=TR);meter(f,.85,n=2)
                if s=='W' and L>6:
                    x=X(-11.6)
                    if inside(-11.6,.9):condenser(f,x)
            if n=='annex' and low<3:
                corner_boards(f,max(low,-1.0),max(.5,top-.05),TR,.16);bx(f,f.ends[0]+.01,f.ends[1]-.01,0,.06,top-.26,top-.02,TR,'paint','b')
            if ground and low<.5 and n!='main':splash(f,o,BAS if n=='wing' else WAL,'stone' if n=='wing' else 'clapboard',.25)
        base=(.72,'stone',BAS) if front_ is False else (F-.25,'stone',BAS)
        return dict(color=FRW if front_ else WAL,slot='paint' if front_ else 'clapboard',ops=o,base=base,extra=dress)
    B=stand(m,zones,lod,-1.6,look,cope=TR,g=g)
    stack(m,6.2,-.7,8.9,12.5,.85,.8,lod,'#8a4a3a',1)
    tower(m,lod)
    outside(m,lod,g)

def rakes_(f,L):
    """Plain raking boards under every sloping piece of a gable's roof line."""
    for a,b in f.top:
        x0,z0,x1,z1=a[0],a[1],b[0],b[1]
        if x1-x0<.5 or abs(z1-z0)<.1:continue
        if max(at(f.low,x0+.01),at(f.low,x1-.01,False))>max(z0,z1)-.35:continue
        rake(f,max(.012,x0),z0,min(L-.012,x1),z1,.18)

# ------------------------------------------------------------ tower and spire
def tower(m,lod):
    u,v=TU,VC;h=2.05
    def sq(hh,z0,z1,color=TR,slot='paint',skip=''):m.box(u-hh,u+hh,v-hh,v+hh,z0,z1,slot,color,skip)
    def faces(hh,fn):
        C=[(u-hh,v-hh),(u+hh,v-hh),(u+hh,v+hh),(u-hh,v+hh)]
        for k in range(4):face(m,C[k],C[(k+1)%4],fn)
    def shaft(f,L):
        q(f,0,L,9.4,15.15,0,WAL,'clapboard');c=L/2
        a,b,z0,z1=c-.65,c+.65,12.72,14.78
        q(f,a,b,z0,z1,.012,BLK,'paint')
        if lod:return
        z=z0+.1
        while z<z1-.1:bx(f,a+.03,b-.03,.012,.05,z,z+.06,'#35383b','paint','blr');z+=.17
        for x in (a-.1,b):bx(f,x,x+.1,0,.07,z0,z1,TR,'paint','bu')
        bx(f,a-.14,b+.14,0,.1,z1,z1+.14,TR,'paint','b');bx(f,a-.14,b+.14,0,.11,z0-.11,z0,TR,'paint','b')
        for x in (.0,L-.16):bx(f,x+.002,x+.158,0,.04,12.53,15.15,TR,'paint','bu')
    faces(h,shaft)
    sq(h+.12,12.38,12.53);
    if not lod:sq(h+.07,12.26,12.38)
    sq(h+.07,15.08,15.22);sq(h+.17,15.22,15.34);sq(h+.3,15.34,15.56);sq(h+.34,15.56,15.64)
    m.box(u-h-.28,u+h+.28,v-h-.28,v+h+.28,15.64,15.66,'roof_membrane','#c3c6c4','d')
    # eight-sided base and spire
    def ring(ap,i):
        R=ap/math.cos(math.pi/8);t=math.pi/8+i*math.pi/4;return (u+R*math.cos(t),v+R*math.sin(t))
    def octo(prof,color,slot='paint'):
        for (r0,z0),(r1,z1) in zip(prof,prof[1:]):
            for i in range(8):m.poly([(*ring(r0,i),z0),(*ring(r0,i+1),z0),(*ring(r1,i+1),z1),(*ring(r1,i),z1)],slot,color)
    octo([(1.45,15.66),(1.45,15.86),(1.3,15.92),(1.3,16.95),(1.42,17.02),(1.46,17.18),(1.2,17.28)],TR)
    if not lod:
        for i in range(8):
            def panel(f,L):
                for x0,x1,z0,z1 in ((.14,L-.14,16.05,16.1),(.14,L-.14,16.76,16.81),(.14,.19,16.1,16.76),(L-.19,L-.14,16.1,16.76)):bx(f,x0,x1,0,.025,z0,z1,shade(TR,.93),'paint','b')
            face(m,ring(1.3,i),ring(1.3,i+1),panel)
    P=[(1.2,17.28),(1.05,17.7)]+[(1.05-(1.05-.1)*i/9,17.7+(27.2-17.7)*i/9) for i in range(1,10)]
    if lod:octo([P[0],P[1],P[-1]],'#dcdedd')
    else:
        for j,(a,b) in enumerate(zip(P,P[1:])):octo([a,b],'#dcdedd' if j%2 else '#d5d8d8')
        for i in range(8):m.tube((*ring(1.05,i),17.7),(*ring(.1,i),27.2),.028,n=4,slot='paint',color=TR,caps=False)
    m.lathe([(.1,27.2),(.2,27.34),(.17,27.5),(.05,27.6),(0,27.62)],8,(u,v),'metal',GILT,False)
    m.tube((u,v,27.55),(u,v,28.75),.035,n=5,slot='metal',color='#6b6148')
    # the vane: four arms and an arrow with its tail
    for dx,dy in ((1,0),(0,1)):
        m.box(u-.5*dx-.014,u+.5*dx+.014,v-.5*dy-.014,v+.5*dy+.014,27.96,27.99,'metal',GILT,'')
    if not lod:
        for dx,dy in ((.55,0),(-.55,0),(0,.55),(0,-.55)):m.box(u+dx-.05,u+dx+.05,v+dy-.05,v+dy+.05,27.92,28.04,'metal',GILT,'')
    for s in (1,-1):
        for C in ([(-.56,28.45),(.45,28.45),(.45,28.49),(-.56,28.49)],[(.45,28.33),(.78,28.47),(.45,28.61)],[(-.82,28.3),(-.56,28.45),(-.56,28.49),(-.82,28.64),(-.72,28.47)]):
            Q=[(u+.008*s,v+y,z) for y,z in C];m.poly(Q if s>0 else Q[::-1],'metal',GILT)

# ------------------------------------------------------------ steps, ramp, rails, back stair
def outside(m,lod,g):
    U=U0
    def rail_(a,b,posts=()):
        m.tube(a,b,.03,n=5,slot='metal',color=IR)
    zg=g(U-1.9,VC);top=F-.02;n=max(3,round((top-zg)/.17));h=(top-zg)/n
    m.box(U-1.0,U-.0,VC-1.6,VC+1.6,-1.0,top,'concrete',CONC,'d')
    for k in range(1,n):
        a=U-1.0-(k-1)*.3;m.box(a-.3,a,VC-1.5,VC+1.5,-1.0,top-k*h,'concrete','#98948b' if k%2 else CONC,'d')
    end=U-1.0-(n-1)*.3
    m.box(end-1.6,end,VC-.8,VC+.8,-1.0,g(end-.8,VC)+.04,'concrete','#9e9a91','d')
    if not lod:
        for s in (-1,1):
            v=VC+s*1.42;za=top+.92;zb=zg+h+.92
            m.tube((U-.06,v,za),(U-1.0,v,za),.028,n=5,slot='metal',color=IR)
            m.tube((U-1.0,v,za),(end,v,zb),.028,n=5,slot='metal',color=IR)
            m.tube((U-1.0,v,top+.35),(end,v,zg+h+.35),.02,n=4,slot='metal',color=IR)
            for i in range(10):
                t=i/9;a=U-.1+(end-U+.1)*t;z1=za if a>U-1.0 else za+(zb-za)*(U-1.0-a)/max(.01,U-1.0-end)
                z0=top if a>U-1.0 else top+(zg-top)*(U-1.0-a)/max(.01,U-1.0-end)
                m.tube((a,v,z0-.1),(a,v,z1),.015,n=4,slot='metal',color=IR,caps=False)
        # lamp post beside the walk, on the north side
        a,v=end+.1,VC+3.3;z=g(a,v)
        m.tube((a,v,z-.3),(a,v,z+2.0),.05,.035,8,'metal',IR)
        m.box(a-.11,a+.11,v-.11,v+.11,z+2.0,z+2.36,'lit_glass','#d8cfa6','')
        for dx in (-.11,.11):
            for dy in (-.11,.11):m.box(a+dx-.012,a+dx+.012,v+dy-.012,v+dy+.012,z+2.0,z+2.36,'metal',IR,'du')
        m.lathe([(.2,z+2.375),(.05,z+2.52),(0,z+2.6)],4,(a,v),'metal',IR,False);m.box(a-.14,a+.14,v-.14,v+.14,z+1.96,z+2.0,'metal',IR,'')
    # ramp along the south-west side up to the side door of the wing
    va,vb=V0-1.55,V0-.02;u_=-8.0;zr=g(u_,va)+.03
    m.poly([(u_,va,zr),(.4,va,F-.03),(.4,vb,F-.03),(u_,vb,zr)],'concrete',CONC)
    m.poly([(u_,va,-1.0),(.4,va,-1.0),(.4,va,F-.03),(u_,va,zr)],'concrete','#908d85')
    m.box(.4,1.6,va,vb,-1.0,F-.03,'concrete',CONC,'d');m.box(.4,1.6,va-.6,va,-1.0,F-.03,'concrete',CONC,'d')
    zv=lambda a:zr+(F-.03-zr)*min(1,max(0,(a-u_)/(.4-u_)))
    if not lod:
        for dz,r in ((.95,.028),(.5,.02)):
            m.tube((u_,va+.08,zv(u_)+dz),(.4,va+.08,F+dz-.03),r,n=5,slot='metal',color=IR)
        for i in range(7):
            a=u_+i*1.4;m.tube((a,va+.08,zv(a)-.1),(a,va+.08,zv(a)+.95),.022,n=4,slot='metal',color=IR,caps=False)
    # small roof over the side door
    P=[(.45,-6.45,3.35),(1.6,-6.45,3.85),(1.6,-4.75,3.85),(.45,-4.75,3.35)]
    m.poly([P[0],P[3],P[2],P[1]] if False else [P[0],P[1],P[2],P[3]][::-1],'roof_asphalt',RF)
    m.poly([(p[0],p[1],p[2]-.1) for p in P],'paint',TR)
    for a,b in ((P[0],P[1]),(P[3],P[0]),(P[2],P[3])):
        Q=[(a[0],a[1],a[2]-.1),(b[0],b[1],b[2]-.1),b,a];m.poly(Q,'paint',TR);m.poly(Q[::-1],'paint',TR)
    if not lod:
        for v in (-6.38,-4.82):m.tube((1.58,v,2.7),(.7,v,3.33),.045,n=4,slot='paint',color=TR)
    # back stair and landing at the rear part
    a,b=8.6,10.0;v0,v1=2.6,4.6                                        # door at x=1.3 along the east wall (v=1.3)
    v0,v1=.45,2.15
    m.box(a,b,v0,v1,F-.2,F-.02,'wood','#6e7169','')
    for dv in (v0+.08,v1-.08):m.box(b-.16,b-.04,dv-.06,dv+.06,-1.55,F-.2,'wood','#6e7169','du')
    zb=g(b+.5,3.5);k=max(4,round((F-zb)/.19));hh=(F-zb)/k
    for i in range(1,k):
        vv=v1+(i-1)*.27;m.box(a+.15,b-.05,vv,vv+.29,F-i*hh-.08,F-i*hh,'wood','#777a72','')
    ve=v1+(k-1)*.27
    for x in (a+.15,b-.1):m.poly([(x,v1,F-.3),(x,ve,zb-.05),(x,ve,zb+.15),(x,v1,F-.05)],'wood','#5f625b');m.poly([(x+.025,v1,F-.05),(x+.025,ve,zb+.15),(x+.025,ve,zb-.05),(x+.025,v1,F-.3)],'wood','#5f625b')
    if not lod:
        m.tube((b-.08,v0+.05,F+.9),(b-.08,v1,F+.9),.03,n=4,slot='wood',color='#6e7169');m.tube((b-.08,v1,F+.9),(b-.08,ve,zb+hh+.9),.03,n=4,slot='wood',color='#6e7169')
        for vv,z in ((v0+.05,F),((v0+v1)/2,F),(v1,F),((v1+ve)/2,(F+zb+hh)/2),(ve-.05,zb+hh)):m.tube((b-.08,vv,z-.1),(b-.08,vv,z+.9),.028,n=4,slot='wood',color='#6e7169',caps=False)

draw.angle=A
build=turned(draw)
