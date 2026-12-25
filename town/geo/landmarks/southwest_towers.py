"""The five 22-storey towers of UMass Southwest (Hugh Stubbins & Associates, 1964-68), one module fitted to each ring.

KNOWN (records and text sources, read 2026-12): footprint ring and roof-top height 64-65.5 m (records; one web
listing says 84.1 m, not used); 22 storeys; red brick with concrete, the ground level of concrete with the towers
lifted on pilotis; deep "subtracted" terraces on the facades marking shared rooms; each tower is three stacked
houses of about seven floors; concrete sun-shading is part of the Southwest vocabulary.
INFERRED: bay count and window size (from the ring lengths and room sizes); where the terraces sit (one two-storey
void per house on each long face, plus lounge glazing in the end recesses); narrow slit windows on the end piers;
thicker concrete bands between houses; brick piers between the bays and precast panels under the
windows; a concrete-faced top storey with fins and cornice; blank stair ends; a lift penthouse and overrun.
INVENTED: lobby plan, door and service positions, canopy, roof plant, colours and tones."""
import math,numpy as np
NAME='southwest_towers'
IDS=['toa-10237','toa-10278','toa-10212','toa-10417','toa-10455']
BRICK=['#8e4c3b','#935140','#884737']; CONC='#b7b0a1'; CONC2='#a49d8f'; CONC3='#c4beb0'; DARK='#4b4d4e'; ALU='#8b9092'
GLASS=['#27323b','#2d3a44','#25303a','#394650','#2a353d']; BLIND=['#8f897a','#6f7372']
CONCOURSE=(-1150.,-800.)          # middle of the Southwest court (x, north); the main doors face it
G0=4.6                            # ground storey
def rnd(*a):
    h=2166136261
    for v in a:h=((h^(int(v)&0xffffffff))*16777619)&0xffffffff
    return h>>7

class Face:
    """One ring edge: u along it (left to right seen from outside), d outward, z up."""
    def __init__(s,m,p0,p1,k0,k1):
        s.m=m;s.p0=np.array(p0,float);v=np.array(p1,float)-s.p0;s.L=float(np.linalg.norm(v));s.t=v/s.L;s.n=np.array([s.t[1],-s.t[0]]);s.k0,s.k1=k0,k1
    def P(s,u,d,z):
        q=s.p0+s.t*u+s.n*d;return (q[0],q[1],z)
    def q(s,u0,u1,z0,z1,slot,col,d=0.):
        if u1-u0>1e-3 and z1-z0>1e-3:s.m.poly([s.P(u0,d,z0),s.P(u1,d,z0),s.P(u1,d,z1),s.P(u0,d,z1)],slot,col)
    def reveals(s,u0,u1,z0,z1,r,slot,col,sill=True):
        P=s.P;m=s.m
        m.poly([P(u0,0,z0),P(u0,-r,z0),P(u0,-r,z1),P(u0,0,z1)],slot,col)
        m.poly([P(u1,-r,z0),P(u1,0,z0),P(u1,0,z1),P(u1,-r,z1)],slot,col)
        m.poly([P(u0,0,z1),P(u0,-r,z1),P(u1,-r,z1),P(u1,0,z1)],slot,col)
        if sill:m.poly([P(u0,-r,z0),P(u0,0,z0),P(u1,0,z0),P(u1,-r,z0)],slot,col)
    def ledge(s,z0,z1,d,col,slot='concrete',under=True,top=True):
        """Band round the corner, mitred with its neighbours."""
        P=s.P;m=s.m;a0,a1=-d*s.k0,s.L+d*s.k1
        m.poly([P(a0,d,z0),P(a1,d,z0),P(a1,d,z1),P(a0,d,z1)],slot,col)
        if under:m.poly([P(0,0,z0),P(s.L,0,z0),P(a1,d,z0),P(a0,d,z0)],slot,col)
        if top:m.poly([P(a0,d,z1),P(a1,d,z1),P(s.L,0,z1),P(0,0,z1)],slot,col)
    def block(s,u0,u1,d0,d1,z0,z1,slot,col,skip=''):
        """Box on the face. skip: l r u d f"""
        P=s.P;m=s.m
        if 'f' not in skip:s.q(u0,u1,z0,z1,slot,col,d1)
        if 'l' not in skip:m.poly([P(u0,d0,z0),P(u0,d1,z0),P(u0,d1,z1),P(u0,d0,z1)],slot,col)
        if 'r' not in skip:m.poly([P(u1,d1,z0),P(u1,d0,z0),P(u1,d0,z1),P(u1,d1,z1)],slot,col)
        if 'u' not in skip:m.poly([P(u0,d1,z1),P(u1,d1,z1),P(u1,d0,z1),P(u0,d0,z1)],slot,col)
        if 'd' not in skip:m.poly([P(u0,d0,z0),P(u1,d0,z0),P(u1,d1,z0),P(u0,d1,z0)],slot,col)

