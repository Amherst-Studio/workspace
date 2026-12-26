"""The room builder. A room script makes a Room from a building record, says what stands where, and saves it; see rooms/lookout.py.

ROOM FRAME  metres. (0,0,0) is the middle of the door at floor level, on the OUTER face of the wall. +Y goes into the building,
+X is to the right of somebody coming in, Z up. Everything is made in this frame; `place` in the JSON carries it to the map.
MODELS face -Y, like the pieces of town/geo/kit: put(..., yaw=0) faces the entrance, yaw counts counter-clockwise from above, in degrees.
WALLS       seen from inside, u runs from left to right, z up, -Y comes into the room: a thing for the wall is a model with its back at y=0."""
import os,sys,json,math,hashlib,inspect,random
import numpy as np
H=os.path.dirname(os.path.abspath(__file__));GEO=os.path.join(H,'..','geo');OUT=os.path.join(H,'out')
# slot: texture, smoothness, metallic, strength of the texture's grey (HDRP _DetailAlbedoScale; 1 if left out). The first five textures are of tex/, the next three of town/geo/tex.
SLOTS=dict(grain=('grain',.42,0,.75),boards=('boards',.5,0),tile=('tile',.7,0),tin=('tin',.4,.1),weave=('weave',.1,0,.8),plaster=('stucco',.15,0,.28),brick=('brick',.18,0),concrete=('concrete',.3,0,.6),
 paint=(None,.45,0),gloss=(None,.82,0),metal=(None,.62,.85),chrome=(None,.9,1),leaf=(None,.35,0),pane=(None,.95,0),glow=(None,.5,0),print=('print',.3,0),sign=('sign',.25,0),decal=('decal',.35,0),mirror=(None,.97,1))
NAMES=list(SLOTS)
SCALE={**json.load(open(GEO+'/tex/scale.json')),**json.load(open(H+'/tex/scale.json'))}
def shade(c,k):return '#'+''.join(f'{max(0,min(255,int(round(int(c[i:i+2],16)*k)))):02x}' for i in(1,3,5))
def mix(a,b,t):return '#'+''.join(f'{int(round(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t)):02x}' for i in(1,3,5))
def kelvin(k):
    k/=100;r=255 if k<=66 else 329.7*(k-60)**-.1332;g=99.47*math.log(k)-161.12 if k<=66 else 288.12*(k-60)**-.0755;b=255 if k>=66 else 0 if k<=19 else 138.52*math.log(k-10)-305.04
    return [round(max(0,min(255,v))/255,3) for v in(r,g,b)]

