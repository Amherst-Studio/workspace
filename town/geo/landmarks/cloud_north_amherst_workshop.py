"""Service shop of 1946 on Montague Road (toa-5372): one big low black roof behind a flat parapet on the road side, and a
long low wing running back from its north-west corner.

FOUND: no photograph of this building. OpenStreetMap places a towing business at it; nothing shows its name on the walls,
so the board is blank.
MEASURED (public laser scan): main roof 3.85 m at the south eave, 5.45 m ridge (running front to back), 4.7 m at the north;
front parapet 5.65 m; wing gable ridge 4.95 m falling to 2.5 m, rear part of the wing 3.6 to 4.45 m.
SEEN (state aerials 2019 to 2025): black roofs, light wall edges, a small white vent near the back of the main roof, a hatch
near the front, a paved yard with a concrete apron on the road side.
INFERRED: overhead doors on the road side (apron) and to the yard.
MADE UP: wall material and colour, every door and window, lamps, meters, pipes, bollards. No planting.
SEAT: -0.11, the scanned ground lies 0.11 m above the ground file.
"""
import os,sys,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_route9_2_common import *

NAME='cloud_north_amherst_workshop';IDS=['toa-5372'];A=-24.9;SEAT={'toa-5372':-0.11}
WL='#cfccc3';TR='#45464a';RF='#2f3034';DOORC='#75797b';FR='#53575a'
GL=('#2b363b','#384448','#2f3a3d')
MU0,MU1,MV0,MV1=-5.45,15.6,-13.73,7.94
TOP=5.65;RID=.5

def gfile(ring):
    p=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'scan','ground-north-amherst.txt');s=open(p).read().split(f'## {IDS[0]}\n')[1].split('## ')[0]
    return slope(ring,{int(k):[float(x) for x in r.split()] for k,r in re.findall(r'edge (\d+) .*?: (.*)',s)},SEAT[IDS[0]])

def roofz(v):return min(5.44-.112*(RID-v),5.44-.1*(v-RID))

def sectional(x,w,z0,z1,leaf,lod,wicket=False,cols=4,glazed=(1,2,3),rows=4):
    """A sectional door as an opening 18 cm deep whose back is the glass; leafed() draws the door 2 cm in front of it."""
    o=dict(x0=x-w/2,x1=x+w/2,z0=z0,z1=z1,depth=.18,sill=False,head=None,bars=(0,0),frame=leaf,glass='#313e43',leaf=leaf,
           sect=(cols,rows,glazed),wicket=wicket,nostep=True)
    if lod:o.update(door=True,solid=True)
    return o
def leafed(f,o,dp=.16):
    """The door leaf of sectional() with a hole and a thin frame at every pane."""
    cols,rows,glazed=o['sect'];col=o['leaf'];x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];w=(x1-x0)/cols;h=(z1-z0)/rows
    def cell(a,b,c,d,holes):
        """Leaf between a..b and c..d, open at the holes (p,r) side by side."""
        if not holes:q(f,a,b,c,d,-dp,col,'paint');return
        zl,zh=c+.09,d-(.11 if d>z1-.01 else .09)
        q(f,a,b,c,zl,-dp,col,'paint');q(f,a,b,zh,d,-dp,col,'paint');at_=a
        for p,r in holes:
            q(f,at_,p,zl,zh,-dp,col,'paint');at_=r
            for u0,u1,v0,v1 in ((p-.022,p,zl-.022,zh+.022),(r,r+.022,zl-.022,zh+.022),(p,r,zl-.022,zl),(p,r,zh,zh+.022)):
                bx(f,u0,u1,-dp,-dp+.008,v0,v1,shade(col,1.18),'metal','b')
        q(f,at_,b,zl,zh,-dp,col,'paint')
    for i in range(cols):
        a,b=x0+i*w,x0+(i+1)*w;pl=a+(.11 if i==0 else .06);pr=b-(.11 if i==cols-1 else .06)
        for r in range(rows):
            holes=[] if r not in glazed else [(pl,pr)]
            if o['wicket'] and i==0 and r in glazed[:-1]:holes=[(pl,a+.25*w),(a+.42*w,pr-.06)]
            cell(a,b,z0+r*h,z0+(r+1)*h,holes)
    for r in range(1,rows):
        bx(f,x0+(w if o['wicket'] else .1),x1-.1,-dp,-dp+.006,z0+r*h-.012,z0+r*h+.012,shade(col,.75),'metal','b')
    if o['wicket']:                                             # the walk-through door in the first column
        a,b=x0+.32*w,x0+w-.02;top=z0+glazed[-1]*h
        for u0,u1,v0,v1 in ((a,a+.04,z0+.03,top),(b-.04,b,z0+.03,top),(a+.04,b-.04,top-.04,top),(a+.04,b-.04,z0+.03,z0+.07)):
            bx(f,u0,u1,-dp,-dp+.02,v0,v1,shade(col,.8),'metal','b')
        bx(f,b-.11,b-.07,-dp,-dp+.05,z0+1.0,z0+1.14,IRON,'metal','b')
    bx(f,(x0+x1)/2-.12,(x0+x1)/2+.12,-dp,-dp+.05,z0+.14,z0+.2,IRON,'metal','b')