def layout(L):
    """Window columns of one edge as (u0,u1,kind)."""
    if L>20:
        n=9;e=.55;w=(L-2*e)/n
        return [(e+i*w+(w-1.65)/2,e+i*w+(w+1.65)/2,'room') for i in range(n)]
    if L>5.8:return [(.55,L-.55,'lounge')]
    if L>4.4:return [(L/2-.45,L/2+.45,'stair')]          # blank stair end, one slit at the half landings
    if L>3:return [(L/2-.45,L/2+.45,'slit')]
    return []

def build(b,lod,m,pieces):
    R=[tuple(p) for p in b['ring']];N=len(R);H=b['height'];tid=int(b['id'].split('-')[1])
    E=[np.subtract(R[(i+1)%N],R[i]) for i in range(N)];EL=[float(np.linalg.norm(e)) for e in E]
    turn=[math.atan2(E[i-1][0]*E[i][1]-E[i-1][1]*E[i][0],float(E[i-1]@E[i])) for i in range(N)]
    K=[math.tan(t/2) for t in turn]
    F=[Face(m,R[i],R[(i+1)%N],K[i],K[(i+1)%N]) for i in range(N)]
    zr=H-4.6;fh=(zr-G0)/21;Z=lambda k:G0+k*fh          # floor k = 0..20 above the ground storey; zr = main roof
    longs=sorted(range(N),key=lambda i:-EL[i])[:2]
    toC=np.array([CONCOURSE[0]-b['origin'][0],CONCOURSE[1]+b['origin'][1]])
    front=max(longs,key=lambda i:float(F[i].n@toC));back=[i for i in longs if i!=front][0]
    # ---- upper storeys
    for i,f in enumerate(F):
        cols=layout(f.L);L=f.L
        voidcol={front:4,back:3}.get(i)
        if voidcol is not None:      # the terrace stack takes two bays
            cols[voidcol:voidcol+2]=[(cols[voidcol][0],cols[voidcol+1][1],'lounge')]
        isvoid=lambda c,k:voidcol==c and k%7 in(2,3) and k<20
        # brick (or concrete crown) between the window columns
        edges=[0]+[v for c in cols for v in c[:2]]+[L]
        for j in range(0,len(edges),2):
            u0,u1=edges[j],edges[j+1]
            for h in range(1 if lod else 3):
                z0,z1=(Z(0),Z(20)) if lod else (Z(7*h),Z(7*h+7) if h<2 else Z(20))
                f.q(u0,u1,z0,z1,'brick',BRICK[(j//2+h+i)%3 if len(cols)>2 else (h+1)%3])
            f.q(u0,u1,Z(20),zr,'concrete',CONC3)
        for c,(u0,u1,kind) in enumerate(cols):
            if lod:        # far: one wall strip per house, the panes laid just in front of it
                for h_ in range(3):
                    z0,z1=Z(7*h_),Z(7*h_+7) if h_<2 else Z(20)
                    f.q(u0,u1,z0,z1,*(('concrete',CONC2) if kind in('lounge','stair') else ('brick','#92685b')))     # brick and panel, averaged
                f.q(u0,u1,Z(20),zr,'concrete',CONC3)
            prev=Z(0);k=0
            while k<21:
                crown=k==20
                if isvoid(c,k):
                    a,z=Z(k)+.1,Z(k+2)-.25
                    if lod==0:f.q(u0,u1,prev,a,'brick',BRICK[0]);prev=z
                    if lod==0:
                        r=1.7
                        f.reveals(u0,u1,a,z,r,'concrete',CONC2)
                        f.q(u0,u1,a,z,'glass',GLASS[3],-r)
                        for x in (u0+.55,(u0+u1)/2,u1-.55):f.block(x-.035,x+.035,-r,-r+.05,a,z,'metal',ALU,skip='ud')
                        f.q(u0,u1,Z(k+1)-.12,Z(k+1)+.1,'concrete',CONC,-r+.07)
                        f.block(u0,u1,-.28,-.06,a,a+1.05,'concrete',CONC3,skip='lrd')
                    else:
                        f.q(u0,u1,a,z,'glass','#1d242a',.03)
                    k+=2;continue
                if kind=='room':z0,z1=Z(k)+.82,Z(k)+2.32
                elif kind=='slit':z0,z1=Z(k)+.75,Z(k)+2.2
                elif kind=='stair':z0,z1=Z(k)+1.35,Z(k)+2.45
                else:z0,z1=Z(k)+.5,Z(k)+2.42
                if crown and kind!='stair':z0,z1=Z(k)+.55,Z(k)+2.25
                h=rnd(tid,i,c,k)
                gc=BLIND[h%2] if h%11==0 else GLASS[h%5]
                slot,col=('concrete',CONC3) if k-1>=20 else ('brick',BRICK[(c+k//7+i)%3])
                if kind=='lounge':slot,col='concrete',(CONC if k%7 in(2,3) else CONC2)
                if kind=='stair' and k<20:slot,col='concrete',CONC2          # the stair reads as one concrete strip
                if lod:
                    f.q(u0,u1,z0,z1,'glass',gc,.03);k+=1;continue
                if crown:
                    f.q(u0,u1,prev,Z(20),'brick',col);f.q(u0,u1,Z(20),z0,'concrete',CONC3)
                else:f.q(u0,u1,prev,z0,slot,col)
                prev=z1
                if lod==0:
                    r=.55 if kind=='lounge' else .5 if crown else .3
                    if kind=='room' and not crown and 0<k:     # precast panel under each window: with the piers it makes the grid
                        f.q(u0,u1,Z(k)-.14,Z(k)+.48,'concrete',(CONC,CONC2,CONC)[k//7],.035)
                    f.reveals(u0,u1,z0,z1,r,'concrete',CONC2)
                    f.q(u0,u1,z0,z1,'glass',gc,-r)
                    if kind=='room':
                        x=u0+1.05 if (c+k)%2 else u0+.6
                        f.q(x-.03,x+.03,z0,z1,'metal',ALU,-r+.025)
                        f.block(u0-.1,u1+.1,0,.09,z0-.12,z0,'concrete',CONC,skip='lr')
                    elif kind=='lounge':
                        n=max(2,int((u1-u0)/1.1))
                        for q in range(1,n):
                            x=u0+(u1-u0)*q/n;f.q(x-.035,x+.035,z0,z1,'metal',ALU,-r+.025)
                    else:f.block(u0-.06,u1+.06,0,.07,z0-.1,z0,'concrete',CONC,skip='lr')
                k+=1
            if lod==0:f.q(u0,u1,prev,zr,'concrete',CONC3)
        # concrete: transfer slab over the pilotis, house bands, floor edges, crown
        f.ledge(Z(0)-.6,Z(0)+.12,.32,CONC)
        for k in (7,14):f.ledge(Z(k)-.22,Z(k)+.24,.24,CONC3,under=lod==0,top=lod==0)
        f.ledge(Z(20)-.15,Z(20)+.2,.3,CONC,under=lod==0,top=lod==0)
        # brick piers standing proud between the bays, and deeper fins round the concrete top storey
        for j in range(len(cols)-1):
            x=(cols[j][1]+cols[j+1][0])/2
            if voidcol not in(j,j+1):
                if lod:f.q(x-.3,x+.3,Z(0)+.12,Z(20)-.15,'brick',BRICK[1],.2)
                else:f.block(x-.3,x+.3,0,.2,Z(0)+.12,Z(20)-.15,'brick',BRICK[(j+i)%3],skip='ud')
            if lod==0:f.block(x-.19,x+.19,0,.36,Z(20)+.2,zr-.05,'concrete',CONC3,skip='ud')
        if lod==0:
            # brise-soleil fins framing the terrace stack
            if voidcol is not None:
                u0,u1=cols[voidcol][:2]
                for x in (u0-.3,u1+.1):f.block(x,x+.2,0,.45,Z(0)+.12,Z(20)-.15,'concrete',CONC3,skip='ud')
        f.ledge(zr-.05,zr+.22,.45,CONC3,under=lod==0)          # crown cornice
        # parapet and coping
        f.q(0,L,zr,zr+.75,'concrete',CONC3)
        f.ledge(zr+.75,zr+.95,.1,CONC,top=False)
        if lod:continue
        a,b_=.3*f.k0,L-.3*f.k1
        m.poly([f.P(b_,-.3,zr),f.P(a,-.3,zr),f.P(a,-.3,zr+.95),f.P(b_,-.3,zr+.95)],'concrete',CONC2)
        m.poly([f.P(-.1*f.k0,.1,zr+.95),f.P(L+.1*f.k1,.1,zr+.95),f.P(b_,-.3,zr+.95),f.P(a,-.3,zr+.95)],'concrete',CONC)
    m.poly([(x,y,zr) for x,y in R],'roof_membrane','#6d6b66')
    m.poly([(x,y,G0-.6) for x,y in R][::-1],'concrete',CONC2)       # soffit over the pilotis
    # ---- local frame along the slab
    t=F[longs[0]].t.copy()
    if t[0]<-1e-9 or (abs(t[0])<.3 and t[1]<0):t=-t
    w=np.array([-t[1],t[0]]);U=[np.dot(p,t) for p in R];V=[np.dot(p,w) for p in R]
    cu,cv=(min(U)+max(U))/2,(min(V)+max(V))/2
    W=lambda u,v:t*(cu+u)+w*(cv+v)
    def rect(u0,u1,v0,v1):
        C=[W(u0,v0),W(u1,v0),W(u1,v1),W(u0,v1)]
        return [Face(m,C[i],C[(i+1)%4],1,1) for i in range(4)]
    def top(u0,u1,v0,v1,z,slot,col):m.poly([(*W(u0,v0),z),(*W(u1,v0),z),(*W(u1,v1),z),(*W(u0,v1),z)],slot,col)
    def lump(u0,u1,v0,v1,z0,z1,slot,col):
        for f in rect(u0,u1,v0,v1):f.q(0,f.L,z0,z1,slot,col)
        top(u0,u1,v0,v1,z1,slot,col)
    # ---- roof: lift and stair penthouse, plant
    lump(-5.6,4.4,-4.2,4.2,zr,H-1.2,'concrete',CONC)
    lump(-6.0,4.8,-4.6,4.6,H-1.2,H-.85,'concrete',CONC3)
    lump(-8.2,-5.0,-3.0,3.0,zr,H,'concrete',CONC3)          # lift overrun, the tallest point
    lump(-1.5,3.0,-2.4,2.4,H-.85,H-.1,'metal_panel','#8d9293')
    lump(6.6,9.6,-2.6,2.2,zr,zr+1.7,'metal_panel','#8d9293')
    lump(-10.4,-8.0,1.0,4.6,zr,zr+1.2,'metal_panel','#9a9d9b')
    if lod==0:
        for f in rect(-5.6,4.4,-4.2,4.2):
            for q in range(int(f.L//2.4)):
                u=.7+q*2.4
                f.q(u,u+1.4,zr+1.1,zr+2.6,'metal',DARK,.02)
                for s in range(5):f.block(u,u+1.4,.02,.09,zr+1.2+s*.28,zr+1.28+s*.28,'metal',ALU,skip='lr')
        for u,v in ((7.2,5),(9,-5.5),(-9,-5),(-7.6,-6.4),(2,-7),(-2,6.6),(10.2,4)):
            lump(u-.35,u+.35,v-.35,v+.35,zr,zr+.55,'metal','#7f8486')
        m.tube((*W(-6.6,0),H),(*W(-6.6,0),H+1.6),.07,.04,n=5,slot='metal',color=DARK)
    # ---- ground storey: recessed lobby behind the pilotis
    lu,lv=11.3,7.4;zc=G0-.6
    fr=rect(-lu,lu,-lv,lv)
    mainside=max((0,2),key=lambda i:float(fr[i].n@F[front].n));rear=2-mainside
    for i,f in enumerate(fr):
        f.q(0,f.L,-1.2,.45,'concrete',CONC2,0)
        service=i==rear
        if service:
            f.q(0,f.L,.45,zc,'brick',BRICK[2])
            f.q(.8,f.L-.8,3.15,3.7,'glass',GLASS[0],.02)
            if lod==0:
                for q in range(15):
                    x=.8+q*(f.L-1.6)/14;f.block(x-.05,x+.05,.02,.08,3.15,3.7,'concrete',CONC2,skip='ud')
                f.block(.6,f.L-.6,0,.12,3.05,3.15,'concrete',CONC,skip='lr');f.block(.6,f.L-.6,0,.12,3.7,3.8,'concrete',CONC,skip='lr')
        elif i in(1,3):
            f.q(0,f.L*.55,.45,zc,'brick',BRICK[0]);f.q(f.L*.55,f.L,.45,3.3,'glass',GLASS[1]);f.q(f.L*.55,f.L,3.3,zc,'concrete',CONC)
        else:
            f.q(0,f.L,.45,3.3,'glass',GLASS[1]);f.q(0,f.L,3.3,zc,'concrete',CONC)
        if i==mainside:      # lit lobby either side of the doors, whole panes between mullions
            n=max(2,round(f.L/1.5));w_=f.L/n
            for q in range(n):
                if 1.9<abs((q+.5)*w_-f.L/2)<6.5:
                    f.q(q*w_+.05,(q+1)*w_-.05,.55,2.46,'lit_glass','#a8966c' if q%3 else '#94886a',.02)
                    f.q(q*w_+.05,(q+1)*w_-.05,2.6,3.2,'lit_glass','#8f8466',.02)
        if lod==0 and not service:
            x0=f.L*.55 if i in(1,3) else 0
            n=max(2,round((f.L-x0)/1.5))
            for q in range(n+1):
                x=x0+(f.L-x0)*q/n
                if i==mainside and abs(x-f.L/2)<1.9:continue
                f.block(max(x0,x-.04),min(f.L,x+.04),0,.09,.45,3.3,'metal',DARK,skip='ud')
            for z in (.45,2.5,3.24):
                for a,c in (((x0,f.L/2-1.85),(f.L/2+1.85,f.L)) if i==mainside else ((x0,f.L),)):
                    f.block(a,c,0,.07,z,z+.06,'metal',DARK,skip='lr')
    # paving under the slab, downstand beams and lamps in the soffit, planter benches
    m.poly([(x,y,.04) for x,y in R],'concrete','#8f8b82')
    if lod==0:
        for u in (-10.2,-6.1,-2.0,2.0,6.1,10.2):
            for f in rect(u-.22,u+.22,-9.6,9.6)[1::2]:f.q(0,f.L,zc-.45,zc,'concrete',CONC)
            m.poly([(*W(u-.22,v),zc-.45) for v in(-9.6,9.6)]+[(*W(u+.22,v),zc-.45) for v in(9.6,-9.6)],'concrete',CONC3)
        for u in (-8.1,-4.0,4.0,8.1):
            for v in (-8.6,8.6):
                m.poly([(*W(u+a,v+c),zc-.02) for a,c in((-.35,-.35),(-.35,.35),(.35,.35),(.35,-.35))],'lit_glass','#d8cfa8')
    # main doors, canopy, steps and lamps
    f=fr[mainside];F0=F[front]
    mid=f.p0+f.t*f.L/2;ring_d=float((F0.p0-mid)@f.n)         # lobby wall to tower face
    ent=Face(m,mid-f.t*3.2,mid+f.t*3.2,1,1);u=3.2
    # pilotis on the face line, at the bay divisions
    for i,f in enumerate(F):
        cols=layout(f.L)
        if f.L>20:xs=[.55+k*(f.L-1.1)/9 for k in (0,2,4,5,7,9)]
        elif f.L>4.4:xs=[.45,f.L-.45]
        else:xs=[]
        if lod and f.L<20:continue
        for x in xs:
            if i==front and abs(float((f.p0+f.t*x-mid)@f.t))<4.2:continue       # keep the doorway clear
            f.block(x-.32,x+.32,-.75,-.08,-1.2,zc,'concrete',CONC,skip='ud')
            if lod==0:
                f.block(x-.42,x+.42,-.85,-.0,-1.2,.18,'concrete',CONC2,skip='d')
    ent.block(u-3.4,u+3.4,0,ring_d+2.4,3.25,3.55,'concrete',CONC3)
    ent.block(0,6.4,0,ring_d+.7,-1.2,.12,'concrete',CONC2,skip='d')
    if lod==0:
        ent.block(.4,6.0,ring_d+.7,ring_d+1.05,-1.2,.04,'concrete',CONC,skip='d')
        for x in (.15,6.25):m.tube(ent.P(x,ring_d+2.15,.1),ent.P(x,ring_d+2.15,3.3),.09,n=8,slot='metal',color=DARK,caps=False)
        yaw=math.atan2(ent.n[0],-ent.n[1])
        pos=lambda g,x,d,z:g.P(x,d,z)
        pieces.append(('entry_glass',*pos(ent,u,.02,.12),yaw,1,1))
        for x in (u-2.05,u+1.85):ent.block(x,x+.2,0,.3,.12,3.25,'concrete',CONC,skip='ud')     # portal round the doors
        ent.block(u-1.85,u+1.85,0,.3,2.98,3.25,'concrete',CONC,skip='lr')
        for x in (u-2.5,u+2.5):pieces.append(('sconce',*pos(ent,x,.12,2.1),yaw,1,1))
        for k in range(5):                  # bike hoops under the slab, beside the doors
            x=8.6+k*.8
            for d0 in (.45,1.25):m.tube(ent.P(x,d0,-.05),ent.P(x,d0,.85),.03,n=5,slot='metal',color=ALU,caps=False)
            m.tube(ent.P(x,.45,.85),ent.P(x,1.25,.85),.03,n=5,slot='metal',color=ALU,caps=False)
        for x in (-5.4,9.6+1.2):               # planter walls with timber seats by the entrance
            ent.block(x,x+2.6,ring_d-.1,ring_d+.6,-1.2,.5,'brick',BRICK[2],skip='d')
            ent.block(x-.05,x+2.65,ring_d-.15,ring_d+.65,.5,.58,'concrete',CONC3,skip='d')
        g=fr[rear];gy=math.atan2(g.n[0],-g.n[1])
        for x in (3.0,g.L-4.0):pieces.append(('service_door',*pos(g,x,.02,.12),gy,1,1))
        pieces.append(('sconce',*pos(g,4.2,.02,2.3),gy,1,1))
        g.block(2.2,3.8,0,1.2,-1.2,.12,'concrete',CONC2,skip='d');g.block(g.L-4.8,g.L-3.2,0,1.2,-1.2,.12,'concrete',CONC2,skip='d')
        for x0 in (6.0,8.4,g.L-8.6):                                   # intake louvres
            g.q(x0,x0+1.8,1.0,2.9,'metal',DARK,.03)
            for s in range(8):g.block(x0,x0+1.8,.03,.11,1.08+s*.23,1.14+s*.23,'metal',ALU,skip='lr')
        for x in (5.3,12.4,g.L-1.2):g.block(x,x+.14,.0,.14,.1,zc,'metal','#6f7374',skip='ud')
        g.block(13.2,15.0,0,.5,.45,1.9,'metal_panel','#7e8384',skip='d')      # switchgear
        g.block(15.3,16.1,0,.3,1.0,1.8,'metal_panel','#8d9293')
