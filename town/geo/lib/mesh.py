"""Shared mesh container for kit pieces and building shells. Pure numpy: works in Blender and in run.sh py.
Axes: X right, Y away from the viewer, Z up, metres. A wall piece sits on the plane y=0 and its outside is -Y."""
import numpy as np, json, os
SLOTS=['paint','clapboard','wall_shingle','board_batten','brick','stone','stucco','concrete','block','metal_panel',
 'roof_asphalt','roof_slate','roof_seam','roof_membrane','metal','glass','wood','lit_glass']
ROLES=['trim','accent','door','sash']            # recoloured per building through its scheme
SMOOTH=dict(paint=.42,clapboard=.3,wall_shingle=.15,board_batten=.3,brick=.18,stone=.2,stucco=.15,concrete=.2,block=.15,metal_panel=.5,
 roof_asphalt=.12,roof_slate=.35,roof_seam=.55,roof_membrane=.3,metal=.6,glass=.93,wood=.25,lit_glass=.93)
class Mesh:
    def __init__(s,name=''):
        s.name=name;s.v=[];s.f=[];s.meta={}      # f: (indices tuple, slot, colour, smooth)
    def poly(s,pts,slot,color,smooth=False):
        """Planar face, corners counter-clockwise seen from outside. color: '#rrggbb' or a role from ROLES."""
        if slot not in SLOTS:raise ValueError('slot '+slot)
        if not (color in ROLES or (isinstance(color,str) and color[0]=='#' and len(color)==7)):raise ValueError(f'colour {color}')
        i=len(s.v);s.v+= [tuple(map(float,p)) for p in pts];s.f.append((tuple(range(i,i+len(pts))),slot,color,smooth))
    def box(s,x0,x1,y0,y1,z0,z1,slot,color,skip=''):
        """Axis box. skip: faces to leave out, any of 'l r f b d u' (left right front(-y) back down up)."""
        x0,x1=sorted((x0,x1));y0,y1=sorted((y0,y1));z0,z1=sorted((z0,z1))
        F=dict(l=[(x0,y1,z0),(x0,y0,z0),(x0,y0,z1),(x0,y1,z1)],r=[(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)],
          f=[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)],b=[(x1,y1,z0),(x0,y1,z0),(x0,y1,z1),(x1,y1,z1)],
          d=[(x0,y1,z0),(x1,y1,z0),(x1,y0,z0),(x0,y0,z0)],u=[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)])
        for k,p in F.items():
            if k not in skip:s.poly(p,slot,color)
    def extrude(s,profile,x0,x1,slot,color,caps=True,smooth=False):
        """Moulding: closed (y,z) profile, counter-clockwise seen from +X, run along X."""
        P=list(profile);A=sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P)))
        if A<0:P.reverse()
        n=len(P)
        for i in range(n):
            a,b=P[i],P[(i+1)%n];s.poly([(x0,*a),(x0,*b),(x1,*b),(x1,*a)],slot,color,smooth)
        if caps:s.poly([(x1,*p) for p in P],slot,color);s.poly([(x0,*p) for p in reversed(P)],slot,color)
    def tube(s,a,b,r0,r1=None,n=10,slot='paint',color='trim',caps=True):
        a,b=np.array(a,float),np.array(b,float);r1=r0 if r1 is None else r1;d=b-a;d/=np.linalg.norm(d)
        u=np.cross(d,[0,0,1] if abs(d[2])<.9 else [1,0,0]);u/=np.linalg.norm(u);w=np.cross(d,u)
        t=np.arange(n)*2*np.pi/n;R=np.cos(t)[:,None]*u+np.sin(t)[:,None]*w;A,B=a+R*r0,b+R*r1
        for i in range(n):
            j=(i+1)%n;s.poly([A[i],A[j],B[j],B[i]] if r1>1e-6 else [A[i],A[j],b],slot,color,True)
        if caps:
            s.poly(A[::-1],slot,color)
            if r1>1e-6:s.poly(B,slot,color)
    def lathe(s,profile,n=16,center=(0,0),slot='paint',color='trim',smooth=True):
        """Turned shape: (radius,z) points from bottom to top around a vertical axis."""
        t=np.arange(n)*2*np.pi/n;C,S=np.cos(t),np.sin(t);X,Y=center
        for (r0,z0),(r1,z1) in zip(profile,profile[1:]):
            for i in range(n):
                j=(i+1)%n;q=[(X+r0*C[i],Y+r0*S[i],z0),(X+r0*C[j],Y+r0*S[j],z0),(X+r1*C[j],Y+r1*S[j],z1),(X+r1*C[i],Y+r1*S[i],z1)]
                if r0<1e-6:q=[q[0],q[2],q[3]]
                elif r1<1e-6:q=q[:3]
                s.poly(q,slot,color,smooth)
    def add(s,o,at=(0,0,0),yaw=0,scale=(1,1,1),recolor=None):
        """Copy another Mesh in. yaw in radians, counter-clockwise from above."""
        c,d=np.cos(yaw),np.sin(yaw);i=len(s.v)
        for x,y,z in o.v:
            x*=scale[0];y*=scale[1];z*=scale[2];s.v.append((x*c-y*d+at[0],x*d+y*c+at[1],z+at[2]))
        for idx,sl,co,sm in o.f:s.f.append((tuple(k+i for k in idx),sl,(recolor or {}).get(co,co),sm))
    def arrays(s):
        """Triangles: pos, normal, uv (metres on the face plane: u along, v up), slot index, colour code."""
        V=np.array(s.v,float).reshape(-1,3);out=[];colors=sorted({f[2] for f in s.f});cid={c:i for i,c in enumerate(colors)}
        fn=[];acc={}
        for idx,sl,co,sm in s.f:
            p=V[list(idx)];n=np.zeros(3)
            for i in range(len(p)):a,b=p[i],p[(i+1)%len(p)];n+=np.cross(a,b)
            L=np.linalg.norm(n);n=n/L if L>1e-12 else np.zeros(3);fn.append((n,L/2))
            if sm:
                for i in idx:acc.setdefault(tuple(np.round(V[i],4)),[]).append(n)
        for (idx,sl,co,sm),(n,A) in zip(s.f,fn):
            if A<1e-9:continue
            tris=ears(V[list(idx)],n) if len(idx)>4 else [(0,k,k+1) for k in range(1,len(idx)-1)]
            h=np.array([-n[1],n[0],0.]);L=np.linalg.norm(h);h=h/L if L>.02 else np.array([1.,0,0]);up=np.cross(n,h)
            for t in tris:
                for k in t:
                    q=V[idx[k]];m=n
                    if sm:
                        near=[a for a in acc[tuple(np.round(q,4))] if a@n>.64];m=np.sum(near,0);m=m/np.linalg.norm(m)
                    out.append((*q,*m,q@h,q@up,SLOTS.index(sl),cid[co]))
        a=np.array(out,np.float32).reshape(-1,10)
        return dict(pos=a[:,:3],nrm=a[:,3:6],uv=a[:,6:8],slot=a[:,8].astype(np.uint8),color=a[:,9].astype(np.uint16),colors=np.array(colors or ['#000000']))
    @property
    def tris(s):return sum(max(0,len(f[0])-2) for f in s.f)