class Mesh:
    def __init__(s):s.v=[];s.f=[]                      # f: indices, slot, colour, smooth, uv
    def poly(s,P,slot,color,smooth=False,uv=None):
        """Flat face, corners counter-clockwise seen from its front. uv: one pair a corner, for pictures."""
        if slot not in SLOTS:raise ValueError('slot '+slot)
        if isinstance(smooth,list):smooth,uv=False,smooth
        i=len(s.v);s.v+=[tuple(map(float,p)) for p in P];s.f.append((tuple(range(i,i+len(P))),slot,color,smooth,uv))
    def box(s,x0,x1,y0,y1,z0,z1,slot,color,skip='',b=0,uvs=1):
        """skip: faces left out, of l r f(-y) b(+y) d u.  b: chamfer of all edges that show, for things seen close."""
        x0,x1=sorted((x0,x1));y0,y1=sorted((y0,y1));z0,z1=sorted((z0,z1))
        if b:
            b=min(b,(x1-x0)*.45,(y1-y0)*.45,(z1-z0)*.45);X,Y,Z=(x0,x1),(y0,y1),(z0,z1);I=lambda a,k,q:a[k]+(b if k==0 else -b)*q
            sg=lambda k:1 if k else -1
            P=lambda i,j,k,ax:(I(X,i,ax!=0),I(Y,j,ax!=1),I(Z,k,ax!=2));keep=dict(l=(0,0),r=(0,1),f=(1,0),b=(1,1),d=(2,0),u=(2,1));no={keep[c] for c in skip}
            def face(Q,n):
                Q=[np.array(q) for q in Q];c=np.cross(Q[1]-Q[0],Q[2]-Q[0]);s.poly(Q if c@np.array(n)>0 else Q[::-1],slot,color)
            for ax in range(3):
                for k in(0,1):
                    if (ax,k) in no:continue
                    o=[a for a in range(3) if a!=ax];Q=[]
                    for a,c in((0,0),(1,0),(1,1),(0,1)):t=[0,0,0];t[ax]=k;t[o[0]]=a;t[o[1]]=c;Q.append(P(*t,ax))
                    n=[0,0,0];n[ax]=sg(k);face(Q,n)
            for a,c in((0,1),(0,2),(1,2)):
                r=3-a-c
                for i in(0,1):
                    for j in(0,1):
                        if (a,i) in no or (c,j) in no:continue
                        t=[0,0,0];t[a]=i;t[c]=j;n=[0,0,0];n[a]=sg(i);n[c]=sg(j);q=[]
                        for k,ax in((0,a),(1,a),(1,c),(0,c)):t[r]=k;q.append(P(*t,ax))
                        face(q,n)
            if b>=.012:                                                 # the eight small corners; on thinner chamfers nobody sees them
                for i in(0,1):
                    for j in(0,1):
                        for k in(0,1):
                            if (0,i) in no or (1,j) in no or (2,k) in no:continue
                            face([P(i,j,k,0),P(i,j,k,1),P(i,j,k,2)],(sg(i),sg(j),sg(k)))
            return
        F=dict(l=[(x0,y1,z0),(x0,y0,z0),(x0,y0,z1),(x0,y1,z1)],r=[(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)],f=[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)],
          b=[(x1,y1,z0),(x0,y1,z0),(x0,y1,z1),(x1,y1,z1)],d=[(x0,y1,z0),(x1,y1,z0),(x1,y0,z0),(x0,y0,z0)],u=[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)])
        for k,p in F.items():
            if k not in skip:s.poly(p,slot,color)
    def quad(s,u0,u1,z0,z1,y,slot,color,uv=None):
        """Upright picture facing -Y. uv: (u0,v0,u1,v1) of a sheet, from Sheet[...]"""
        s.poly([(u0,y,z0),(u1,y,z0),(u1,y,z1),(u0,y,z1)],slot,color,uv=uv and [(uv[0],uv[1]),(uv[2],uv[1]),(uv[2],uv[3]),(uv[0],uv[3])])
    def flat(s,x0,x1,y0,y1,z,slot,color,uv=None,turn=0):
        """Lying picture facing up; its top edge points to +Y. turn: degrees about its middle."""
        c,d=math.cos(math.radians(turn)),math.sin(math.radians(turn));X,Y=(x0+x1)/2,(y0+y1)/2;r=lambda x,y:(X+(x-X)*c-(y-Y)*d,Y+(x-X)*d+(y-Y)*c,z)
        s.poly([r(x0,y0),r(x1,y0),r(x1,y1),r(x0,y1)],slot,color,uv=uv and [(uv[0],uv[1]),(uv[2],uv[1]),(uv[2],uv[3]),(uv[0],uv[3])])
    def prism(s,P,z0,z1,slot,color,skip=''):
        """Upright block over a plan outline, counter-clockwise."""
        n=len(P)
        for i in range(n):a,b=P[i],P[(i+1)%n];s.poly([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],slot,color)
        if 'u' not in skip:s.poly([(*p,z1) for p in P],slot,color)
        if 'd' not in skip:s.poly([(*p,z0) for p in P[::-1]],slot,color)
    def run(s,profile,x0,x1,slot,color,caps=True,smooth=False):
        """Moulding along X with a closed (y,z) profile."""
        P=list(profile);A=sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P)));P=P[::-1] if A<0 else P;n=len(P)
        for i in range(n):a,b=P[i],P[(i+1)%n];s.poly([(x0,*a),(x0,*b),(x1,*b),(x1,*a)][::-1],slot,color,smooth)
        if caps:s.poly([(x1,*p) for p in P],slot,color);s.poly([(x0,*p) for p in P[::-1]],slot,color)
    def tube(s,a,b,r0,r1=None,n=8,slot='metal',color='#888888',caps='ab'):
        a,b=np.array(a,float),np.array(b,float);r1=r0 if r1 is None else r1;d=b-a;d=d/np.linalg.norm(d);u=np.cross(d,[0,0,1] if abs(d[2])<.9 else [1,0,0]);u/=np.linalg.norm(u);w=np.cross(d,u)
        t=np.arange(n)*2*np.pi/n;R=np.cos(t)[:,None]*u+np.sin(t)[:,None]*w;A,B=a+R*r0,b+R*r1
        for i in range(n):j=(i+1)%n;s.poly([A[i],A[j],B[j],B[i]],slot,color,True)
        if 'a' in caps:s.poly(A[::-1],slot,color)
        if 'b' in caps:s.poly(B,slot,color)
    def pipe(s,P,r,n=6,slot='metal',color='#888888'):
        """Bent rod through points."""
        P=[np.array(p,float) for p in P];R=[];u=None
        for i,p in enumerate(P):
            d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]);d/=np.linalg.norm(d)
            if u is None:u=np.cross(d,[0,0,1] if abs(d[2])<.9 else [1,0,0])
            u=u-d*(u@d);u/=np.linalg.norm(u);w=np.cross(d,u);t=np.arange(n)*2*np.pi/n;R.append(p+r*(np.cos(t)[:,None]*u+np.sin(t)[:,None]*w))
        for A,B in zip(R,R[1:]):
            for i in range(n):j=(i+1)%n;s.poly([A[i],A[j],B[j],B[i]],slot,color,True)
        s.poly(R[0][::-1],slot,color);s.poly(R[-1],slot,color)
    def lathe(s,prof,n=12,at=(0,0),slot='gloss',color='#dddddd',smooth=True,arc=(0,360)):
        """Turned shape from (radius, z) points. Going up the outside gives an outer skin; going back down inside gives the inner one."""
        a0,a1=map(math.radians,arc);t=a0+(a1-a0)*np.arange(n+1)/n;C,S=np.cos(t),np.sin(t);X,Y=at
        for (r0,z0),(r1,z1) in zip(prof,prof[1:]):
            for i in range(n):
                q=[(X+r0*C[i],Y+r0*S[i],z0),(X+r0*C[i+1],Y+r0*S[i+1],z0),(X+r1*C[i+1],Y+r1*S[i+1],z1),(X+r1*C[i],Y+r1*S[i],z1)]
                q=[q[0],q[2],q[3]] if r0<1e-6 else q[:3] if r1<1e-6 else q;s.poly(q,slot,color,smooth)
    def add(s,o,at=(0,0,0),yaw=0,scale=1,tilt=0):
        """Copy a mesh in. yaw in degrees; tilt leans it back about X first."""
        c,d=math.cos(math.radians(yaw)),math.sin(math.radians(yaw));e,g=math.cos(math.radians(tilt)),math.sin(math.radians(tilt));i=len(s.v);k=(scale,)*3 if not hasattr(scale,'__len__') else scale
        for x,y,z in o.v:x*=k[0];y*=k[1];z*=k[2];y,z=y*e-z*g,y*g+z*e;s.v.append((x*c-y*d+at[0],x*d+y*c+at[1],z+at[2]))
        for f in o.f:s.f.append((tuple(q+i for q in f[0]),*f[1:]))
    @property
    def tris(s):return sum(len(f[0])-2 for f in s.f)
    @property
    def slots(s):return {f[1] for f in s.f}
    def arrays(s):
        V=np.array(s.v,float).reshape(-1,3);cols=sorted({f[2] for f in s.f});cid={c:i for i,c in enumerate(cols)};N=[];acc={}
        for idx,_,_,sm,_ in s.f:
            p=V[list(idx)];q=np.roll(p,-1,0);n=np.cross(p,q).sum(0);L=np.linalg.norm(n);n=n/L if L>1e-12 else n*0;N.append((n,L/2))
            if sm:
                for i in idx:acc.setdefault(tuple(np.round(V[i],4)),[]).append(n)
        out=[]
        for (idx,sl,co,sm,uv),(n,A) in zip(s.f,N):
            if A<1e-9:continue
            P=V[list(idx)];tris=ears(P,n) if len(idx)>4 else [(0,k,k+1) for k in range(1,len(idx)-1)]
            if uv is None:
                h=np.array([-n[1],n[0],0.]);L=np.linalg.norm(h);h=h/L if L>.02 and not(sm and abs(n[2])>.9) else np.array([1.,0,0])
                if sl=='grain' and not(sm and abs(n[2])>.9):          # the grain runs along the longest edge
                    e=np.roll(P,-1,0)-P;e=e[np.argmax((e*e).sum(1))];h=e/np.linalg.norm(e)
                up=np.cross(n,h);k=1/SCALE.get(SLOTS[sl][0],1);o=(abs(P[0]@h)*7+abs(P[0]@up)*3)%1 if sl=='grain' and not sm else 0
                T=[(q@h*k+o,q@up*k+o*1.7) for q in P]
            else:T=uv
            for t in tris:
                for j in t:
                    m=n
                    if sm:m=np.sum([a for a in acc[tuple(np.round(P[j],4))] if a@n>.55],0);m=m/np.linalg.norm(m)
                    out.append((*P[j],*m,*T[j],NAMES.index(sl),cid[co]))
        a=np.array(out,np.float32).reshape(-1,10)
        return dict(pos=a[:,:3],nrm=a[:,3:6],uv=a[:,6:8],slot=a[:,8].astype(np.uint8),color=a[:,9].astype(np.uint16),colors=np.array(cols or['#000000']))
