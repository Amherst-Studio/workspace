"""Italianate house on Gray Street, Amherst (toa-9721): a square block with a bell-curved roof, a porch on three sides and an arched porch above the door.

READ (National Register form of the historic district, and house histories; text only): built 1862-63, architect William Fenno Pratt;
 square plan, three bays wide and three deep, door in the middle; low bell-curved mansard roof; one porch along the front and both sides of
 the first floor; above the door a porch with a pediment, a large round arch and a smaller arch on each side; smooth matched boards
 with corner blocks; second-floor windows with triangular pediments; wide eaves with brackets; tall narrow windows.
MEASURED (2015 public laser scan): the roof, edge 10.0 m, steep part from 10.4 to 12.1 m, top 12.9 m; the front gable 11.9 m; four chimneys;
 the porch roof, 4.6 to 5.1 m; the rear wing, ridge 9.4 m; the lean-to beside it; the carriage house at the back, 7.7 m; the front steps.
MEASURED (record): the outline of porch, wing and carriage house. The walls of the main block are not in it:
INFERRED: they stand 0.7 m inside the edge of the roof.
INVENTED: colours, window panes, porch posts and rails, the shapes of brackets and steps, everything on the wing and the carriage house
 (windows, doors, cupboard of meters, downspouts, condenser), and the back porch rails.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_2_common import *

NAME='cloud_downtown_2_gray_street';IDS=['toa-9721'];A=1.33
SEAT={'toa-9721':-.34}   # the model keeps the heights of the scan; the game ground here is that much lower
CO='#d9ceb0';WG='#cfc4a6';TR='#ece6d6';DR='#5b2f2b';RF='#575a5c';ST='#9a8f86';FLR='#80827e';GR='#46554a'
G0={0:[-.44,-.28],1:[-.28,-.38],2:[-.38,-.17],3:[-.17,.28],4:[.28,.19,.09],5:[.09,.03],6:[.03,-.17,-.5,-.86],7:[-.86,-.84,-.92],8:[-.92,-.88],
 9:[-.88,-1.06],10:[-1.06,-.87,-.81,-.68],11:[-.68,-.44]}
U0,U1,V0,V1=-6.85,5.55,-9.35,2.45                # walls of the main block
C0=-.43;F0=.66                                   # middle of the front gable; porch floor
LU0,LU1,LV=-2.55,1.69,-11.55                     # the arched porch over the door

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,-.34)
    H=dict(slot='roof_slate',color=RF,trim=TR,thick=.24)
    def four(a,z,s):return [W_(a[0],z,s),E_(a[1],z,s),S_(a[2],z,s),N_(a[3],z,s)]
    sk=Body((U0-.72,U1+.72,V0-.72,V1+.72),four((U0-.72,U1+.72,V0-.72,V1+.72),9.95,.34),**H)
    i=1.24-.72;up=Body((U0+i,U1-i,V0+i,V1-i),four((U0+i,U1-i,V0+i,V1-i),9.95+.34*1.24,1.85)+four((U0+i+.92,U1-i-.92,V0+i+.92,V1-i-.92),12.07,.16),**{**H,'thick':0})
    gab=Body((-3.05,2.19,-12.0,-6.6),[W_(C0,11.88,.72),E_(C0,11.88,.72)],**H)
    ell=Body((-1.32,5.38,2.3,11.62),[W_(1.6,9.42,.6),E_(1.6,9.42,.6)],**H)
    lean=Body((-3.2,-1.0,4.7,10.14),[W_(-2.96,4.2,.16)],**{**H,'thick':.16})
    barn=Body((-3.3,6.9,9.8,16.3),[W_(-2.96,6.78,.33),E_(6.55,6.78,.33),S_(10.14,6.78,.33),N_(15.96,6.78,.33),(0,0,7.74)],**H)
    house=Polygon([(U0,V0),(U1,V0),(U1,V1),(5.06,V1),(5.06,9),(-3.0,9),(-3.0,4.91),(-1.0,4.91),(-1.0,V1),(U0,V1)])
    por=Body(Polygon([(-9.63,-12.37),(2.62,-12.37),(2.62,-11.92),(8.68,-11.92),(8.68,5.24),(-9.63,5.24)]).difference(house),[W_(-9.33,4.63,.165),E_(8.38,4.63,.165),S_(-11.9,4.63,.165),N_(4.92,4.63,.165)],**{**H,'thick':.18})
    mb=[sk,up,gab]
    Z=tile(R,[('main',(U0,U1,V0,V1),0,dict(bodies=mb)),('log',(LU0,LU1,LV,V0),0,dict(open=True,bodies=[gab,sk])),
              ('ell',(-1.0,5.2,V1,11.3),0,dict(bodies=[ell])),('lean',(-3.1,-1.0,4.905,10.141),0,dict(bodies=[lean])),('barn',(-3.1,6.7,10.13,16.1),0,dict(bodies=[barn]))],
           ('porch',0,dict(open=True,bodies=[por])))
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];X=along(s,p0);nn=nb['name'] if nb else None;op=nn in('porch','log');peds=[]
        G=lambda x:max(g(p0[0]+(p1[0]-p0[0])*t/L,p0[1]+(p1[1]-p0[1])*t/L) for t in (x-.7,x,x+.7))
        def tall(x,z0,z1,w=.98,**k):return W(x,w,z0,z1,bars=(1,1),frame=TR,depth=.12,sill=False,head=None,case=TR,**k)
        win=lambda x,z0,z1,w=.95,bars=(1,2):W(x,w,z0,z1,bars=bars,frame=TR,depth=.1,sill=False,head=None,case=TR)
        dr=lambda x,z0,w=1.0,h=2.2,leaf=DR,**k:W(x,w,z0,z0+h,door=True,frame=TR,leaf=leaf,bars=(0,0),depth=.14,head=None,case=TR,**k)
        if n=='main':
            if nb is not None and not op:return None if L<.3 else dict(color=CO,slot='paint')
            bay=dict(S=(-4.75,3.83),W=(-7.35,-3.45,.45),E=(-7.35,-3.45,.45),N=(-5.35,-2.6))[s]
            if L>1:
                xs=[X(t) for t in bay if .7<X(t)<L-.7]
                o=[tall(x,1.15,3.75) for x in xs]+[tall(x,5.95,8.2) for x in xs];peds=xs
                if s=='S' and .3<X(C0)<L-.3:
                    c=X(C0);o+=[dr(c,F0+.02,1.6,2.75,nostep=True),W(c-1.2,.42,1.2,3.41,bars=(0,2),frame=TR,depth=.1,sill=False,head=None,case=TR),W(c+1.2,.42,1.2,3.41,bars=(0,2),frame=TR,depth=.1,sill=False,head=None,case=TR)]
                    o+=[dr(c,5.12,1.25,2.6,nostep=True),tall(c-1.42,5.75,7.7,.72),tall(c+1.42,5.75,7.7,.72)]
        elif n=='ell':
            if nb is not None and nn not in('porch','lean'):return dict(color=WG,slot='clapboard')
            if s=='E' and L>3:
                xs=[X(v) for v in (5.95,7.6,9.25)];o=[win(xs[0],1.25,3.0),dr(xs[1],F0,.95,2.1),win(xs[2],1.25,3.0)]+[win(x,4.75,6.35) for x in xs]
            elif s=='W' and nn=='lean':o=[win(L*t,5.3,6.8,.9) for t in (.2,.5,.8)]
            elif nn=='porch' and L>1.5:o=[dr(L*.5,F0+.02,.92,2.15,nostep=True)] if s=='E' else [win(L*.5,1.25,3.0)]
        elif n=='lean':
            if s=='W':o=[win(L*.2,1.35,3.0),win(L*.48,1.35,3.0),dr(L*.8,max(G(L*.8)+.18,.66),.92,2.1)]
            elif nn is None or nn=='porch':o=[win(L/2,1.35,2.9,.8)] if L>1.4 else []
        elif n=='barn':
            if nb is not None:return dict(color=WG,slot='clapboard')
            if s=='W':
                zf=G(L*.5)+.05;o=[W(L*.5+t,1.42,zf,zf+2.7,door=True,solid=True,leaf=GR,frame=TR,depth=.08,head=None,case=TR,nostep=True) for t in (-.84,.84)]+[win(L*.13,1.5,2.9,.8,(1,1)),win(L*.88,1.5,2.9,.8,(1,1)),win(L*.5,4.55,6.1,1.0,(1,1)),win(L*.16,4.75,5.9,.8,(1,1)),win(L*.84,4.75,5.9,.8,(1,1))]
            elif s=='N':o=[win(L*t,zz,zz+1.45,.95,(1,1)) for t in (.14,.38,.62,.86) for zz in (1.5,4.6)]
            elif s=='E' and L>3:o=[win(L*t,4.6,6.05,.95,(1,1)) for t in (.18,.5,.82)]+[win(L*.18,1.5,2.95,.95,(1,1)),dr(L*.5,G(L*.5)+.16,1.0,2.1,leaf=GR),win(L*.82,1.5,2.95,.95,(1,1))]
            elif s=='S' and L>1.2:o=[win(L/2,4.6,6.05,.6,(1,1)),win(L/2,1.5,2.95,.6,(1,1))]
        def dress(f,L,o):
            if lod:return
            a,c=f.ends
            if n=='main' and (nb is None or op):
                ed=[i for i in (0,1) if not f.seam[i]];quoins(f,F0+.02,9.3,ed,TR) if L>1 else None
                bx(f,a,c,0,.05,9.3,9.86,TR,'wood','');bx(f,a,c,0,.09,9.24,9.32,TR,'wood','')
                if nn!='log' and L>1.4:brackets(f,a+.2,c-.2,9.86,1.15,.3,TR,.58,.55)
                bx(f,a+.5 if 0 in ed else a,c-.5 if 1 in ed else c,0,.05,5.2,5.36,TR,'wood','') if nn!='log' else None
                for x in peds:pediment(f,x,1.5,8.33,.44,TR);bx(f,x-.62,x+.62,0,.13,5.8,5.86,TR,'wood','')
                for d in o:
                    if d.get('door') and d['z0']<2:bx(f,X(C0)-1.65,X(C0)+1.65,0,.16,3.62,3.82,TR,'wood','');lamp(f,X(C0)+1.75,2.6)
            elif n!='main':
                trimmed(f,L,o,TR,.62 if n=='ell' else .75)
                if n=='barn' and nb is None:
                    if s=='W':bx(f,L*.5-2.6,L*.5+2.6,.03,.12,o[0]['z1']+.17,o[0]['z1']+.27,IRON,'metal','');lamp(f,L*.5,o[0]['z1']+.75);spout(f,L-.3,color=TR)
                    if s=='N':spout(f,.3,color=TR);hood(f,L*.5,1.1)
                    if s=='E' and L>3:lamp(f,L*.5+.85,2.4)
                if n=='ell' and s=='E' and L>3:lamp(f,X(7.6)+.8,2.55);meter(f,X(8.45),n=1);spout(f,L-.35,color=TR)
                if n=='lean' and s=='W':condenser(f,L*.34);lamp(f,L*.8+.72,2.4)
        return dict(color=CO if n=='main' else WG,slot='paint' if n=='main' else 'clapboard',ops=o,base=(.5,'brick','#8c5a4b') if n!='barn' else (.62,'stone',ST),extra=dress)
    B=stand(m,Z,lod,-1.9,look,g=g)
    # front: the arched porch above the door
    zt=9.86;zp=5.1
    m.box(LU0-.06,LU1+.06,LV-.06,V0,zp-.36,zp,'wood',TR,'b')
    m.box(LU0-.1,LU1+.1,LV-.1,V0+.02,zt-.02,zt+.32,'wood',TR,'b')
    w2=LU1-LU0;zr=lambda u:11.88-.72*abs(u-C0)-.26
    m.poly([(LU0-.05,LV-.02,zt+.32),(LU1+.05,LV-.02,zt+.32),(C0+(zr(C0)-zt-.32)/.72,LV-.02,zt+.33),(C0,LV-.02,zr(C0)),(C0-(zr(C0)-zt-.32)/.72,LV-.02,zt+.33)][2:]+[],'paint',CO)
    if lod:
        for u,v in ((LU0,LV),(LU1,LV),(C0-.9,LV),(C0+.9,LV)):m.box(u-.14,u+.14,v-.14,v+.14,-.8,zt,'wood',TR,'du')
        for u,v in ((-9.1,-11.8),(-9.1,-4),(-9.1,4.6),(8.15,-11.4),(8.15,-4),(8.15,4.6),(-5.8,-11.8),(5,-11.4)):m.box(u-.12,u+.12,v-.12,v+.12,-.8,4.5,'wood',TR,'du')
        pz=[z['poly'] for z in Z if z['name'] in('porch','log')];flat(m,shp.union_all(pz) if hasattr(shp,'union_all') else pz[0].union(pz[1]),F0,'wood',FLR);return
    def front(f,L):
        screen(f,0,L,zp,zt-.02,[(L/2,1.62,7.75),(L/2-1.44,.74,7.95),(L/2+1.44,.74,7.95)],CO,.2,trim=TR)
        for x in (L/2-.945,L/2+.945,.13,L-.13):bx(f,x-.09,x+.09,.1,.15,zp,7.72 if 1<x<L-1 else 9.3,TR,'wood','b')
        brackets(f,.25,L-.25,zt,9,.0,TR,.4,.42)
    face(m,(LU0,LV),(LU1,LV),front)
    for r_,y,c in ((.36,.05,TR),(.25,.075,shade(CO,.62))):m.poly([(C0+r_*math.cos(k*math.pi/8),LV-y,10.72+r_*math.sin(k*math.pi/8)) for k in range(16)],'wood',c)
    for p,q0 in (((LU0,V0),(LU0,LV)),((LU1,LV),(LU1,V0))):face(m,p,q0,lambda f,L:screen(f,.1,L,zp,zt-.02,[(L/2+.05,1.3,7.85)],CO,.2,trim=TR))
    for a,c in (((C0-.8,LV),(C0+.8,LV)),((LU0+.3,LV),(LU0+1.04,LV)),((LU1-1.04,LV),(LU1-.3,LV)),((LU0,V0-.4),(LU0,LV+.45)),((LU1,LV+.45),(LU1,V0-.4))):balustrade(m,a,c,zp,.88,TR,.15)
    # the porch on three sides
    pz=shp.union_all([z['poly'] for z in Z if z['name'] in('porch','log')])
    for p in parts(pz):floor(m,list(shp.geometry.polygon.orient(p.buffer(-.02,join_style=2)).exterior.coords)[:-1],F0,-1.6,FLR,'wood','#8a867b')
    w,e,s,s2,nn_=-9.12,8.17,-11.86,-11.41,4.70
    W1=[(w,nn_-(nn_-s)*k/6) for k in range(7)];E1=[(e,s2+(nn_-s2)*k/6) for k in range(7)]
    fr=[(-6.75,s),(-4.5,s),(LU0+.02,s),(LU1-.02,s),(4.0,s2),(6.1,s2)]
    P=W1+fr+E1;posts(m,P,F0,4.42,.1,TR)
    for a,c in (((-9.12,nn_),(w,s)),((w,s),(2.1,s)),((2.1,s2),(e,s2)),((e,s2),(e,nn_)),((e,nn_),(5.1,nn_)),((-3.0,nn_),(w,nn_))):
        f=Mesh();L=math.dist(a,c);k=.09 if abs(c[0]-a[0])>.5 else -.09;bx(f,-k,L+k,-.09,.09,4.18,4.5,TR,'wood')
        m.add(f,at=(a[0],a[1],0),yaw=math.atan2(c[1]-a[1],c[0]-a[0]))
    seq=W1+fr[:3];[balustrade(m,a,c,F0,.86,TR,.17) for a,c in zip(seq,seq[1:])]
    seq=[(2.1,s2)]+fr[4:]+E1;[balustrade(m,a,c,F0,.86,TR,.17) for a,c in zip(seq,seq[1:])]
    balustrade(m,(-3.05,nn_),(w,nn_),F0,.86,TR,.17);balustrade(m,(e,nn_),(5.15,nn_),F0,.86,TR,.17)
    for a,c in zip(P,P[1:]):                                               # flat arches between the posts
        L=math.dist(a,c)
        if L<1.2 or L>3.2 or (a[1]!=c[1] and a[0]!=c[0]):continue
        t=((c[0]-a[0])/L,(c[1]-a[1])/L)
        for q0,k in ((a,1),(c,-1)):
            for h in (0,1):
                T=[(q0[0]+t[0]*k*d_,q0[1]+t[1]*k*d_,z_) for d_,z_ in ((.1,4.18),(.62,4.18),(.34,4.05),(.17,3.85),(.1,3.55))];m.poly(T if h else T[::-1],'wood',TR)
    flight(m,(C0-1.35,-12.09),(C0+1.35,-12.09),F0,g(C0,-14)-.0,rail=IRON)
    for u,v,z,w_,d in ((-6.05,-5.4,13.85,.62,.9),(5.0,-5.0,13.7,.62,.9),(3.2,1.55,13.2,.9,.62),(-4.2,1.5,13.0,.9,.62)):stack(m,u,v,10.2,z,w_,d,color='#8d5546',pots=2)
    stack(m,1.6,10.3,8.6,10.35,.6,.6,color='#8d5546');vents(m,B,((-2.2,-2.0),(2.6,-6.2),(3.4,7.0),(4.2,13.0)))
draw.angle=A
build=turned(draw)