def ears(P,n):
    k=int(np.argmax(np.abs(n)));Q=np.delete(P,k,1)*(1 if (n[k]>0)==(k!=1) else np.array([-1,1]));I=list(range(len(Q)));T=[]
    cr=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    while len(I)>3:
        for j in range(len(I)):
            a,b,c=I[j-1],I[j],I[(j+1)%len(I)];A,B,C=Q[a],Q[b],Q[c]
            if cr(A,B,C)<=1e-12:continue
            if any(cr(A,B,Q[m])>=-1e-12 and cr(B,C,Q[m])>=-1e-12 and cr(C,A,Q[m])>=-1e-12 for m in I if m not in(a,b,c) and not any(np.allclose(Q[m],q) for q in(A,B,C))):continue
            T.append((a,b,c));I.pop(j);break
        else:
            j=min(range(len(I)),key=lambda j:abs(cr(Q[I[j-1]],Q[I[j]],Q[I[(j+1)%len(I)]])))
            T.append((I[j-1],I[j],I[(j+1)%len(I)]));I.pop(j)
    T.append(tuple(I));return T
def save(path,lods,meta):
    """lods: list of Mesh, most detailed first."""
    d={}
    for i,m in enumerate(lods):
        for k,a in m.arrays().items():d[f'{k}{i}']=a
    d['meta']=np.array(json.dumps(dict(meta,lods=len(lods))));os.makedirs(os.path.dirname(path),exist_ok=True);np.savez_compressed(path,**d)
def load(path):
    z=np.load(path,allow_pickle=False);m=json.loads(str(z['meta']))
    return m,[{k:z[f'{k}{i}'] for k in('pos','nrm','uv','slot','color','colors')} for i in range(m['lods'])]
