"""Small mesh kit for round, smooth machines: tubes along bent paths, turned parts, lofts, plates with holes.
Axes x right, y forward, z up, metres. Every call adds one piece; closed pieces are turned outside-out by their volume."""
import numpy as np, shapely
from shapely.geometry import Polygon
V3=lambda *a:np.array(a,float)
def unit(v):
    v=np.asarray(v,float);return v/np.linalg.norm(v)
def hexrgb(h):
    return np.array([int(h[i:i+2],16) for i in(1,3,5)],float)/255
def frame(d,up=(0,0,1)):
    d=unit(d);u=np.cross(up,d)
    if np.linalg.norm(u)<1e-3:u=np.cross((1,0,0),d)
    u=unit(u);return u,np.cross(d,u),d
def rotm(axis,t):
    a=unit(axis);K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]);return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def fillet(pts,r,n=5):
    """Polyline with every corner rounded; r one number or one per inner corner."""
    P=[np.asarray(p,float) for p in pts];out=[P[0]];k=len(P)-2
    R=[r]*k if np.isscalar(r) else list(r)
    for i in range(1,len(P)-1):
        a,b,c=P[i-1],P[i],P[i+1];u,v=unit(a-b),unit(c-b);co=np.clip(u@v,-1,1);h=np.arccos(co)/2
        if h>1.55 or R[i-1]<=0:out.append(b);continue
        L=min(R[i-1]/np.tan(h),np.linalg.norm(a-b)*.49,np.linalg.norm(c-b)*.49);rr=L*np.tan(h)
        m=b+unit(u+v)*rr/np.sin(h);s,e=b+u*L-m,b+v*L-m;A=np.arccos(np.clip(unit(s)@unit(e),-1,1))
        for j in range(n+1):
            t=j/n;out.append(m+(np.sin((1-t)*A)*s+np.sin(t*A)*e)/np.sin(A))
    out.append(P[-1]);return np.array(out)
def spline(pts,n=6,closed=False):
    """Catmull-Rom through the points, n steps per span. Works in 2D and 3D."""
    P=np.asarray(pts,float);N=len(P);o=[]
    for i in range(N if closed else N-1):
        if closed:a,b,c,d=P[i-1],P[i],P[(i+1)%N],P[(i+2)%N]
        else:
            b,c=P[i],P[i+1];a=P[i-1] if i else 2*b-c;d=P[i+2] if i+2<N else 2*c-b
        for j in range(n):
            t=j/n;o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    if not closed:o.append(P[-1])
    return np.array(o)
def resample(loop,n):
    L=np.vstack([loop,loop[:1]]);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))]
    t=np.arange(n)*s[-1]/n;return np.stack([np.interp(t,s,L[:,k]) for k in range(L.shape[1])],1)