def ears(P,n):
    k=int(np.argmax(np.abs(n)));Q=np.delete(P,k,1);A=sum(Q[i][0]*Q[(i+1)%len(Q)][1]-Q[(i+1)%len(Q)][0]*Q[i][1] for i in range(len(Q)));Q=Q*([-1,1] if A<0 else [1,1]);I=list(range(len(Q)));T=[]
    cr=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    while len(I)>3:
        for j in range(len(I)):
            a,b,c=I[j-1],I[j],I[(j+1)%len(I)];q=[Q[a],Q[b],Q[c]]
            if cr(*q)<=1e-12 or any(cr(q[0],q[1],Q[m])>=-1e-12 and cr(q[1],q[2],Q[m])>=-1e-12 and cr(q[2],q[0],Q[m])>=-1e-12 for m in I if m not in(a,b,c) and not any(np.allclose(Q[m],w) for w in q)):continue
            T.append((a,b,c));I.pop(j);break
        else:T+=[(I[0],I[i],I[i+1]) for i in range(1,len(I)-1)];return T
    return T+[tuple(I)]

# ---------------------------------------------------------------- pictures
ROOM=['']                                                            # the room being made: its own sign sheet is tex/sign_<room>.png
class Sheet:
    """Rectangles of a picture sheet: Sheet('print')['poster_moon'] -> (u0,v0,u1,v1); .ratio(name) = width / height."""
    def __init__(s,name):s.r=json.load(open(f"{H}/tex/{'sign_'+ROOM[0] if name=='sign' else name}.json"))
    def __getitem__(s,k):return s.r[k]
    def ratio(s,k):a=s.r[k];return (a[2]-a[0])*s.r['_size'][0]/((a[3]-a[1])*s.r['_size'][1])
    def like(s,p):return sorted(k for k in s.r if k.startswith(p))

# ---------------------------------------------------------------- props
PROPS={}
def prop(solid=None,seats=(),use=None):
    """Decorator of a model maker f(m,**options). solid: None = its bounding box, () = one can walk through or it hangs high, or a list of boxes
    (x0,x1,y0,y1,z0,z1). seats: (x, y, seat height, yaw of the sitter; 0 = looks to -Y)."""
    def d(f):PROPS[f.__name__]=dict(make=f,solid=solid,seats=seats,use=use);return f
    return d
_made={}
def model(name,/,**k):
    if not PROPS:load_props()
    key=name+(''.join('~'+str(v).replace('#','').replace(' ','') for _,v in sorted(k.items())) if k else '')
    if len(key)>46:key=name+'~'+hashlib.md5(key.encode()).hexdigest()[:8]
    if key not in _made:
        m=Mesh();p=PROPS[name];r=p['make'](m,**k) or {};ident=key+('@'+ROOM[0] if 'sign' in m.slots else '');V=np.array(m.v);lo,hi=V.min(0),V.max(0);so=r.get('solid',p['solid'])
        so=[(lo[0],hi[0],lo[1],hi[1],lo[2],hi[2])] if so is None else list(so);_made[key]=dict(id=ident,mesh=m,solid=so,seats=r.get('seats',p['seats']),lo=lo,hi=hi)
    return _made[key]
def load_props():
    import importlib;sys.path.insert(0,H+'/props')
    for f in sorted(os.listdir(H+'/props')):
        if f.endswith('.py') and f[0]!='_':importlib.import_module(f[:-3])

# ---------------------------------------------------------------- the room
def Polygon_(r):
    from shapely.geometry import Polygon;return Polygon(r)
