"""Which walls and roofs are turned the wrong way? The game draws a surface from its front only, so a wrongly turned one is a hole.
Looks at each model from above and from eight sides and measures the area that shows its back.
    cloud/run.sh py cloud/backs.py out/landmarks/<id>.npz ...        exit 1 when a model has a real hole (over 6 % and 5 m2)
A percent or two is noise from edges. The preview pictures cannot show the fault: Blender draws both sides."""
import sys,os,numpy as np
V=[(0,0,1)]+[(np.cos(a),np.sin(a),.35) for a in np.arange(8)*np.pi/4]
def run(f):
    z=np.load(f);t=z['pos0'].reshape(-1,3,3).astype(float);n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);A=np.linalg.norm(n,axis=1)/2;k=A>1e-6;t,n,A=t[k],n[k],A[k];n/=2*A[:,None]
    ext=np.ptp(t.reshape(-1,3),0);up=int(os.environ.get('UP','2'));c=max(.12,np.sqrt(np.prod(np.sort(ext)[1:]))/260)
    m=np.minimum(np.ceil(A/c**2*4).astype(int)+1,200000);i=np.repeat(np.arange(len(t)),m);r=np.random.default_rng(1).random((len(i),2));s=np.sqrt(r[:,:1]);p=t[i,0]*(1-s)+t[i,1]*s*(1-r[:,1:])+t[i,2]*s*r[:,1:]
    res=[]
    for v in V:
        v=np.array(v,float);v/=np.linalg.norm(v)
        if up==1:v=v[[0,2,1]]
        a=np.cross(v,[1,.01,.02]);a/=np.linalg.norm(a);b=np.cross(v,a)
        u=np.floor(p@a/c).astype(np.int64);w=np.floor(p@b/c).astype(np.int64);key=(u-u.min())*(np.ptp(w)+1)+w-w.min();d=p@v;front=(n[i]@v)>.02
        K=key.max()+1;best=np.full(K,-1e9);np.maximum.at(best,key,d);bf=np.full(K,-1e9);np.maximum.at(bf,key[front],d[front])
        seen=best>-1e8;bad=seen&(best-bf>.08+c);res.append((bad.sum()*c*c,seen.sum()*c*c))
    return res
wrong=0
for f in sys.argv[1:]:
    r=run(f);top=r[0];side=max(r[1:],key=lambda q:q[0]);print('%-20s from above %5.1f m2 %4.1f%%   worst side %5.1f m2 %4.1f%%'%(os.path.basename(f)[:-4],top[0],100*top[0]/top[1],side[0],100*side[0]/side[1]),flush=True)
    if any(q[0]>5 and q[0]>.06*q[1] for q in r):wrong+=1;print('    ^ TURNED THE WRONG WAY')
print(wrong,'of',len(sys.argv)-1,'models have a hole');sys.exit(wrong>0)
