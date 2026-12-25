"""Skinner Hall, UMass Amherst (toa-10781).

READ (UMass and Digital Commonwealth pages, text only): new in 1948; now used for nursing, with an addition planned.
 The name fits: a 1940s campus block round a small court.
MEASURED (2015 public laser scan): a west range with a gable roof (ridge 16.05 m) held between two solid 19.1 m chimney
 walls; a cross gable to 14.3 m over the west door; the roof stays level at 13.5 m along its court side; north and
 south wings with hip roofs (eave 10.55 m, ridge 12.85 m, about 0.38 m per metre); an east wing with a nearly flat
 roof, 9.9 to 10.7 m; the court is roofed at 2.9 m with taller equipment on it; a 2.9 m porch on the south side.
MEASURED (record): the outline, including the porch with cut corners and the small steps in the west front.
INFERRED: three storeys of 3.5 m; the main door is under the west gable; the east wing is a later, plainer building.
INVENTED: brick and trim colours, all windows and doors, the door frame, bands, dormer louvre and equipment. No
 photograph or description of the outside was found. Trees hide the south-east corner of the east wing in the scan.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_common import *

NAME='cloud_skinner';IDS=['toa-10781'];A=8
BRICK='#9a5643';BRICK2='#8f4e3c';NEW='#a5654f';LIME='#cfc9b9';ALU='#aeb3b3';PAN='#7e8c8f'
G0={0:[.39,-.18],1:[-.18,-1.57,-1.90,-1.03,-.32,-.49,-.60,-.37],2:[-.37,-.81],3:[-.81,-.70],5:[-.72,-.85],6:[-.85,-.92,-1.04,-1.18,-1.25,-1.14],
 7:[-1.14,-.87,-.83],10:[-.81,-.80,-.74,-.76],14:[-.72,-.67,-.79],15:[-.79,-.73,-.66,-.68],18:[-.75,-.80],21:[-.77,-.75],22:[-.75,-.48],23:[-.48,-.43],24:[-.43,.02],25:[.02,.39]}
EV=10.5
# corners of the west range
CU0,CU1,CV0,CV1=-18.7,-.95,-12.0,10.05;PV,PH=-.85,5.6          # its west gable: centre and half width

def sash(x,w=1.25,low=True,top=True):
    o=[W(x,1.0,-.42,.12,bars=(1,0),head=None,sill=False)] if low else []
    return o+[W(x,w,1.05,3.05,bars=(2,3),head='key'),W(x,w,4.55,6.5,bars=(2,3),head='flat')]+([W(x,w,7.95,9.7,bars=(2,3),head=None)] if top else [])

def rz(u):
    """West range roof across its width, from the scan."""
    return min(16.05,16.05-.72*(-10.3-u)) if u<-10.3 else 16.05 if u<-8.9 else max(13.45,16.05-.65*(u+8.9))

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0)
    N=(-17.88,10.62,CV1-.4,22.6);So=(-17.5,10.9,-24.55,CV0+.4)
    Z=tile(R,[('mid',(-19.2,CU1,CV0,CV1),10.95,dict(top=.4,roof=False)),('north',(-19,10.63,CV1,23),EV,dict(top=0,roof=False)),
        ('south',(-19,10.93,-24.56,CV0),EV,dict(top=0,roof=False)),('porch',(1.5,7,-28,-24.5),2.75,dict(top=.2)),
        ('court',(CU1,9.45,CV0,CV1),2.85,dict(top=.1))],('east',10.2,dict(top=0,roof=False)))
    pat=lambda L,k:[x for x in bays(L,k,.35)]
    def base(f,L,o):
        for z0,z1,d in ((-1.2,.45,.08),(.45,.62,.12)):
            a=f.ends[0]
            for g0,g1 in sorted((w['x0'],w['x1']) for w in o if w['z0']<z1-.01 and w['z1']>z0)+[(f.ends[1],L)]:
                if g0-a>.05:bx(f,a,g0,0,d,z0,z1,LIME if z0>0 else shade(BRICK,.82),'stone' if z0>0 else 'brick','bd')
                a=max(a,g1)
    def look(z,nb,L,s,p0,p1,low):
        n=z['name'];o=[];ex=[];c=BRICK;out=nb is None
        if n in('north','south'):
            if L<2:pass
            elif out:
                k=max(1,round(L/3.15))
                if s=='E':k=1 if L<4 else 2
                for i,x in enumerate(pat(L,k)):
                    if n=='north' and s=='N' and i==k//2:      # side door
                        o+=[W(x,1.7,.12,2.75,door=True,frame=FRAME,head='key')]+sash(x,1.25,False)[1:]
                    elif not(n=='south' and s=='S' and .5<p0[0]+x<7.2):o+=sash(x)
                    else:o+=sash(x,1.25,False)[1:]
                ex.append(lambda f,L:base(f,L,o))
                if n=='north' and s=='N':
                    x=pat(L,k)[k//2]
                    ex.append(lambda f,L:None if lod else (stair(f,x,2.2,.12,-1.05,0,True,LIME),lamp(f,x-1.2,2.3),lamp(f,x+1.2,2.3),bx(f,x-1.15,x+1.15,0,.35,3.15,3.4,LIME)))
            elif nb['name']=='court':o=[w for x in pat(L,max(1,round(L/3))) for w in sash(x,1.25,False)[1:]]
            def eave(f,L):
                e0,e1=f.ends[0]+.02,f.ends[1]-.02;bx(f,e0,e1,0,.1,10.0,10.2,FRAME,'wood');bx(f,e0,e1,0,.24,10.22,10.5,FRAME,'wood','bu')
                if not lod and out and L>8:downpipe(f,.3,9.9);downpipe(f,L-.3,9.9)
            ex.append(eave)
        elif n=='mid':
            if out and s=='W':
                y=(p0[1]-PV,p0[1]-p1[1])                       # walls run from north to south here
                if L>10:
                    cx=p0[1]-PV
                    for x in (cx-7.8,cx+7.4):
                        if 1<x<L-1:o+=[W(x,1.35,z0,z1,bars=(2,3),head=h) for z0,z1,h in ((1.05,3.15,'key'),(4.55,6.6,'flat'),(7.95,9.8,None))]
                    for x in (cx-3.6,cx+3.6):o+=[W(x,1.45,1.05,3.3,bars=(2,4),head='key'),W(x,1.45,4.55,6.8,bars=(2,4),head='flat'),W(x,1.45,7.95,9.9,bars=(2,3),head='flat')]
                    o+=[W(cx,2.3,.12,3.55,door=True,frame=FRAME,depth=.6,leaf='#3d4a40'),W(cx,2.0,4.75,6.9,bars=(4,3),head=None),W(cx,1.6,7.95,9.9,bars=(3,3),head='flat')]
                    def door(f,L):
                        for t in (-1,1):
                            x=cx+t*1.75;bx(f,x-.26,x+.26,0,.3,.12,3.71,LIME,'stone','bd');bx(f,x-.33,x+.33,0,.36,3.7,3.84,LIME,'stone')
                        bx(f,cx-2.15,cx+2.15,0,.38,3.855,4.24,LIME,'stone');bx(f,cx-2.3,cx+2.3,0,.5,4.25,4.42,LIME,'stone')
                        for t in (-1,1):bx(f,cx+t*5.45-.3,cx+t*5.45+.3,0,.14,.62,10.55,'#a35f4b','brick','bdu')
                        if lod:return
                        bx(f,cx-2.6,cx+2.6,0,1.5,-1.2,.11,LIME,'concrete','bd');stair(f,cx,4.4,.12,-.78,1.5,True,LIME)
                        for t in (-1,1):lamp(f,cx+t*2.4,2.5);bench(f,cx+t*4.6,.7,-.75)
                        bikes(f,cx+7,6,1.3,-.8)
                    ex.append(door);ex.append(lambda f,L:base(f,L,o))
                else:ex.append(lambda f,L:base(f,L,()))
                ex.append(lambda f,L:(bx(f,f.ends[0],f.ends[1],0,.1,10.55,10.8,FRAME,'wood'),bx(f,f.ends[0],f.ends[1],0,.26,10.8,11.1,FRAME,'wood')))
            elif not out and nb['name']=='court':
                def up(f,L):                                   # the court side goes up to 13.4 m, a storey more
                    oo=[W(x,1.25,z0,z1,bars=(2,3),head=None) for x in pat(L,6) for z0,z1 in ((4.55,6.5),(7.95,9.7),(11.3,12.7))]
                    wall(f,L,2.8,13.4,BRICK,oo,lod);bx(f,0,L,0,.22,13.15,13.42,FRAME,'wood')
                face(m,p0,p1,up);return None
            elif not out or L>2:return None                     # short returns of the front wall stay
        elif n=='porch':
            k=L>2
            if s=='S' and k:o=[W(L/2,1.7,.0,2.35,door=True,frame=FRAME,head=None)]
            elif L>1:o=[W(L/2,.7,.4,2.3,bars=(1,3),head=None)]
            ex.append(lambda f,L:bx(f,0,L,0,.12,2.35,2.55,FRAME,'wood'))
            if s=='S' and k:ex.append(lambda f,L:None if lod else (stair(f,L/2,2.0,0,-.8,0,True,LIME),lamp(f,L/2+1.05,1.95)))
        elif n=='court':return None
        elif n=='east':
            c=NEW
            if L<1.2:pass
            elif L>6 or (out and L>3.5):
                k=max(1,round(L/3.6));w=L/k
                for i,x in enumerate(pat(L,k)):
                    for j,z0 in enumerate((1.0,4.4,7.8)):
                        o.append(W(x,w-1.05,z0,z0+1.95,bars=(2,1),head=None,frame=ALU,glass=GLASS2))
                    if out and s=='N' and i==0:o=[v for v in o if v['z0']>3]+[W(x,1.9,-.15,2.6,door=True,frame=ALU,leaf='#4c5457')]
                def bands(f,L):
                    if s in'EN' and out:base(f,L,o)
                    for j,z0 in enumerate((3.05,6.45)):
                        for x in pat(L,k):q(f,x-(w-1.05)/2,x+(w-1.05)/2,z0+.02,z0+1.18,.025,PAN,'metal_panel')
                    if lod:return
                    for i in range(1,k):x=.35+(L-.7)/k*i;bx(f,x-.2,x+.2,0,.16,.62,9.85,'#ab6b55','brick','bdu')
                    if out and s=='N':
                        x=pat(L,k)[0];stair(f,x,2.4,-.15,-.75,0,False,LIME);bx(f,x-1.5,x+1.5,0,1.3,2.8,2.98,ALU,'metal','b');lamp(f,x+1.3,2.2)
                    if out and s=='E':downpipe(f,.4,9.7);downpipe(f,L-.4,9.7)
                ex.append(bands)
        if out:o[:]=clear(o,p0,p1,g)
        if out and n=='east':                                  # the ground dips to -1.9 m beside this wing
            for v in range(int(L//3.6)):
                x=1.8+v*3.6;t=x/L;z_=g(p0[0]+(p1[0]-p0[0])*t,p0[1]+(p1[1]-p0[1])*t)
                if z_<-1.25 and x<L-1:o.append(W(x,1.6,-1.0,-.1,bars=(1,0),head=None,frame=ALU,sill=False))
        return dict(color=c,ops=o,extra=lambda f,L:[e(f,L) for e in ex])
    mass(m,Z,lod,-1.2,look,cope=LIME)
    # -------- hip roofs of the wings, hidden where they run into the taller range
    ev=EV
    for (u0,u1,v0,v1) in (N,So):
        # along the wing: ridge parallel to u, hipped both ends
        hip(m,u0,u1,v0,v1,ev,.378,12.87,.4,lod=lod,sides='EN' if v0>0 else 'ES')
        # the west part climbs higher: a second hip with its ridge along v, running into the chimney wall
        x0,x1=u0-.4,-.9;e=ev-.4*.378;t=13.05;k=(t-e)/.378
        if v0>0:
            y0,y1=CV1,v1+.4;P=[[(x0,y1,e),(x0,y0,e),(x0+k,y0,t),(x0+k,y1-k,t)],[(x1,y1,e),(x0,y1,e),(x0+k,y1-k,t),(x1-k,y1-k,t)],[(x1,y0,e),(x1,y1,e),(x1-k,y1-k,t),(x1-k,y0,t)],[(x0+k,y0,t),(x1-k,y0,t),(x1-k,y1-k,t),(x0+k,y1-k,t)]]
        else:
            y0,y1=v0-.4,CV0;P=[[(x0,y1,e),(x0,y0,e),(x0+k,y0+k,t),(x0+k,y1,t)],[(x0,y0,e),(x1,y0,e),(x1-k,y0+k,t),(x0+k,y0+k,t)],[(x1,y0,e),(x1,y1,e),(x1-k,y1,t),(x1-k,y0+k,t)],[(x0+k,y0+k,t),(x1-k,y0+k,t),(x1-k,y1,t),(x0+k,y1,t)]]
        for i,p in enumerate(P):m.poly([(x,y,z+.02) for x,y,z in p],'roof_slate',SLATE)
        s_=[(x0,y1,e+.02),(x0,y1,e-.26),(x0,y0,e-.26),(x0,y0,e+.02)];m.poly(s_,'wood',FRAME)
    # -------- west range
    ue=CU0-.45;S_=[ue,-10.3,-8.9,-4.9,CU1+.05];zz=[rz(ue),16.05,16.05,13.45,13.45]
    for a,b_,za,zb in zip(S_,S_[1:],zz,zz[1:]):
        m.poly([(a,CV0+.3,za),(b_,CV0+.3,zb),(b_,CV1-.3,zb),(a,CV1-.3,za)],'roof_slate' if za!=zb or za>16 else 'roof_membrane',SLATE if za!=zb or za>16 else MEMB)
    m.poly([(ue,CV1-.3,zz[0]-.26),(ue,CV0+.3,zz[0]-.26),(ue,CV0+.3,zz[0]),(ue,CV1-.3,zz[0])],'wood',FRAME)
    for v,s in ((CV0,-1),(CV1,1)):                              # end walls standing above the wings, with a stone coping
        pr=[(CU0,11.0),(-10.3,16.35),(-8.9,16.35),(-4.9,13.75),(CU1,13.75)]
        for (a,za),(b_,zb) in zip(pr,pr[1:]):
            w_=v+s*.015;O=[(a,w_,10.3),(b_,w_,10.3),(b_,w_,zb),(a,w_,za)];I=[(x,v-s*.35,z) for x,_,z in O]
            m.poly(O if s<0 else O[::-1],'brick',BRICK2);m.poly(I[::-1] if s<0 else I,'brick',BRICK2)
            c0,c1=(v-.35-.05,v+.05) if s>0 else (v-.05,v+.35+.05)
            m.poly([(a,c0,za),(b_,c0,zb),(b_,c1,zb),(a,c1,za)],'stone',LIME)
            if lod:continue
            for y,t in ((c0,-1),(c1,1)):
                p=[(a,y,za-.16),(b_,y,zb-.16),(b_,y,zb),(a,y,za)];m.poly(p if t<0 else p[::-1],'stone',LIME)
        y0,y1=sorted((v+s*.42,v-s*1.0))                         # twin stacks joined by a solid wall
        m.box(-12.75,-6.45,y0,y1,12.4,19.1,'brick',BRICK,'du' if not lod else 'd')
        if not lod:
            m.box(-12.9,-6.3,y0-.12,y1+.12,18.55,18.8,'stone',LIME,'');m.box(-12.85,-6.35,y0-.1,y1+.1,19.1,19.28,'stone',LIME,'')
            for u in (-12.1,-11.3,-10.5,-8.7,-7.9,-7.1):m.tube((u,(y0+y1)/2,19.28),(u,(y0+y1)/2,19.62),.17,.13,8,'brick','#9c5a44')
            for u in (-12.0,-7.2):
                p=[(u-.5,0,14),(u+.5,0,14),(u+.5,0,18.3),(u-.5,0,18.3)];y=v+s*.42+s*.03
                p=[(x,y,z) for x,_,z in p];m.poly(p if s<0 else p[::-1],'brick','#a35f4b')
    # west gable over the door
    e,r=11.72,14.35;t=(r-e)/PH;u1=-12.9
    for sg in (-1,1):
        ya=PV+sg*(PH+.35);za=e-.35*t
        p=[(CU0-.55,ya,za),(u1,ya,za),(u1,PV,r),(CU0-.55,PV,r)];m.poly(p if sg<0 else p[::-1],'roof_slate',SLATE2)
        p=[(CU0-.55,ya,za-.24),(CU0-.55,PV,r-.24),(CU0-.55,PV,r),(CU0-.55,ya,za)];m.poly(p[::-1] if sg<0 else p,'wood',FRAME)
        if not lod:
            p=[(CU0-.55,ya,za-.24),(CU0,ya,za-.24),(CU0,PV,r-.24),(CU0-.55,PV,r-.24)];m.poly(p[::-1] if sg<0 else p,'wood',FRAME)
        p=[(CU0-.55,ya,za-.24),(CU0-.55,ya,za),(-15,ya,za),(-15,ya,za-.24)];m.poly(p[::-1] if sg<0 else p,'wood',FRAME)
    m.poly([(CU0-.12,PV+PH,11.1),(CU0-.12,PV-PH,11.1),(CU0-.12,PV-PH,e-.1),(CU0-.12,PV,r-.12),(CU0-.12,PV+PH,e-.1)],'brick',BRICK)
    if not lod:
        C=[(PV+.62*math.cos(i*math.pi/6),12.55+.62*math.sin(i*math.pi/6)) for i in range(12)];O=[(PV+.85*math.cos(i*math.pi/6),12.55+.85*math.sin(i*math.pi/6)) for i in range(12)]
        m.poly([(CU0-.15,v,z) for v,z in C[::-1]],'glass',GLASS)
        for i in range(12):j=(i+1)%12;m.poly([(CU0-.18,*C[j]),(CU0-.18,*O[j]),(CU0-.18,*O[i]),(CU0-.18,*C[i])],'stone',LIME)
        for dv,dz in ((1,0),(0,1)):
            m.poly([(CU0-.17,PV+dv*.6+dz*.03,12.55-dz*.6-dv*.03),(CU0-.17,PV-dv*.6-dz*.03,12.55-dz*.6-dv*.03),(CU0-.17,PV-dv*.6-dz*.03,12.55+dz*.6+dv*.03),(CU0-.17,PV+dv*.6+dz*.03,12.55+dz*.6+dv*.03)],'wood',FRAME)
    m.box(-14.4,-11.9,.55,3.5,13.2,15.42,'metal_panel','#7f8587','d')
    if not lod:face(m,(-14.4,3.5),(-14.4,.55),lambda f,L:louvre(f,L/2,2.2,14.0,15.2))
    # -------- east wing: one shallow plane, low towards the court
    a=(9.42,10.8,18.62);za=(9.9,10.2,10.62);ez=Polygon(R)
    for u0,u1,z0,z1 in ((a[0],a[1],za[0],za[1]),(a[1],a[2],za[1],za[2])):
        for p in [y for x in Z if x['name']=='east' for y in parts(x['poly'].intersection(box(u0-(.0 if u0>10 else 1),-40,u1+(1 if u1>18 else 0),40)))]:
            flat(m,p,lambda u,v:z0+(z1-z0)*(u-u0)/(u1-u0)+.06,'roof_membrane',MEMB)
    for x in runs(Z):
        if x[0]['name']!='east' or (x[1] is not None and x[1]['name']!='court'):continue
        def rim(f,L):                                           # metal edge following the slope
            z0,z1=[(za[0]+(za[1]-za[0])*(p[0]-a[0])/(a[1]-a[0]) if p[0]<a[1] else za[1]+(za[2]-za[1])*(p[0]-a[1])/(a[2]-a[1]))+.06 for p in x[2:]]
            if abs(z0-z1)<.02 or not lod:
                f.poly([(0,-.12,9.75),(L,-.12,9.75),(L,-.12,z1+.1),(0,-.12,z0+.1)],'metal',ALU)
                f.poly([(0,-.12,z0+.1),(L,-.12,z1+.1),(L,.25,z1+.1),(0,.25,z0+.1)],'metal',ALU)
                if not lod:f.poly([(0,0,9.75),(L,0,9.75),(L,-.12,9.75),(0,-.12,9.75)],'metal',ALU)
                if not lod:f.poly([(L,.25,z1),(0,.25,z0),(0,.25,z0+.1),(L,.25,z1+.1)],'metal',ALU)
        face(m,x[2],x[3],rim)
    if not lod:
        plant(m,14.5,14,10.4,3,2.2,.9);plant(m,14.6,4,10.4,2.4,1.8,.8)
        for v in (-8,-1,9,20):m.tube((15.8,v,10.3),(15.8,v,10.95),.2,n=8,slot='metal',color=METAL)
        for u,v in ((-6,-17.9),(4,-17.9),(-2,15.9)):m.tube((u,v+1,12.2),(u,v+1,13.1),.16,n=8,slot='metal',color=METAL)
    # equipment on the court roof, as the scan shows
    m.box(4.0,6.0,-.3,2.9,2.85,4.3,'metal_panel','#8f9593','d');m.box(2.4,3.6,-3.6,-1.0,2.85,4.8,'metal_panel','#999e9c','d');m.box(4.9,7.0,-9.2,-7.2,2.85,4.7,'metal_panel','#8f9593','d')
    if not lod:
        for u,v in ((3.5,5.5),(7.4,5.5),(1.6,-7)):m.box(u-.9,u+.9,v-.9,v+.9,2.85,3.2,'glass',GLASS2,'d')
draw.angle=A
build=turned(draw)