class Wall:
    """One straight wall of the outline, seen from inside."""
    def __init__(s,room,i,p0,p1):                                     # the outline is counter-clockwise, so from inside the wall runs from p1 to p0
        s.room=room;s.i=i;s.a=np.array(p1,float);d=np.array(p0,float)-s.a;s.L=float(np.hypot(*d));s.t=d/s.L;s.out=np.array([-s.t[1],s.t[0]]);s.yaw=math.degrees(math.atan2(s.t[1],s.t[0]));s.holes=[];s.look={}
    def u(s,x,y=None):
        """Where a point of the room (or one coordinate, for a wall along an axis) lies along the wall."""
        if y is None:p=np.array([x,s.a[1]]) if abs(s.t[0])>.7 else np.array([s.a[0],x])
        else:p=np.array([x,y])
        return float((p-s.a)@s.t)
    def at(s,u,off=0):return s.a+s.t*u-s.out*off
    def add(s,m,u=0,z=0,off=0):s.room.m.add(m,(*s.at(u,off),z),s.yaw)
class Room:
    def __init__(s,name,title,record,origin,heading,outline,height,floor=0,seed=1,**info):
        """origin: map (x,y south) of the door on the outer face; heading: compass degrees one walks IN; outline: inner faces of the walls in the room frame.
        floor: height of this floor above z=0 of the outer building model."""
        from shapely.geometry import Polygon
        from shapely.geometry.polygon import orient
        s.name=name;ROOM[0]=name;s.poly=orient(Polygon(outline));s.P=[tuple(p) for p in s.poly.exterior.coords[:-1]];s.h=height;s.m=Mesh();s.put_=[];s.lights=[];s.spots=[];s.acts=[];s.views=[];s.stories=[];s.rng=random.Random(seed);s.stories=[]
        s.info=dict(title=title,record=record,place=dict(x=origin[0],y=origin[1],heading=heading,floor=floor),**info);n=len(s.P);s.walls=[Wall(s,i,s.P[i],s.P[(i+1)%n]) for i in range(n)];s.boxes=[]
        s.info['door']={};s.sheets=['print','decal'];s.parts=[];s.floor_='';s.turn=False
    def wall(s,x,y):
        """The wall nearest to a point."""
        def d(w):u=np.clip(w.u(x,y),0,w.L);return float(np.hypot(*(w.at(u)-np.array([x,y]))))
        return min(s.walls,key=d)
    # ---- openings
    def window(s,w,u,wd,z0,z1,depth=.18,bars=(1,1),frame='#e8e2d2',sill=True,case=.09,stool=.14):
        w.holes.append((u-wd/2,u+wd/2,z0,z1));m=Mesh();a,b=u-wd/2,u+wd/2;f=frame;d=depth
        for q in([(a,0,z0),(a,0,z1),(a,d,z1),(a,d,z0)],[(b,d,z0),(b,d,z1),(b,0,z1),(b,0,z0)],[(a,0,z1),(b,0,z1),(b,d,z1),(a,d,z1)],*([] if sill else [[(a,d,z0),(b,d,z0),(b,0,z0),(a,0,z0)]])):m.poly(q,'paint',shade(f,.95))
        e=.05
        for x0,x1,zz0,zz1 in((a,a+e,z0,z1),(b-e,b,z0,z1),(a+e,b-e,z0,z0+e*1.3),(a+e,b-e,z1-e,z1)):m.box(x0,x1,d-.05,d,zz0,zz1,'paint',f,'b')
        nx,nz=bars
        for i in range(1,nx+1):x=a+(b-a)*i/(nx+1);m.box(x-.014,x+.014,d-.036,d-.004,z0+e,z1-e,'paint',f,'bdu')
        for i in range(1,nz+1):z=z0+(z1-z0)*i/(nz+1);m.box(a+e,b-e,d-.04,d-.002,z-.018,z+.018,'paint',f,'blr')
        m.quad(a+e,b-e,z0+e,z1-e,d-.02,'pane','#dfe8e6')
        if case:
            for x0,x1 in((a-case,a),(b,b+case)):m.box(x0,x1,-.022,0,z0-(0 if sill else case),z1,'paint',f,'bdu')
            m.box(a-case-.02,b+case+.02,-.03,0,z1,z1+case*1.15,'paint',f,'b',.006)
        if sill:m.box(a-case-.03,b+case+.03,-stool,d-.05,z0-.03,z0,'paint',f,'b',.006);m.box(a-case,b+case,-.02,0,z0-.12,z0-.03,'paint',f,'bu')
        w.add(m)
    def door(s,w,u,wd,h,kind='glass',depth=.18,frame='#e8e2d2',leaf='#3f5548',leaves=1,case=.1,out=True,knob='#b08d4a',floor='#8d8577',transom=0):
        """kind: glass, solid, open (no leaf). out: leads outside."""
        w.holes.append((u-wd/2,u+wd/2,0,h));m=Mesh();a,b=u-wd/2,u+wd/2;d=depth
        for q in([(a,0,0),(a,0,h),(a,d,h),(a,d,0)],[(b,d,0),(b,d,h),(b,0,h),(b,0,0)],[(a,0,h),(b,0,h),(b,d,h),(a,d,h)]):m.poly(q,'paint',shade(frame,.93))
        m.poly([(a,0,.002),(b,0,.002),(b,d,.002),(a,d,.002)],'grain',floor)
        H_=h-transom
        if transom:m.box(a,b,d-.07,d-.005,H_-.03,H_+.03,'paint',frame,'blr');m.quad(a,b,H_+.03,h,d-.03,'pane','#dfe8e6')
        for i in range(leaves if kind!='open' else 0):
            x0=a+(b-a)*i/leaves+.006;x1=a+(b-a)*(i+1)/leaves-.006;y0,y1=d-.055,d-.01
            if kind=='solid':
                m.box(x0,x1,y0,y1,.008,H_-.004,'paint',leaf,'d')
                for z0,z1 in((.18,.92),(1.06,H_-.16)):
                    for p0,p1 in(((x0+.12,(x0+x1)/2-.05)),((x0+x1)/2+.05,x1-.12)):
                        for q0,q1,r0,r1 in((p0,p1,z0,z0+.02),(p0,p1,z1-.02,z1),(p0,p0+.02,z0+.02,z1-.02),(p1-.02,p1,z0+.02,z1-.02)):m.box(q0,q1,y0-.008,y0,r0,r1,'paint',shade(leaf,1.12),'b')
            else:
                st=.11
                for q0,q1,r0,r1 in((x0,x0+st,.008,H_-.004),(x1-st,x1,.008,H_-.004),(x0+st,x1-st,.008,.3),(x0+st,x1-st,H_-.12,H_-.004)):m.box(q0,q1,y0,y1,r0,r1,'paint',leaf,'d')
                m.box(x0+st,x1-st,y0+.01,y1-.01,.3,.86,'paint',shade(leaf,.9),'du');m.box(x0+st,x1-st,y0-.004,y1,.86,.95,'paint',leaf,'lr');m.quad(x0+st,x1-st,.95,H_-.12,(y0+y1)/2,'pane','#dfe8e6')
            side=x1-.055 if (i==0 and leaves==1) or (leaves==2 and i==0) else x0+.055
            m.tube((side,y0,1.02),(side,y0-.05,1.02),.012,slot='metal',color=knob,n=6);m.lathe([(.001,.99),(.026,1.002),(.03,1.02),(.02,1.04),(.001,1.046)],8,(side,y0-.06),'metal',knob)
        if leaves==2 and kind!='open':m.box((a+b)/2-.02,(a+b)/2+.02,d-.062,d-.004,.004,H_,'paint',shade(leaf,1.1),'d')
        if case:
            for x0,x1 in((a-case,a),(b,b+case)):m.box(x0,x1,-.024,0,0,h,'paint',frame,'bdu')
            m.box(a-case-.02,b+case+.02,-.034,0,h,h+case*1.2,'paint',frame,'b',.006)
        w.add(m)
    def shell(s,wall=('plaster','#d8cfb8'),floor=('boards','#8a6a48'),ceiling=('plaster','#e4dfd2'),skirt=('#e8e2d2',.16),dado=None,crown=None,cell=.5,turn=False,floor_uv=1,looks={}):
        """Walls with their holes, floor, ceiling, skirting. floor with two colours: chequered in `cell`s. dado: (slot, colour, height, cap colour). looks: wall index -> dict of the same keys."""
        from shapely.geometry import box;s.floor_=floor[0];s.turn=turn
        for w in s.walls:
            L=looks.get(w.i,{});wl=L.get('wall',wall);dd=L.get('dado',dado);sk=L.get('skirt',skirt);cr=L.get('crown',crown)
            if L.get('none'):continue
            m=Mesh();H_=s.h;bands=[(0,H_,wl,0)]
            if dd:bands=[(0,dd[2],dd[:2],0),(dd[2],H_,wl,0)]
            for z0,z1,(slot,co),y in bands:pierced(m,0,w.L,z0,z1,w.holes,slot,co,cell)
            free=lambda z0,z1:gaps(0,w.L,[(h[0]-.1,h[1]+.1) for h in w.holes if h[2]<z1 and h[3]>z0])
            if sk:
                for a,b in free(0,sk[1]):m.run([(0,0),(-.02,0),(-.02,sk[1]-.03),(-.012,sk[1]),(0,sk[1])],a,b,'paint',sk[0],caps=False)
            if dd:
                for a,b in free(dd[2]-.03,dd[2]+.03):m.run([(0,dd[2]-.03),(-.012,dd[2]-.03),(-.035,dd[2]+.005),(-.035,dd[2]+.025),(0,dd[2]+.03)],a,b,'paint',dd[3],caps=True)
            if cr:m.run([(0,H_),(0,H_-cr[1]),(-.02,H_-cr[1]),(-cr[1]*.8,H_-.03),(-cr[1]*.8,H_)],0,w.L,'paint',cr[0],caps=True)
            w.add(m)
        x0,y0,x1,y1=s.poly.bounds;nx,ny=max(1,round((x1-x0)/cell)),max(1,round((y1-y0)/cell))
        k2=max(1,round(1/cell))
        for i in range(nx):
            for j in range(ny):
                g=s.poly.intersection(box(x0+(x1-x0)*i/nx,y0+(y1-y0)*j/ny,x0+(x1-x0)*(i+1)/nx,y0+(y1-y0)*(j+1)/ny))
                for q in getattr(g,'geoms',[g]):
                    if q.geom_type!='Polygon' or q.area<1e-5:continue
                    from shapely.geometry.polygon import orient
                    P=list(orient(q).exterior.coords)[:-1];k=1/SCALE.get(SLOTS[floor[0]][0],1)/floor_uv
                    s.m.poly([(*p,0) for p in P],*(floor if len(floor)==2 else (floor[0],floor[1+(i+j)%2])),uv=[((p[0]-x0)*nx/(x1-x0)*.25,(p[1]-y0)*ny/(y1-y0)*.25) if len(floor)>2 else (p[1]*k,p[0]*k) if turn else (p[0]*k,p[1]*k) for p in P])
                    if ceiling and i%k2==0 and j%k2==0:
                        g2=s.poly.intersection(box(x0+(x1-x0)*i/nx,y0+(y1-y0)*j/ny,x0+(x1-x0)*min(nx,i+k2)/nx,y0+(y1-y0)*min(ny,j+k2)/ny))
                        for q2 in getattr(g2,'geoms',[g2]):
                            if q2.geom_type=='Polygon' and q2.area>1e-5:s.m.poly([(*p,s.h) for p in list(orient(q2).exterior.coords)[:-1]][::-1],*ceiling)
    def partition(s,x0,y0,x1,y1,t=.12,wall=('plaster','#d8cfb8'),back=None,skirt=('#e8e2d2',.16),dado=None,top=None):
        """A wall standing in the room from (x0,y0) to (x1,y1): its face is on the right hand side of that way seen from above, t behind it the other face.
        Returns both faces as walls; make windows and doors in the first one before shell2()."""
        a,b=np.array([x0,y0],float),np.array([x1,y1],float);d=(b-a)/np.hypot(*(b-a));n=np.array([-d[1],d[0]])*t;f=Wall(s,-1,b,a);g=Wall(s,-1,a+n,b+n);f.back=g;f.t_=t;f.look=dict(wall=wall,skirt=skirt,dado=dado,top=top or s.h);g.look=dict(wall=back or wall,skirt=skirt,dado=dado if not back else None,top=top or s.h);return f
    def shell2(s,f):
        s.parts+=[f,f.back];g=f.back;g.holes=[(f.L-h[1],f.L-h[0],h[2],h[3]) for h in f.holes]
        for w in(f,g):
            L=w.look;m=Mesh();dd=L['dado'];z=L['top']
            for z0,z1,(sl,co) in([(0,dd[2],dd[:2]),(dd[2],z,L['wall'])] if dd else [(0,z,L['wall'])]):pierced(m,0,w.L,z0,z1,w.holes,sl,co)
            for h0,h1,c in((0,L['skirt'][1],L['skirt'][0]),)+(((dd[2]-.03,dd[2]+.03,dd[3]),) if dd else ()):
                for a,b in gaps(0,w.L,[(h[0]-.1,h[1]+.1) for h in w.holes if h[2]<h1 and h[3]>h0]):m.box(a,b,-.02,0,h0,h1,'paint',c,'bd' if h0==0 else 'b')
            w.add(m)
        cut=sorted([(h[0],h[1]) for h in f.holes if h[2]<=0])
        for a,b in gaps(0,f.L,cut):p,q=f.at((a+b)/2,-f.t_/2);s.boxes.append(dict(of='wall',x=p,y=q,hx=(b-a)/2,hy=f.t_/2,z0=0,z1=f.look['top'],yaw=f.yaw))
    def smear(s,w,u,z,wd,h,name='grime',color='#ffffff'):
        """Wear on a wall."""
        m=Mesh();m.quad(u-wd/2,u+wd/2,z,z+h,-.0045,'decal',color,Sheet('decal')[name]);w.add(m)
    # ---- things
    def put(s,name,x,y,/,yaw=0,z=0,scale=1,seat=True,solid=True,keep=False,**k):
        """Stand a model in the room. Its boxes and seats come along. keep: always an instance, even when there are only one or two."""
        md=model(name,**k);s.put_.append(dict(md=md,x=x,y=y,z=z,yaw=yaw,scale=scale,keep=keep));c,d=math.cos(math.radians(yaw)),math.sin(math.radians(yaw));k_=scale
        if solid:
            for b in md['solid']:
                X,Y=(b[0]+b[1])/2*k_,(b[2]+b[3])/2*k_;s.boxes.append(dict(of=md['id'],x=x+X*c-Y*d,y=y+X*d+Y*c,hx=(b[1]-b[0])/2*k_,hy=(b[3]-b[2])/2*k_,z0=z+b[4]*k_,z1=z+b[5]*k_,yaw=yaw))
        if seat:
            for q in md['seats']:s.spots.append(dict(kind='sit',x=x+(q[0]*c-q[1]*d)*k_,y=y+(q[0]*d+q[1]*c)*k_,z=z+q[2]*k_,yaw=(yaw+q[3])%360,who='customer'))
        return s
    def hang(s,name,wall,u,z,/,off=0,**k):
        """The same on a wall: u along it, z its foot."""
        x,y=wall.at(u,off);return s.put(name,x,y,wall.yaw,z,**k)
    def block(s,x0,x1,y0,y1,z0,z1,of='block'):s.boxes.append(dict(of=of,x=(x0+x1)/2,y=(y0+y1)/2,hx=abs(x1-x0)/2,hy=abs(y1-y0)/2,z0=z0,z1=z1,yaw=0))
    def light(s,x,y,z,K=2700,lm=600,size=.05,range=6,shadow=False,cone=None,aim=None,of='bulb',color=None):
        s.lights.append(dict(of=of,x=x,y=y,z=z,color=color or [round(.45+.55*c,3) for c in kelvin(K)],kelvin=K,lumen=lm,size=size,range=range,shadow=shadow,cone=cone,aim=aim))
    # facing in spot, act and reach: written in the rooms as degrees CLOCKWISE from -Y; stored like every other yaw, counter-clockwise
    def spot(s,kind,x,y,yaw,who='customer',**k):yaw=-yaw;s.spots.append(dict(kind=kind,x=x,y=y,z=0,yaw=yaw%360,who=who,**k))
    def act(s,what,x,y,yaw,label,**k):yaw=-yaw;s.acts.append(dict(do=what,x=x,y=y,yaw=yaw%360,label=label,**k))
    def reach(s,x,y,yaw,of):yaw=-yaw;s.acts.append(dict(do='reach',x=x,y=y,yaw=yaw%360,label=of))
    def view(s,name,eye,aim,fov=62):s.views.append(dict(name=name,eye=list(eye),aim=list(aim),fov=fov))
    def story(s,text,x,y,z):s.stories.append(dict(text=text,x=x,y=y,z=z))
    def decal(s,name,x,y,w,d=None,turn=0,color='#ffffff',z=.004):s.m.flat(x-w/2,x+w/2,y-(d or w)/2,y+(d or w)/2,z,'decal',color,Sheet('decal')[name],turn)
    def shadows(s,grow=.14):
        """Soft contact shades under everything that stands on the floor."""
        for b in s.boxes:
            if b['z0']<.02 and b['of']!='wall':m=Mesh();X,Y=b['hx']+grow,b['hy']+grow;m.flat(-X,X,-Y,Y,.0025,'decal','#ffffff',Sheet('decal')['shadow']);s.m.add(m,(b['x'],b['y'],0),b['yaw'])
    def wear(s,k=1.0):
        """The second layer: wear where feet, hands and chair backs go. Called by save(), when everything stands; info['wear']=0 switches it off, 2 doubles it. Own random numbers, so that nothing else moves."""
        g=random.Random(s.name+'wear');S=Sheet('decal');bare='worn' if s.floor_=='boards' else 'dirt';from shapely.geometry import box,Point;seen=[]
        def lay(n,x,y,w,d,turn=0,z=.0032):
            c,e=abs(math.cos(math.radians(turn))),abs(math.sin(math.radians(turn)));hx,hy=(w*c+d*e)/2,(w*e+d*c)/2;x0,y0,x1,y1=s.poly.bounds
            x,y=min(max(x,x0+hx+.03),x1-hx-.03),min(max(y,y0+hy+.03),y1-hy-.03)
            if s.poly.contains(box(x-hx,y-hy,x+hx,y+hy)):s.decal(n,x,y,w,d,turn,z=z);return True
        t=90 if s.turn else 0;D=s.info['door'];X0,Y0,q0=D.get('at',(0,0,1));lay('prints',X0+.05,Y0+q0*(D.get('wall',.2)+1.75),1.15,2.3,180 if q0>0 else 0,.0049);lay(bare,X0,Y0+q0*(D.get('wall',.2)+1.0),2.3*k**.5,1.5*k**.5,t)
        for q in [q for q in s.spots if q['kind']=='stand']+s.acts:
            if all(math.hypot(q['x']-a,q['y']-b)>.85 for a,b in seen):seen.append((q['x'],q['y']));w=g.uniform(1.1,1.7)*k**.5;lay(bare,q['x'],q['y'],w,w*.66,t+g.uniform(-4,4),.0032+.0001*(len(seen)%5))
        for i,q in enumerate(q for q in s.spots if q['kind']=='sit' and q['z']<.9):
            a=math.radians(q['yaw']);x,y=q['x']+.3*math.sin(a),q['y']-.3*math.cos(a);lay('scuff',x,y,.75,.75,g.uniform(0,360),.0056)
            if i%4==1:lay('crumbs',x,y,.5,.5,g.uniform(0,360),.006)
        for b in s.boxes:                                                    # cup rings and scratches on worktops
            if b['z0']<.02 and .4<b['z1']<1.12 and b['of'].split('~')[0] in('table','round_table','counter','diner_counter','long_table'):
                c,e=math.cos(math.radians(b['yaw'])),math.sin(math.radians(b['yaw']))
                for i in range(1+round(k*4*min(1.5,b['hx']*b['hy']*4))):
                    n=('ring','ring','crumbs','scuff')[i%4];w=dict(ring=.085,crumbs=.22,scuff=.42)[n];X,Y=b['hx']-w/2-.03,b['hy']-w/2-.03
                    if X>0 and Y>0:X,Y=g.uniform(-X,X),g.uniform(-Y,Y);s.decal(n,b['x']+X*c-Y*e,b['y']+X*e+Y*c,w,w,b['yaw'] if n=='scuff' else 0,z=b['z1']+.0012+.0004*(i%4))
        def on(w,n,u,z,wd,h,y):m=Mesh();m.quad(u-wd/2,u+wd/2,z,z+h,y,'decal','#ffffff',S[n]);w.add(m)
        for w in s.walls+s.parts:
            for a,b in gaps(0,w.L,[(h[0]-.13,h[1]+.13) for h in w.holes if h[2]<.5]):
                u=a
                while b-u>.35:
                    l=min(b-u,g.uniform(.9,2.0)*(1.6 if b-a>6 else 1));on(w,'grime',u+l/2,.165,l,g.uniform(.12,.34),-.0042);on(w,'grime',u+l/2,.0,l,.13,-.0212)
                    if g.random()<.6*k and l>.6:on(w,'chips',u+g.uniform(.26,l-.26),.012,.5,.13,-.0216)
                    if g.random()<.4*k and l>.7:on(w,'chips',u+g.uniform(.3,l-.3),.17,.56,g.uniform(.12,.3),-.0046)
                    u+=l
            for h in w.holes:
                if h[2]<=0:
                    for e,q in((h[0],-1),(h[1],1)):
                        u=e+q*.24
                        if .16<u<w.L-.16 and g.random()<.85:on(w,'hands',u,g.uniform(.98,1.12),.27,.34,-.0048)
                        if .1<e+q*.05<w.L-.1:on(w,'hands',e+q*.05,1.0,.1,.3,-.0252);on(w,'chips',e+q*.05,.02,.1,.4,-.0254)
                elif h[2]>.3:
                    for e in(h[0]+.12,h[1]-.12):
                        if g.random()<.6*k and h[2]>.5:on(w,'drip',e,h[2]-.42,.16,.29,-.0046)
        for i,q in enumerate(q for q in s.spots if q['kind']=='sit' and q['z']<.6):            # chair backs along the wall
            w=min(s.walls,key=lambda w:abs((np.array([q['x'],q['y']])-w.a)@w.out));o=-(np.array([q['x'],q['y']])-w.a)@w.out;u=w.u(q['x'],q['y'])
            if o<.75 and .5<u<w.L-.5 and not any(h[0]-.55<u<h[1]+.55 for h in w.holes if h[2]<.95):on(w,'rub',u,g.uniform(.66,.76),.9,.13,-.0047)
    def walk(s,radius=.25):
        """Where the middle of a person may be: outline and boxes kept `radius` away, the piece that holds the spawn point."""
        from shapely.geometry import box,Point;from shapely.affinity import rotate,translate;from shapely.ops import unary_union
        B=[translate(rotate(box(-b['hx'],-b['hy'],b['hx'],b['hy']),b['yaw'],origin=(0,0)),b['x'],b['y']) for b in s.boxes if b['z0']<1.7 and b['z1']>.2]
        g=s.poly.buffer(-radius,join_style=2).difference(unary_union([b.buffer(radius,quad_segs=2) for b in B]));g=min(getattr(g,'geoms',[g]),key=lambda q:q.distance(Point(s.info['spawn']['x'],s.info['spawn']['y']))).simplify(.02)
        r=lambda c:[[round(x,3),round(y,3)] for x,y in list(c)[:-1]];return dict(radius=radius,outer=r(g.exterior.coords),holes=[r(h.coords) for h in g.interiors if abs(Polygon_(h).area)>.01])
    # ---- out
    def save(s):
        k=s.info.pop('wear',1.0)
        if k:s.wear(k)
        os.makedirs(OUT+'/models',exist_ok=True);n={}
        for p in s.put_:n[p['md']['id']]=n.get(p['md']['id'],0)+1
        inst=[];M={}
        for p in s.put_:
            md=p['md']
            if (n[md['id']]>=3 and md['mesh'].tris>=24) or p['keep']:M[md['id']]=md;inst.append([md['id'],*[round(float(p[k]),4) for k in('x','y','z','yaw','scale')]])
            else:s.m.add(md['mesh'],(p['x'],p['y'],p['z']),p['yaw'],p['scale'])
        for i,md in M.items():np.savez_compressed(f'{OUT}/models/{i}.npz',**{k+'0':v for k,v in md['mesh'].arrays().items()},meta=np.array(json.dumps(dict(name=i,kind='prop',lods=1,slots=NAMES,solid=[list(map(float,b)) for b in md['solid']]))))
        np.savez_compressed(f'{OUT}/{s.name}.npz',**{k+'0':v for k,v in s.m.arrays().items()},meta=np.array(json.dumps(dict(name=s.name,kind='room',lods=1,slots=NAMES))))
        used=s.m.slots.union(*[md['mesh'].slots for md in M.values()]) if M else s.m.slots;tex=sorted({SLOTS[k][0] for k in used if SLOTS[k][0]})
        per={i:md['mesh'].tris for i,md in M.items()};groups=len(s.m.slots)+sum(len(md['mesh'].slots) for md in M.values())
        r=lambda o:{k:(round(float(v),3) if isinstance(v,(float,np.floating)) else v) for k,v in o.items()}
        d=dict(name=s.name,**s.info,height=s.h,outline=[[round(a,3) for a in p] for p in s.P],budget=dict(triangles=s.m.tris+sum(per[i[0]] for i in inst),of_the_room=s.m.tris,models=per,groups=groups,textures=[t+'_'+s.name if t=='sign' else t for t in tex]),
          walk=s.walk(),instances=inst,boxes=[r(b) for b in s.boxes],spots=[r(b) for b in s.spots],actions=[r(b) for b in s.acts],lights=[r(b) for b in s.lights],stories=[r(b) for b in s.stories],views=s.views)
        json.dump(d,open(f'{OUT}/{s.name}.json','w'),indent=1);print(s.name,d['budget']);return d