class Kit:
    def __init__(s,lod=0):s.lod=lod;s.P=[];s.part='body';s.names=[]
    def seg(s,n,lo=4):return (n if n<8 else max(7,int(round(n*.74)))) if s.lod==0 else max(lo,int(round(n*.29)))
    def raw(s,V,F,slot,color,uv=None,smooth=40,closed=True,name='',group=None):
        """V vertices, F triangles, color '#hex' or n x 3 rgb per vertex, uv per triangle corner (m x 3 x 2) or per vertex or None."""
        V=np.asarray(V,float);F=np.asarray(F,int).reshape(-1,3)
        if uv is not None:
            uv=np.asarray(uv,float)
            if uv.ndim==2:uv=uv[F]
        a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]];ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2;k=ar>1e-11
        F=F[k];uv=None if uv is None else uv[k];a,b,c=a[k],b[k],c[k]
        if closed and np.einsum('ij,ij->i',a-V.mean(0),np.cross(b-V.mean(0),c-V.mean(0))).sum()<0:
            F=F[:,::-1];uv=None if uv is None else uv[:,::-1]
        C=np.tile(hexrgb(color),(len(V),1)) if isinstance(color,str) else np.asarray(color,float)
        s.P.append(dict(V=V,F=F,uv=uv,slot=slot,C=C,smooth=smooth,closed=closed,part=s.part,name=name or slot,group=group));return s.P[-1]
    def grid(s,R,slot,color,wrap=True,caps=(1,1),closed=True,ring=False,**k):
        """Skin over rows of points R[i][j]. wrap: rows are loops; ring: last row joins the first. color per row allowed."""
        R=np.asarray(R,float);m,n=R.shape[:2];V=R.reshape(-1,3);F=[];U=k.pop('uvg',None);uv=[]
        J=n if wrap else n-1;I=m if ring else m-1
        for i in range(I):
            for j in range(J):
                q=[(i,j),(i,j+1),(i+1,j+1),(i+1,j)];ix=[(a%m)*n+(b%n) for a,b in q];F+=[(ix[0],ix[1],ix[2]),(ix[0],ix[2],ix[3])]
                if U is not None:w=[U[a%m][b%n] for a,b in q];uv+=[(w[0],w[1],w[2]),(w[0],w[2],w[3])]
        if wrap and not ring:
            for c,i,fl in((caps[0],0,1),(caps[1],m-1,0)):
                if c:
                    b=i*n
                    for j in range(1,n-1):
                        t=(b,b+j,b+j+1);F.append(t[::-1] if fl else t)
                        if U is not None:w=[U[i][x] for x in(0,j,j+1)];uv.append(w[::-1] if fl else w)
        if not isinstance(color,str):
            color=np.asarray(color,float)
            if len(color)==m:color=np.repeat(color,n,0)
        return s.raw(V,F,slot,color,uv=np.array(uv) if U is not None else None,closed=closed and (ring or (wrap and caps[0] and caps[1])),**k)
    def tube(s,path,r,slot,color,n=8,caps=(1,1),flat=1.,lim=None,**k):
        """Round bar along a path; r one radius or one per point. flat squeezes it."""
        P=np.asarray(path,float);n=max(3,min(s.seg(n,3),int(4+330*np.max(r))));lim=16 if s.lod else lim if lim else 8 if np.max(r)>.02 else 11 if np.max(r)>.01 else 17
        if len(P)>4:
            keep=[0]
            for i in range(1,len(P)-1):
                a,b,c=P[keep[-1]],P[i],P[min(i+1,len(P)-1)]
                if np.degrees(np.arccos(np.clip(unit(b-a)@unit(P[i+1]-b),-1,1)))>lim or (not np.isscalar(r) and abs(np.asarray(r)[i]-np.interp(i,[keep[-1],len(P)-1],[np.asarray(r)[keep[-1]],np.asarray(r)[-1]]))>.004):keep.append(i)
            keep.append(len(P)-1);P=P[keep];r=r if np.isscalar(r) else np.asarray(r)[keep]
            if not isinstance(color,str) and len(color)>1:color=np.asarray(color)[keep]
        R=np.full(len(P),r) if np.isscalar(r) else np.asarray(r,float)
        T=np.gradient(P,axis=0);T=np.array([unit(t) for t in T]);u,v,_=frame(T[0]);O=[]
        t=np.arange(n)*2*np.pi/n+np.pi/n
        for i in range(len(P)):
            if i:
                a=np.cross(T[i-1],T[i]);q=np.linalg.norm(a)
                if q>1e-9:M=rotm(a/q,np.arctan2(q,T[i-1]@T[i]));u,v=M@u,M@v
            O.append(P[i]+R[i]*(np.cos(t)[:,None]*u+flat*np.sin(t)[:,None]*v))
        k['smooth']=max(k.get('smooth',40),360/n+7 if n>4 else 130);return s.grid(O,slot,color,caps=caps,**k)
    def lathe(s,prof,o,d,slot,color,n=16,up=(0,0,1),closed=True,a0=0,uvf=None,squash=1.,**k):
        """Turned part: prof = (radius, height along d) from o. Ends with radius 0 close themselves; other ends get caps."""
        n=max(3 if n<5 else 4 if s.lod else 5,min(s.seg(n,5) if n>4 else n,int((4.6 if s.lod==0 else 3.4)+(190 if s.lod==0 else 65)*max(p[0] for p in prof))));u,v,w=frame(d,up);o=np.asarray(o,float);t=np.arange(n)*2*np.pi/n+a0
        if s.lod and len(prof)>4:prof=[prof[i] for i in sorted({0,len(prof)//3,2*len(prof)//3,len(prof)-1}|({len(prof)//2} if max(p[0] for p in prof)>.04 else set()))]
        O=[o+w*h+max(r,1e-7)*(np.cos(t)[:,None]*u+squash*np.sin(t)[:,None]*v) for r,h in prof]
        k['smooth']=max(k.get('smooth',40),min(82,360/n+7)) if n>6 else k.get('smooth',40)
        cap=(prof[0][0]>1e-5 and closed,prof[-1][0]>1e-5 and closed);p=s.grid(O,slot,color,caps=cap,closed=False,**k);p['closed']=closed
        s._weld(p)
        if closed:s._out(p)
        return p
    def ring(s,prof,o,d,slot,color,n=32,uvg=None,a0=0,exact=False,**k):
        """Closed profile (radius, height) spun round: tyres, rims, discs without holes."""
        n=n if exact else s.seg(n,6);u,v,w=frame(d);t=np.arange(n+1)*2*np.pi/n+a0;o=np.asarray(o,float);P=np.vstack([prof,prof[:1]]) if uvg is not None else np.asarray(prof)
        O=np.array([[o+w*h+r*(np.cos(a)*u+np.sin(a)*v) for a in t[:-1]] for r,h in P])
        if uvg is None:return s.grid(O,slot,color,ring=True,**k)
        F=[];uv=[];m=len(prof)
        for i in range(m):
            for j in range(n):
                ix=[i*n+j,i*n+(j+1)%n,((i+1)%m)*n+(j+1)%n,((i+1)%m)*n+j];w4=uvg(i,j);F+=[(ix[0],ix[1],ix[2]),(ix[0],ix[2],ix[3])];uv+=[(w4[0],w4[1],w4[2]),(w4[0],w4[2],w4[3])]
        return s.raw(O[:m].reshape(-1,3),F,slot,color,uv=np.array(uv),**k)
    def _weld(s,p,e=6):
        K=np.round(p['V'],e);_,f,i=np.unique(K,axis=0,return_index=True,return_inverse=True);i=i.reshape(-1);F=f[i][p['F']]
        ok=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,2]!=F[:,0]);p['F']=F[ok]
        if p['uv'] is not None:p['uv']=p['uv'][ok]
    def _out(s,p):
        V=p['V']-p['V'][p['F']].mean((0,1));a,b,c=(V[p['F'][:,i]] for i in range(3))
        if np.einsum('ij,ij->i',a,np.cross(b,c)).sum()<0:
            p['F']=p['F'][:,::-1];p['uv']=None if p['uv'] is None else p['uv'][:,::-1]
    def plate(s,poly,h0,h1,M,slot,color,bevel=0.,uvf=None,**k):
        """Flat plate from a 2D shape (holes allowed). M maps (a,b,h) to space. bevel cuts the top edge."""
        g=poly if isinstance(poly,Polygon) else Polygon(poly);g=shapely.geometry.polygon.orient(g);V=[];F=[]
        def cap(q,h,fl):
            for t in shapely.constrained_delaunay_triangles(q).geoms:
                c=np.array(shapely.geometry.polygon.orient(t).exterior.coords)[:3];i=len(V);V.extend((*p,h) for p in c);F.append((i+2,i+1,i) if fl else (i,i+1,i+2))
        def wall(a,ha,b,hb):
            n=len(a)
            for i in range(n):
                j=(i+1)%n;q=len(V);V.extend([(*a[i],ha),(*a[j],ha),(*b[j],hb),(*b[i],hb)]);F.extend([(q,q+1,q+2),(q,q+2,q+3)])
        R=[np.array(r.coords)[:-1] for r in(g.exterior,*g.interiors)]
        if bevel>0:
            O=[]
            for r in R:
                e=np.roll(r,-1,0)-r;e/=np.linalg.norm(e,axis=1)[:,None]+1e-12;nn=np.stack([-e[:,1],e[:,0]],1);m=nn+np.roll(nn,1,0);m/=np.maximum((m*m).sum(1),.6)[:,None]/2;O.append(r+m*bevel)
            hb=h1-bevel*(1 if h1>h0 else -1)
            for r,o in zip(R,O):wall(r,h0,r,hb);wall(r,hb,o,h1)
            top=Polygon(O[0],O[1:]);cap(g,h0,1);cap(top if top.is_valid else top.buffer(0),h1,0)
        else:
            for r in R:wall(r,h0,r,h1)
            cap(g,h0,1);cap(g,h1,0)
        V=np.array(V);W=np.array([M(*p) for p in V]);uv=None if uvf is None else np.array([uvf(*p[:2]) for p in V])
        p=s.raw(W,F,slot,color,uv=uv,closed=False,**k);s._weld(p);p['closed']=True;s._out(p);return p
    def dome(s,loop,prof,M,slot,color,n=None,**k):
        """Cover: loop of (a,b) points, prof = (scale toward the middle, height)... last scale 0 closes it."""
        L=np.asarray(loop,float)
        if n:L=resample(L,s.seg(n,8))
        c=L.mean(0)
        if s.lod and len(prof)>4:prof=[prof[0],prof[2],prof[-2],prof[-1]]
        O=[[M(*(c+(q-c)*max(f,1e-6)),h) for q in L] for f,h in prof]
        p=s.grid(O,slot,color,caps=(1,prof[-1][0]>1e-5),closed=False,**k);s._weld(p);p['closed']=True;s._out(p);return p
    def box(s,c,size,slot,color,R=None,bevel=0.,**k):
        x,y,z=np.asarray(size)/2;b=min(bevel,x*.9,y*.9,z*.9);R=np.eye(3) if R is None else R;c=np.asarray(c,float)
        if b<=0 or s.lod:
            q=[(x,y),(-x,y),(-x,-y),(x,-y)];O=[[c+R@V3(a,d,h) for a,d in q] for h in(-z,z)]
        else:
            q=[(x,y-b),(x-b,y),(b-x,y),(-x,y-b),(-x,b-y),(b-x,-y),(x-b,-y),(x,b-y)];f=lambda m:[(a-np.sign(a)*m,d-np.sign(d)*m) for a,d in q]
            O=[[c+R@V3(a,d,h) for a,d in l] for l,h in((f(b*.8),-z),(q,b-z),(q,z-b),(f(b*.8),z))]
        return s.grid(O,slot,color,**{'smooth':25,**k})
    def ball(s,c,r,slot,color,n=10,**k):
        m=max(3,s.seg(n)//2);return s.lathe([(r*np.sin(np.pi*i/m),-r*np.cos(np.pi*i/m)) for i in range(m+1)],c,(0,0,1),slot,color,n=n,**k)
    def bolt(s,p,d,r=.006,h=.005,slot='steel',color='#b9babb'):
        """Hexagon socket bolt head."""
        if s.lod:return
        p=np.asarray(p,float);c=hexrgb(color);s.lathe([(r,0),(r*.9,h),(0,h*.8)],p,d,slot,np.array([c*.8,c,c*.15]),n=6,smooth=30,name='bolt',closed=False)
    def spring(s,a,b,R,r,turns,slot,color,n=5,per=10,**k):
        a,b=np.asarray(a,float),np.asarray(b,float);u,v,w=frame(b-a);L=np.linalg.norm(b-a)
        if s.lod:
            m=int(turns);return s.lathe([(R*(1.05 if i%2 else .82),L*i/(2*m)) for i in range(0,2*m+1)][::2 if m>6 else 1],a,w,slot,color,n=8)
        N=int(turns*per);t=np.linspace(0,1,N+1);h=np.clip(t*(1+.10)-.05,0,1);A=t*turns*2*np.pi
        return s.tube(a+L*h[:,None]*w+R*(np.cos(A)[:,None]*u+np.sin(A)[:,None]*v),r,slot,color,n=n,**k)
    @property
    def tris(s):return sum(len(p['F']) for p in s.P)
def normals(p):
    """Corner normals: neighbours at the same place join when the angle between faces is below the limit."""
    V,F=p['V'],p['F'];a,b,c=(V[F[:,i]] for i in range(3));n=np.cross(b-a,c-a);A=np.linalg.norm(n,axis=1);u=n/A[:,None]
    ang=np.stack([np.arccos(np.clip(np.einsum('ij,ij->i',*(lambda e,f:(e/np.linalg.norm(e,axis=1)[:,None],f/np.linalg.norm(f,axis=1)[:,None]))(y-x,z-x)),-1,1)) for x,y,z in((a,b,c),(b,c,a),(c,a,b))],1)
    _,ix=np.unique(np.round(V,6),axis=0,return_inverse=True);K=ix.reshape(-1)[F].reshape(-1);o=np.argsort(K,kind='stable');fc=np.repeat(np.arange(len(F)),3);W=ang.reshape(-1);N=np.zeros((len(K),3));co=np.cos(np.radians(p['smooth']))
    st=np.flatnonzero(np.r_[True,np.diff(K[o])>0]);en=np.r_[st[1:],len(o)]
    for i,j in zip(st,en):
        q=o[i:j];U=u[fc[q]];M=(U@U.T>=co-1e-9)*(W[q]*np.minimum(A[fc[q]],1e-3)**.5)[None];N[q]=M@U
    L=np.linalg.norm(N,axis=1);bad=L<1e-12;N[bad]=u[fc[bad]];N/=np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None];bad=np.einsum('ij,ij->i',N,u[fc])<.05;N[bad]=u[fc[bad]];return N.reshape(-1,3,3)