def draw(m,b,lod,pieces):
    g=gfile(uv(b['ring'],A))
    main=Body((MU0-.16,MU1-.02,MV0-.2,MV1+.16),[(0,.112,5.384),(0,-.1,5.49)],slot='roof_membrane',color=RF,trim=TR,thick=.2)
    wing=Body((-13.0,MU0,1.55,14.02),[(0,.43,1.77),(0,-.4,7.91)],slot='roof_membrane',color='#35363a',trim=TR,thick=.14)
    tail=Body([(-24.56,3.12),(-17.09,3.12),(-17.09,1.55),(-13.0,1.55),(-13.0,10.15),(-24.56,10.15)],[(0,.25,2.8),(0,-.25,6.1)],slot='roof_membrane',color='#38393d',trim=TR,thick=.14)
    nook=Body((MU0,-1.14,MV1+.16,14.02),[(0,-.06,3.8)],slot='roof_membrane',color='#35363a',trim=TR,thick=.14)
    for body in (main,wing,tail,nook):body.cheek=('block','#c4c1b8')
    ring=[(MU1,MV1),(-1.29,MV1),(-1.29,13.87),(-5.45,13.87),(-5.45,11.93),(-13.0,11.93),(-13.0,10.0),(-24.41,9.99),(-24.41,3.28),(-16.93,3.28),(-16.93,1.7),(MU0,1.7),(MU0,MV0),(MU1,MV0)]

    def look(z,nb,L,s,p0,p1):
        if z['name']!='front' and s=='E' and abs(p0[0]-MU1)<.1:return None
        u,v=(p0[0]+p1[0])/2,(p0[1]+p1[1])/2
        n='front' if z['name']=='front' else 'main' if (u>MU0-.1 and v<MV1+.1) else 'tail' if u<-13 else 'wing'
        X=along(s,p0);o=[]
        gz=lambda t:g(t,p0[1]) if s in 'NS' else g(p0[0],t)
        def win(t,w,z0,z1,bars=(1,1)):
            x=X(t)
            if x-w/2>.2 and x+w/2<L-.2:o.append(shop(x,w,z0,z1,*bars,FR,glass=GL[int(abs(t*3+z0))%3],sill=False,depth=.13,case=TR))
        def dr(t,glass=False):
            x=X(t)
            if x-.65>.15 and x+.65<L-.15:o.append(dict(door(x,gz(t)+.06,1.0,2.12,DOORC,FR,glass),nostep=False))
        def gar(t,w,h,light=1):
            x=X(t)
            if x-w/2>.2 and x+w/2<L-.2:o.append(sectional(x,w,gz(t)+.03,gz(t)+.03+h,DOORC,lod,False,5,(3,),5))
        if n=='front':
            gar(-8.6,3.6,3.5);gar(-3.6,3.6,3.5);gar(1.4,3.6,3.5);dr(5.2,True);win(6.8,1.2,1.0,2.3)
        elif n=='main' and s=='S':
            for t in (-2.0,3.0,8.0):win(t,1.3,1.5,2.6,(2,1))
            dr(12.6)
        elif n=='main' and s=='W':
            gar(-9.0,3.4,3.3);dr(-4.6);win(-1.6,1.2,1.3,2.5)
        elif n=='main' and s=='N':
            for t in (2.5,7.5,12.0):win(t,1.3,1.8,2.9,(2,1))
        elif n=='wing' and s=='S':
            dr(-10.8,True);win(-8.4,1.0,.95,2.15);win(-6.8,1.0,.95,2.15);win(-15.0,1.0,1.1,2.35);win(-13.2,1.0,1.1,2.35)
        elif n=='tail' and s=='S':
            for t in (-22.4,-19.2,-15.0):win(t,1.0,1.1,2.35)
            dr(-17.6)
        elif n=='tail' and s=='W':win(5.2,1.0,1.1,2.35);win(8.0,1.0,1.1,2.35)
        elif s=='N' and n in('wing','tail'):
            for t in (-21.5,-16.5,-10.5,-7.5):win(t,.9,1.1,2.1)

        def ex(f,L,ops):
            if lod:return
            a,e=f.ends
            for o_ in ops:
                x0,x1,z0,z1=o_['x0'],o_['x1'],o_['z0'],o_['z1'];c=(x0+x1)/2
                if o_.get('sect'):
                    leafed(f,o_)
                    bx(f,x0-.13,x0-.004,0,.05,z0,z1+.004,TR,'paint','bd');bx(f,x1+.004,x1+.13,0,.05,z0,z1+.004,TR,'paint','bd');bx(f,x0-.13,x1+.13,0,.06,z1+.008,z1+.15,TR,'paint','b')
                    for x in (x0-.3,x1+.3):
                        if a+.2<x<e-.2:bollard(f,x,.4)
                elif o_.get('door'):pack(f,c,z1+.25)
            if nb is None:
                if s in 'NS':
                    for x in (a+.4,e-.4):
                        if L>6 and not any(o_['x0']<x+.2 and o_['x1']>x-.2 for o_ in ops):spout(f,x,at(f.top,x)-.25,TR)
                if n=='main' and s=='S':meter(f,X(14.4),None,1);gas(f,X(13.6))
        base=(.3,'concrete','#8b877d') if nb is None else None
        k=dict(color=WL,slot='block',ops=o,base=base,extra=ex)
        if n=='front':return o,ex,base
        return k
    stand(m,tile(ring,[],('all',0,dict(bodies=[main,wing,tail,nook]))),lod,-1.6,look,g=g)

    # the road wall up to its parapet; no roof reaches it, so it is drawn here
    o,ex,base=look(dict(name='front'),None,MV1-MV0,'E',(MU1,MV0),(MU1,MV1))
    def fn(f,L):
        top=[[(0,TOP),(L,TOP)]]
        f.ends=(0,L);f.top=top;f.low=[[(0,-1.0),(L,-1.0)]];f.seam=(False,False);f.g=lambda x,d=.3:g(MU1+d,MV0+x)
        op=upwall(f,f.low,top,WL,o,lod,'block',base)
        ex(f,L,op)
        if lod:return
        for d_ in op:
            if d_.get('door') and not d_.get('nostep'):stoop(f,d_)
        bx(f,-6.6-MV0,-.6-MV0,0,.06,4.1,4.85,'#d9d7cf','paint','b')
    face(m,(MU1,MV0),(MU1,MV1),fn)
    U0=MU1-.3
    lo0,lo1=roofz(MV0)-.25,roofz(MV1)-.25
    m.poly([(U0,MV1,lo1),(U0,RID,roofz(RID)-.25),(U0,MV0,lo0),(U0,MV0,TOP),(U0,MV1,TOP)],'block','#c4c1b8')
    for v,back in ((MV0,False),(MV1,True)):
        z=roofz(v)-.25;P=[(U0,v,z),(MU1,v,z),(MU1,v,TOP),(U0,v,TOP)]
        m.poly(P[::-1] if back else P,'block',WL)
    if lod:m.poly([(U0,MV0,TOP),(MU1,MV0,TOP),(MU1,MV1,TOP),(U0,MV1,TOP)],'paint',TR);painted(m);return
    m.box(U0-.06,MU1+.09,MV0-.05,MV1+.05,TOP+.002,TOP+.16,'paint',TR,'d')
    hatch(m,11.5,4.0,roofz(4.0))
    m.box(-23.2,-22.6,7.2,7.8,4.1,4.55,'paint','#dcddd8','d');m.box(-19.6,-19.25,5.0,5.9,3.95,4.35,'paint','#dcddd8','d')
    m.box(-3.6,-2.4,-.3,.2,5.3,5.62,'paint','#dcddd8','d')
    pipes(m,[(1.0,-5.0),(2.0,4.5),(-9.0,8.0)],4.7,.6)
    painted(m)