def shelf_z(h,n,plinth=.08):return [plinth+(h-plinth)*i/n for i in range(n)]
def samples(t):
    """Seven points of every triangle: corners, middles of the edges, centre. For long thin faces the centre alone says too little."""
    a,b,c=t[:,0],t[:,1],t[:,2];return np.stack([a,b,c,(a+b)/2,(b+c)/2,(c+a)/2,(a+b+c)/3],1)
def gaps(a,b,cuts):
    o=[];x=a
    for c,d in sorted(cuts):
        if c>x+.02:o.append((x,min(c,b)))
        x=max(x,d)
    if b>x+.02:o.append((x,b))
    return o
def pierced(m,u0,u1,z0,z1,holes,slot,co,cell=.5):
    """A wall with holes, cut into cells so that the baked shade has corners to sit on."""
    X={u0,u1};n=max(1,round((u1-u0)/max(cell,.7)));X|={u0+(u1-u0)*i/n for i in range(1,n)};E=[e for h in holes for e in h[:2]];X={x for x in X if x in(u0,u1) or all(abs(x-e)>.12 for e in E)}|{e for e in E if u0<e<u1};X=sorted(X)
    for a,b in zip(X,X[1:]):
        c=(a+b)/2;z=z0
        for h in sorted([h for h in holes if h[0]<c<h[1] and h[3]>z0 and h[2]<z1],key=lambda h:h[2])+[(0,0,z1,z1)]:
            t=min(h[2],z1)
            if t>z+1e-4:
                k=max(1,round((t-z)/1.1))
                for i in range(k):m.quad(a,b,z+(t-z)*i/k,z+(t-z)*(i+1)/k,0,slot,co)
            z=max(z,h[3])
_B={}
def building(i):
    if not _B:_B.update({b['id']:b for b in json.load(open(GEO+'/records/buildings.json'))})
    return _B.get(i)
def frame(record,door,inward):
    """door: point of the building's own frame (x east, y north, metres from its origin); inward: compass degrees. -> map origin, and a function building -> room."""
    o=record['origin'];a=math.radians(inward);f=np.array([math.sin(a),math.cos(a)]);r=np.array([math.cos(a),-math.sin(a)]);d=np.array(door,float)
    return (round(o[0]+d[0],3),round(o[1]-d[1],3)),lambda p:(float((np.array(p)-d)@r),float((np.array(p)-d)@f))
