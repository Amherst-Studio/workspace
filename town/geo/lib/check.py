"""Automatic checks for kit pieces and shells: ./run.sh py lib/check.py out/kit/*.npz  Exit 1 when anything FAILS."""
import sys,numpy as np;from mesh import load,SLOTS
BUDGET=dict(window=(520,40),door=(700,60),column=(400,40),rail=(500,40),roof=(700,60),dormer=(900,120),porch=(1500,160),trim=(300,30),unit=(900,60),bay=(2600,120),stair=(500,40),shell=(60000,30000),landmark=(90000,40000))
def check(p):
    m,L=load(p);bad=[];warn=[];b=BUDGET.get(m['kind']);
    if not b:return m,[f"unknown kind {m['kind']}"],[],[]
    T=[len(a['pos'])//3 for a in L]
    for i,(a,t) in enumerate(zip(L,T)):
        if t==0:bad.append(f'lod{i} is empty');continue
        if t>b[min(i,1)]:bad.append(f'lod{i} has {t} triangles, limit {b[min(i,1)]}')
        P=a['pos'].reshape(-1,3,3).astype(float);
        if not np.isfinite(P).all():bad.append(f'lod{i} has invalid numbers');continue
        n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);A=np.linalg.norm(n,axis=1)/2;d=A<1e-8
        if d.mean()>.01:bad.append(f'lod{i}: {int(d.sum())} zero-area triangles')
        N=a['nrm'].reshape(-1,3,3).mean(1);flip=((n*N).sum(1)<0)&~d
        if flip.any():bad.append(f'lod{i}: {int(flip.sum())} triangles face against their normal')
        # Coplanar overlaps flicker in the game: same plane, same facing, overlapping boxes of a different colour or slot.
        u=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12);off=(u*P[:,0]).sum(1);key=np.round(np.column_stack((u*50,off*400))).astype(int)
        groups={}
        for k,row in enumerate(map(tuple,key)):
            if not d[k]:groups.setdefault(row,[]).append(k)
        hits=0;ex=None
        for g in groups.values():
            if len(g)<2 or len(g)>400:continue
            g=np.array(g);ax=np.argmax(np.abs(u[g[0]]));Q=np.delete(P[g],ax,2);c=Q.mean(1)
            for j in range(len(g)):
                q=Q[j];s=lambda a,b,z:(b[0]-a[0])*(z[:,1]-a[1])-(b[1]-a[1])*(z[:,0]-a[0])
                e=np.column_stack([s(q[r],q[(r+1)%3],c) for r in range(3)]);ins=((e>1e-7).all(1)|(e<-1e-7).all(1));ins[j]=False
                if ins.any():hits+=int(ins.sum());ex=P[g[j]].mean(0).round(2).tolist()
        if hits:(bad if m['kind'] not in('shell','landmark') or hits>12 else warn).append(f'lod{i}: {hits} overlapping coplanar triangles, for example near {ex}')
        if m['kind'] in('window','door','bay') :
            lo,hi=P.reshape(-1,3).min(0),P.reshape(-1,3).max(0)
            if hi[1]>.6:bad.append(f'lod{i} reaches {hi[1]:.2f} m behind the wall')
            if m['kind']!='bay' and lo[1]<-.75:warn.append(f'lod{i} projects {-lo[1]:.2f} m')
            if abs((lo[0]+hi[0])/2)>.12:bad.append(f'lod{i} is not centred on x=0')
        used={SLOTS[s] for s in np.unique(a['slot'])}
        if m['kind']=='window' and not used&{'glass','lit_glass'}:bad.append(f'lod{i} has no glass')
    if len(T)>1 and T[1]>max(12,.6*T[0]):bad.append(f'lod1 ({T[1]}) is not much lighter than lod0 ({T[0]})')
    return m,bad,warn,T
if __name__=='__main__':
    f=0
    for p in sys.argv[1:]:
        m,b,w,T=check(p);f+=bool(b);print(('FAIL ' if b else 'ok   ')+m['name'],T,*(['| '+x for x in b]+['| note: '+x for x in w]))
    print(f'{len(sys.argv)-1} checked, {f} failed');sys.exit(f>0)