def proud(m,d=.015):
    """Trim that lies in the plane of a wall (a roof edge without overhang) is moved out a little, so the two do not flicker."""
    import numpy as np
    def plane(i):
        P=np.array([m.v[k] for k in i],float);n=sum(np.cross(P[k]-P[0],P[k+1]-P[0]) for k in range(1,len(P)-1));l=np.linalg.norm(n);return P,n/l if l>1e-9 else None
    W={}
    for i,s,c,sm in m.f:
        if s in ('block','clapboard','board_batten'):
            P,n=plane(i)
            if n is not None and abs(n[2])<.01:W.setdefault(tuple(np.round(n[:2],2)),[]).append((n@P[0],P.min(0),P.max(0)))
    for j,(i,s,c,sm) in enumerate(m.f):
        if s!='paint':continue
        P,n=plane(i)
        if n is None or abs(n[2])>.01:continue
        for a,lo,hi in W.get(tuple(np.round(n[:2],2)),()):
            if abs(n@P[0]-a)<.004 and ((np.minimum(hi,P.max(0))-np.maximum(lo,P.min(0)))>-.002).all():
                k0=len(m.v);m.v.extend(tuple(p+n*d) for p in P);m.f[j]=(tuple(range(k0,k0+len(P))),s,c,sm);break
def painted(m):m.f=[(i,'paint' if s=='wood' else s,c,sm) for i,s,c,sm in m.f];proud(m)

draw.angle=A
build=turned(draw)
